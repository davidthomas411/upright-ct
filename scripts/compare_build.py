"""Like-for-like comparison of a patient's REAL upright films with films GENERATED from their supine CT.

For one patient:
  REAL CT (supine)             the scan
  REAL FILM (upright)          the frontal and side radiograph
  GENERATED FILM, before       computed from the real CT through the fitted cameras
  GENERATED FILM, after        computed from the deformed CT
  GENERATED CT (upright)       the deformed CT with its organs (the output)
The same tool (FleXray) outlines the structures on the real film and on both generated films, so the two sides of
every comparison come from the same tool. Per structure and view: mean distance between the outlines (mm on the
detector) and Dice, before and after the deformation.

  python -I scripts/compare_build.py <lab install dir> <batch dir> <out dir> <patient> [<patient> ...]

Writes <out dir>/<patient>/{structures.csv, summary.json, compare.gif, stage_*.png}.
"""
import csv
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
import nibabel as nib
import numpy as np
import torch
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import rig_film_fit as rf  # noqa: E402
import film_seg_score as fs  # noqa: E402
import film_segment as fseg  # noqa: E402
import breathing  # noqa: E402
from scipy.optimize import minimize  # noqa: E402
from diffdrr.pose import convert  # noqa: E402

DEV = "cuda"
MIN_PIX = 30
BG = (5, 9, 13)
WHITE, BLUE, ORANGE = (255, 255, 255), (60, 170, 255), (255, 150, 30)          # real film, generated before, generated after
ORGAN = {"lungs": (74, 163, 255), "heart": (255, 90, 90), "liver": (201, 138, 58), "sternum": (255, 102, 255)}
VERT = (255, 220, 60)
PW, PH, TOP, GAP, FOOT = 521, 605, 96, 12, 44
FRACS = [0.0, 0.25, 0.5, 0.75, 1.0]
VIEWS = ["frontal", "lateral"]
SHOWN = lambda n, side: n in ("lungs", "heart", "liver") or (side and n.startswith("vertebra_t"))   # outlines drawn on the films (vertebrae on the side film only: on the frontal film they hide the rest)


def font(size, bold=False):
    for name in (("segoeuib.ttf", "arialbd.ttf") if bold else ("segoeui.ttf", "arial.ttf")):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def gray(im, lo, hi):
    return (np.clip((im - lo) / max(hi - lo, 1e-6), 0, 1) * 255).astype(np.uint8)


def paint(rgb, mask, col, fill=0.0, width=2):
    """Outline (and optional light fill) of a mask on an H x W x 3 float image; the mask is resized to the image."""
    m = np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).resize((rgb.shape[1], rgb.shape[0]), Image.NEAREST)) > 0
    if not m.any():
        return
    if fill:
        rgb[m] = (1 - fill) * rgb[m] + fill * np.array(col, np.float32)
    rgb[m & ~ndi.binary_erosion(m, iterations=width)] = col


def outline_distance(a, b, mm):
    """Mean distance between the outlines of two masks, both directions averaged (mm)."""
    ea, eb = a & ~ndi.binary_erosion(a), b & ~ndi.binary_erosion(b)
    da, db = ndi.distance_transform_edt(~ea), ndi.distance_transform_edt(~eb)
    return float(0.5 * (da[eb].mean() + db[ea].mean()) * mm)


def family(n):
    return fs.family(n)


def run(pid, lab, batch, out_root, seg):
    work, out = ROOT / "data" / "work" / pid, out_root / pid
    out.mkdir(parents=True, exist_ok=True)
    repo, rest = lab / "3d-mesh-demo-webcam", lab / "Fast-SAM-3D-Body" / "mhr_rest_kp.npz"
    mhr = lab / "Fast-SAM-3D-Body" / "checkpoints" / "sam-3d-body-dinov3" / "assets" / "mhr_model.pt"
    rig = rf.Rig(SimpleNamespace(repo=str(repo), subject=str(work / "rig_subject"), rig=str(work / "rig_chest"),
                                 rest=str(rest), mhr=str(mhr), prep=str(work / "pp")))
    W, ab = rig.W, rig.ab
    films = rf.Films(work / "pp", rig)
    x = np.array(json.loads((batch / pid / "summary.json").read_text())["real"]["pose_found"])
    pose = lambda s: rf.params6(x * s)

    # ---- generated films at five steps of the deformation, cameras fitted before and after
    vols = [rig.warp(pose(s))[0] for s in FRACS]
    poses = torch.load(batch / pid / "poses.pt")
    rot = torch.cat([poses["frontal"]["rot"], poses["lateral"]["rot"]]).to(DEV)
    xyz = torch.cat([poses["frontal"]["xyz"], poses["lateral"]["xyz"]]).to(DEV)
    real = [films.films[v].astype(np.float32) for v in VIEWS]
    gt = rf.pt.norm(torch.stack([torch.tensor(r) for r in real])[:, None].to(DEV))
    cam0 = films.refine(vols[0], rot, xyz, gt, 40)
    cam1 = films.refine(vols[-1], cam0[0], cam0[1], gt, 60)

    def generate(vol, s):
        films.drr.density = films.density(vol)
        r, t = cam0[0] + s * (cam1[0] - cam0[0]), cam0[1] + s * (cam1[1] - cam0[1])
        with torch.no_grad():
            return films.drr(convert(r, t, parameterization="euler_angles", convention="ZXY")).sum(1).cpu().numpy()

    names = list(seg.label_names)
    tmp = out / "_tmp.png"
    mm = [films.meta[v]["pixel_mm"] for v in VIEWS]
    seg_real = [fseg.segment_array(seg, r, tmp) > 127 for r in real]    # [view] C x H x W

    # ---- breathing: three numbers fitted to the outlines on the real films
    breath = breathing.Breath(rig, work / "rig_subject")
    fit_fams = ("lungs", "heart", "liver", "ribs", "sternum")
    fit_idx = {fm: [ci for ci, n in enumerate(names) if family(n) == fm] for fm in fit_fams}

    def cost(theta, use_views):
        g = generate(breath.apply(vols[-1], theta), 1.0)
        tot = []
        for vi in use_views:
            sg = fseg.segment_array(seg, g[vi], tmp) > 127
            for fm in fit_fams:
                d = [outline_distance(seg_real[vi][ci], sg[ci], mm[vi]) if sg[ci].sum() >= MIN_PIX else 60.0
                     for ci in fit_idx[fm] if seg_real[vi][ci].sum() >= MIN_PIX]
                if d:
                    tot.append(np.median(d))
        return float(np.mean(tot))

    def fit_breath(use_views):
        best = {"x": np.zeros(3), "f": cost(np.zeros(3), use_views)}

        def f(z):
            th = np.array([z[0] * 100.0, z[1], z[2]])                     # descent searched in units of 100 mm
            c = cost(th, use_views)
            if c < best["f"]:
                best.update(x=th, f=c)
            return c
        minimize(f, np.zeros(3), method="Powell", bounds=[(b[0] / s_, b[1] / s_) for b, s_ in zip(breathing.BOUNDS, (100.0, 1, 1))],
                 options={"xtol": 5e-3, "ftol": 1e-4, "maxfev": 110})
        return best["x"]

    import time
    t0 = time.time()
    theta = fit_breath((0, 1))                 # used for the pictures and the main numbers
    theta_front = fit_breath((0,))             # fitted on the frontal film only: the side film is then a held-out check
    theta_side = fit_breath((1,))              # and the other way round
    fit_s = time.time() - t0
    print(pid, "breathing", dict(zip(breathing.NAMES, np.round(theta, 3))), "%.0f s" % fit_s, flush=True)

    gen = [generate(breath.apply(v, theta * s), s) for v, s in zip(vols, FRACS)]      # [step][view] H x W
    seg_gen = [[fseg.segment_array(seg, g[vi], tmp) > 127 for vi in range(2)] for g in gen]
    seg_of = lambda vol: [fseg.segment_array(seg, g_, tmp) > 127 for g_ in generate(vol, 1.0)]
    seg_spine = seg_of(vols[-1])                                                     # posture only, no breathing
    seg_held = [seg_of(breath.apply(vols[-1], theta_side))[0], seg_of(breath.apply(vols[-1], theta_front))[1]]
    tmp.unlink()

    # ---- numbers
    rows = []
    for vi, v in enumerate(VIEWS):
        for ci, n in enumerate(names):
            r_, b_, a_, s_, h_ = seg_real[vi][ci], seg_gen[0][vi][ci], seg_gen[-1][vi][ci], seg_spine[vi][ci], seg_held[vi][ci]
            if ci == 0 or min(r_.sum(), b_.sum(), a_.sum(), s_.sum(), h_.sum()) < MIN_PIX:
                continue
            rows.append({"structure": n, "family": family(n), "view": v,
                         "distance_mm_before": outline_distance(r_, b_, mm[vi]),
                         "distance_mm_spine": outline_distance(r_, s_, mm[vi]),
                         "distance_mm_after": outline_distance(r_, a_, mm[vi]),
                         "distance_mm_heldout": outline_distance(r_, h_, mm[vi]),
                         "dice_before": 2 * float((r_ & b_).sum()) / float(r_.sum() + b_.sum()),
                         "dice_after": 2 * float((r_ & a_).sum()) / float(r_.sum() + a_.sum())})
    with open(out / "structures.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    fam = {}
    for fm in sorted({r["family"] for r in rows}):
        rr = [r for r in rows if r["family"] == fm]
        fam[fm] = {"n_outlines": len(rr), **{k: float(np.median([r[k] for r in rr])) for k in
                                             ("distance_mm_before", "distance_mm_spine", "distance_mm_after", "distance_mm_heldout", "dice_before", "dice_after")}}
    summary = {"patient": pid, "deformation": "spine curvature (6 numbers, fitted to image similarity) and breathing (3 numbers, fitted to the film outlines)", "pose_found": x.tolist(), "breathing": dict(zip(breathing.NAMES, [float(v) for v in theta])), "breathing_frontal_only": [float(v) for v in theta_front], "breathing_side_only": [float(v) for v in theta_side], "breathing_fit_seconds": fit_s, "families": fam}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(pid, {k: "%.1f -> %.1f mm" % (v["distance_mm_before"], v["distance_mm_after"]) for k, v in fam.items()
                if k in ("heart", "lungs", "liver", "thoracic vertebrae", "ribs")}, flush=True)

    # ---- the real CT and the generated CT at 1.5 mm, with their organs, for display
    groups, L = [], np.zeros(W.hu.shape, np.uint8)
    for f in sorted((work / "rig_subject" / "segmentations").glob("*.nii.gz")):
        g = fs.ct_group(f.name[:-7])
        if g is None or not (g.startswith("vertebra_") or g in ORGAN):
            continue
        if g not in groups:
            groups.append(g)
        L[np.asarray(nib.load(str(f)).dataobj) > 0] = groups.index(g) + 1
    lo, hi = W.vox_to_mm(np.zeros(3)), W.vox_to_mm(np.array(W.hu.shape, float) - 1)
    mn, mx = np.minimum(lo, hi), np.maximum(lo, hi)
    ax = [np.arange(mn[i], mx[i], 1.5) for i in range(3)]              # x patient left, y down, z back
    heart = np.argwhere(L == groups.index("heart") + 1) if "heart" in groups else np.argwhere(L > 0)
    c_heart = W.vox_to_mm(heart.mean(0))
    vt = np.argwhere(np.isin(L, [i + 1 for i, g in enumerate(groups) if g.startswith("vertebra_t")]))
    c_spine = W.vox_to_mm(vt.mean(0))

    def slices(p, th):
        skin = rig.rest if not np.any(p) else rig.mhr.pose(p)[0]
        fld = W.field(W.atlas.pose(skin, spine="physio"), skin)
        tv = [k for k in fld["bones"] if W.label_names[k].startswith("vertebrae_T")]
        X = np.vstack([fld["bones"][k][2] for k in tv])
        Y = np.vstack([fld["bones"][k][3] for k in tv])
        _, R, t = ab.umeyama(Y, X, with_scale=False)
        res = {}
        for key, fixed, val in (("coronal", 2, c_heart[2]), ("sagittal", 0, c_spine[0])):
            u, v = (ax[1], ax[0]) if key == "coronal" else (ax[1], ax[2])          # rows down; columns left / back
            uu, vv = np.meshgrid(u, v, indexing="ij")
            g = np.zeros((uu.size, 3))
            g[:, 1] = uu.ravel()
            g[:, 0 if key == "coronal" else 2] = vv.ravel()
            g[:, fixed] = val
            g = g - breath.displacement(g, th)
            src = W.source_positions(fld, (g - t) @ R)
            res[key] = (W.sample(W.hu_c, src).reshape(uu.shape).astype(np.float32),
                        W.sample(L, src, order=0, cval=0).reshape(uu.shape))
        return res

    ct0, ct1 = slices(pose(0.0), np.zeros(3)), slices(pose(1.0), theta)

    # ---- frames
    f_tag, f_big, f_small = font(17, True), font(24), font(15)

    def fit(img, angle=0):
        im = Image.fromarray(img)
        if angle:
            im = im.rotate(angle, expand=True, resample=Image.BICUBIC, fillcolor=BG)
        k = min(PW / im.width, PH / im.height)
        im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
        cv = Image.new("RGB", (PW, PH), BG)
        cv.paste(im, ((PW - im.width) // 2, (PH - im.height) // 2))
        return cv

    def ct_panel(sl, key, angle=0):
        hu, lab = sl[key]
        a = np.asarray(Image.fromarray(gray(hu, -1000, 500)).resize((hu.shape[1] * 3, hu.shape[0] * 3), Image.LANCZOS))
        a = np.repeat(a[..., None], 3, 2).astype(np.float32)
        for i, g in enumerate(groups):
            if g in ORGAN:
                paint(a, lab == i + 1, ORGAN[g], fill=0.30)
        for i, g in enumerate(groups):
            if g.startswith("vertebra_"):
                paint(a, lab == i + 1, VERT, fill=0.15)
        return fit(a.astype(np.uint8), angle)

    def film_panel(img, layers, side):
        """layers: list of (segmentation C x H x W, colour, line width)."""
        a = np.asarray(Image.fromarray(gray(img, *np.percentile(img, [1, 99.5]))).resize((PW, PH), Image.BICUBIC))
        a = np.repeat(a[..., None], 3, 2).astype(np.float32)
        for sg, col, wd in layers:
            for ci, n in enumerate(names):
                if SHOWN(n, side) and sg[ci].sum() >= MIN_PIX:
                    paint(a, sg[ci], col, width=wd)
        return Image.fromarray(a.astype(np.uint8))

    def frame(panels, tag, title, sub, labels, foot=""):
        cv = Image.new("RGB", (2 * PW + GAP, TOP + PH + FOOT), BG)
        d = ImageDraw.Draw(cv)
        gen_ = tag != "REAL"
        tw = d.textlength(tag, font=f_tag)
        d.rectangle([8, 8, 8 + tw + 16, 34], fill=(255, 176, 60) if gen_ else (235, 240, 245))
        d.text((16, 9), tag, fill=(20, 24, 28), font=f_tag)
        d.text((8 + tw + 28, 5), title, fill=(235, 240, 245), font=f_big)
        d.text((8, 42), sub, fill=(159, 176, 189), font=f_small)
        for i, (p, lb) in enumerate(zip(panels, labels)):
            cv.paste(p, (i * (PW + GAP), TOP))
            d.text((i * (PW + GAP) + 6, TOP - 22), lb, fill=(200, 210, 218), font=f_small)
        d.text((8, TOP + PH + 10), foot, fill=(223, 231, 238), font=f_small)
        return cv

    def gap_text(key, label):
        parts = ["%s %.0f mm" % (k, fam[k][key]) for k in ("heart", "lungs", "liver", "thoracic vertebrae", "ribs") if k in fam]
        return label + ": " + ", ".join(parts)

    organs_txt = "organs on the CT: lungs blue, heart red, liver brown, vertebrae yellow (TotalSegmentator)"
    fr, dur, stills = [], [], {}

    def add(f, ms, name=None):
        fr.append(f)
        dur.append(ms)
        if name:
            stills[name] = f

    add(frame([ct_panel(ct0, "coronal"), ct_panel(ct0, "sagittal", -90)], "REAL", "CT, supine",
              "Step 1. The patient's CT, taken lying down. " + organs_txt,
              ["front slice through the heart", "side slice through the spine, patient lying on the couch"]), 2600, "1_real_ct")
    add(frame([film_panel(gen[0][vi], [(seg_gen[0][vi], BLUE, 2)], vi == 1) for vi in range(2)], "GENERATED", "film, before deformation",
              "Step 2. Films computed from the real CT at the cameras of the real films. Blue: organs found on the generated film.",
              ["generated frontal film", "generated side film"]), 2600, "2_generated_before")
    for al in (0.35, 0.7):
        mix = [(1 - al) * gray(gen[0][vi], *np.percentile(gen[0][vi], [1, 99.5])) + al * gray(real[vi], *np.percentile(real[vi], [1, 99.5]))
               for vi in range(2)]
        add(frame([film_panel(mix[vi], [(seg_gen[0][vi], BLUE, 2)], vi == 1) for vi in range(2)], "REAL", "film, upright",
                  "Step 3. The patient's real films fade in under the generated outlines.",
                  ["frontal film", "side film"]), 350)
    add(frame([film_panel(real[vi], [(seg_real[vi], WHITE, 2), (seg_gen[0][vi], BLUE, 2)], vi == 1) for vi in range(2)], "REAL", "film, upright",
              "Step 3. White: organs found on the real film. Blue: organs on the generated film. The gap is supine against upright.",
              ["real frontal film", "real side film"], gap_text("distance_mm_before", "outline distance, real against generated (before)")),
        3200, "3_real_film_gap")
    for si in range(1, len(FRACS)):
        last = si == len(FRACS) - 1
        add(frame([film_panel(real[vi], [(seg_real[vi], WHITE, 2), (seg_gen[0][vi], BLUE, 1), (seg_gen[si][vi], ORANGE, 2)], vi == 1)
                   for vi in range(2)], "GENERATED", "outlines, deformation %d%%" % (100 * FRACS[si]),
                  "Step 4. The CT is deformed (spine curvature and breathing). Orange: organs on the film generated from the deformed CT.",
                  ["real frontal film", "real side film"],
                  gap_text("distance_mm_after", "outline distance, real against generated (after)") if last else ""),
            3200 if last else 420, "4_generated_after" if last else None)
    add(frame([ct_panel(ct1, "coronal"), ct_panel(ct1, "sagittal")], "GENERATED", "CT, upright",
              "Step 5. The output: the deformed CT with its organs, in the posture of the real films.",
              ["front slice through the heart", "side slice through the spine"]), 3000, "5_generated_ct")
    q = [f.quantize(colors=160, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in fr]
    q[0].save(out / "compare.gif", save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=False)
    for n, f in stills.items():
        f.save(out / ("stage_%s.png" % n))


def main():
    lab, batch, out_root = (Path(p) for p in sys.argv[1:4])
    from fxr.inference import FleXraySegmenter
    seg = FleXraySegmenter.from_pretrained("VictorButoi/flexray")
    for pid in sys.argv[4:]:
        if (out_root / pid / "compare.gif").exists():
            continue
        try:
            run(pid, lab, batch, out_root, seg)
        except Exception as e:                                             # one patient failing must not stop the rest
            import traceback
            traceback.print_exc()
            print(pid, "FAILED", repr(e), flush=True)
    print("finished", flush=True)


if __name__ == "__main__":
    main()


