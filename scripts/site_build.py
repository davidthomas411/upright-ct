"""Build the study's page (site/index.html) in the layout of the lab's Rig Motion Atlas page.

Usage: python -I scripts/site_build.py <lab install dir> <batch dir> <overview dir> <site dir>
For every patient in <batch dir> with a finished fit it makes one animation (site/media/<patient>.gif, skipped if it
exists): the real side film, then the supine CT moved by the lab rig from the scanned pose to the pose the fit found.
All pixels come from the patient's films and CT. Runs on the CPU. Run it again to add patients as the batch finishes.
"""
import csv
import html
import json
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import rig_film_fit as rf  # noqa: E402
import film_seg_score as fs  # noqa: E402
import nibabel as nib  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

lab, batch, overview, site = (Path(p) for p in sys.argv[1:5])
repo, rest = lab / "3d-mesh-demo-webcam", lab / "Fast-SAM-3D-Body" / "mhr_rest_kp.npz"
mhr = lab / "Fast-SAM-3D-Body" / "checkpoints" / "sam-3d-body-dinov3" / "assets" / "mhr_model.pt"
(site / "media").mkdir(parents=True, exist_ok=True)
H = 420
STEPS = [0, 0.25, 0.5, 0.75, 1.0]
gray = lambda im, lo, hi: (np.clip((im - lo) / max(hi - lo, 1e-6), 0, 1) * 255).astype(np.uint8)


def font(size):
    from PIL import ImageFont
    for name in ("segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


COL = {"lungs": (74, 163, 255), "heart": (255, 90, 90), "liver": (201, 138, 58), "sternum": (255, 102, 255)}
REST_VERT, POSED_VERT, FILM_VERT = (0, 200, 255), (255, 150, 30), (255, 220, 60)


def paint(rgb, mask, col, size, fill=0.0, width=2):
    """Draw the outline (and an optional light fill) of a mask on an H x W x 3 float image. size = (width, height)."""
    m = np.asarray(Image.fromarray(mask.astype(np.uint8) * 255).resize(size, Image.NEAREST)) > 0
    if not m.any():
        return
    if fill:
        rgb[m] = (1 - fill) * rgb[m] + fill * np.array(col, np.float32)
    rgb[m & ~ndi.binary_erosion(m, iterations=width)] = col


def make_gif(pid, pose204, path, mm=1.5, scale=2.2):
    """pose204(s) -> 1 x 204 body-model parameters at fraction s of the pose. Display grid: mm in the slice plane, 3 mm across."""
    work = ROOT / "data" / "work" / pid
    rig = rf.Rig(SimpleNamespace(repo=str(repo), subject=str(work / "rig_subject"), rig=str(work / "rig_chest"),
                                 rest=str(rest), mhr=str(mhr), prep=str(work / "pp")))
    W, ab = rig.W, rig.ab
    lo, hi = W.vox_to_mm(np.zeros(3)), W.vox_to_mm(np.array(W.hu.shape, float) - 1)
    mn, mx = np.minimum(lo, hi), np.maximum(lo, hi)
    axes = [np.arange(mn[0], mx[0], 3.0), np.arange(mn[1], mx[1], mm), np.arange(mn[2], mx[2], mm)]
    shape = tuple(len(a_) for a_ in axes)
    yy, zz = np.meshgrid(axes[1], axes[2], indexing="ij")
    yz = np.stack([yy, zz], -1).reshape(-1, 2)
    # the CT's own structures (TotalSegmentator) as one label volume; they are moved by the same field as the CT
    groups, L = [], np.zeros(W.hu.shape, np.uint8)
    for f in sorted((work / "rig_subject" / "segmentations").glob("*.nii.gz")):
        g = fs.ct_group(f.name[:-7])
        if g is None or not (g.startswith("vertebra_") or g in COL):
            continue
        if g not in groups:
            groups.append(g)
        L[np.asarray(nib.load(str(f)).dataobj) > 0] = groups.index(g) + 1

    def views(s):
        p = pose204(s)
        skin = rig.rest if not np.any(p) else rig.mhr.pose(p)[0]
        posed = W.atlas.pose(skin, spine="physio")
        fld = W.field(posed, skin)
        tv = [k for k in fld["bones"] if W.label_names[k].startswith("vertebrae_T")]
        X = np.vstack([fld["bones"][k][2] for k in tv]); Y = np.vstack([fld["bones"][k][3] for k in tv])
        _, R, t = ab.umeyama(Y, X, with_scale=False)
        vert = sorted((k for k in fld["bones"] if W.label_names[k].startswith("vertebrae_")),
                      key=lambda k: fld["bones"][k][2][:, 1].mean())
        cen = np.array([(fld["bones"][k][3] @ R.T + t).mean(0) for k in vert])
        x_spine = float(np.median(cen[:, 0]))
        proj = np.zeros(shape[1:], np.float32)
        sag = np.zeros(shape[1:], np.float32); nsag = 0
        sil = {g: np.zeros(shape[1:], bool) for g in groups}      # outline of each structure seen from the side
        cut = dict(sil)                                           # each structure on the slice through the spine
        mid = int(np.argmin(np.abs(axes[0] - x_spine)))
        for xi, x in enumerate(axes[0]):
            g = np.concatenate([np.full((len(yz), 1), x), yz], 1)
            src = W.source_positions(fld, (g - t) @ R)
            hu = W.sample(W.hu_c, src).reshape(shape[1:])
            lab = W.sample(L, src, order=0, cval=0).reshape(shape[1:])
            for gi in np.unique(lab)[1:]:
                sil[groups[gi - 1]] = sil[groups[gi - 1]] | (lab == gi)
            if xi == mid:
                cut = {g_: lab == (i + 1) for i, g_ in enumerate(groups)}
            proj += np.clip(hu + 1000, 0, None)
            if abs(x - x_spine) <= 4.5:
                sag += hu; nsag += 1
        return {"sag": sag / max(nsag, 1), "proj": proj, "sil": sil, "cut": cut}

    fracs = [0, 0.25, 0.5, 0.75, 1.0]
    seq = [views(s) for s in fracs]
    v0 = seq[0]
    h, w = int(v0["sag"].shape[0] * scale * mm / 1.5), int(v0["sag"].shape[1] * scale * mm / 1.5)
    k = h / v0["sag"].shape[0]
    S = int(1.12 * max(h, w))
    plo, phi = np.percentile(v0["proj"], [2, 99.8])
    film = np.load(work / "pp" / "films.npz")["lateral"]
    fl = Image.fromarray(gray(film, *np.percentile(film, [1, 99]))).convert("RGB")
    fl = fl.resize((int(round(fl.width * h / fl.height)), h), Image.BICUBIC)
    fseg = ROOT / "results" / "film_seg" / pid
    if (fseg / "film_seg.npz").exists():                     # structures found on the real film by FleXray
        names = json.loads((fseg / "labels.json").read_text())
        prob = np.load(fseg / "film_seg.npz")["lateral"]
        a_ = np.asarray(fl).astype(np.float32)
        for i, n in enumerate(names):
            if n in COL:
                paint(a_, prob[i] > 127, COL[n], fl.size, fill=0.12)
        for i, n in enumerate(names):
            if n.startswith("vertebra_"):
                paint(a_, prob[i] > 127, FILM_VERT, fl.size)
        fl = Image.fromarray(a_.astype(np.uint8))
    f_big, f_small = font(22), font(14)
    top, gap = 78, 10

    def panel(vw, key, angle):
        u8 = gray(vw["sag"], -900, 500) if key == "sag" else gray(vw["proj"], plo, phi)
        cv = Image.new("RGB", (S, S), (5, 9, 13))
        ox, oy = (S - w) // 2, (S - h) // 2
        a_ = np.repeat(np.asarray(Image.fromarray(u8).resize((w, h), Image.LANCZOS))[..., None], 3, 2).astype(np.float32)
        now, ref = (vw["cut"], v0["cut"]) if key == "sag" else (vw["sil"], v0["sil"])
        for g in groups:
            if g in COL:
                paint(a_, now[g], COL[g], (w, h), fill=0.22 if key == "sag" else 0.10)
        for g in groups:
            if g.startswith("vertebra_"):
                if vw is v0:
                    paint(a_, ref[g], REST_VERT, (w, h))
                else:
                    paint(a_, ref[g], REST_VERT, (w, h), width=1)
                    paint(a_, now[g], POSED_VERT, (w, h))
        cv.paste(Image.fromarray(a_.astype(np.uint8)), (ox, oy))
        cv = cv.rotate(angle, resample=Image.BICUBIC, fillcolor=(5, 9, 13))
        if angle < -60:                                        # the couch under the supine patient
            ImageDraw.Draw(cv).rectangle([S * 0.06, S / 2 + w / 2 + 2, S * 0.94, S / 2 + w / 2 + 8], fill=(90, 110, 125))
        return cv

    def frame(vw, angle, head, sub, colour):
        cv = Image.new("RGB", (fl.width + 2 * S + 2 * gap, S + top), (5, 9, 13))
        d = ImageDraw.Draw(cv)
        cv.paste(fl, (0, top + (S - h) // 2))
        d.text((6, top - 20), "real side film (not supine), structures found by FleXray", fill=(223, 231, 238), font=f_small)
        for i, (key, label) in enumerate((("proj", "CT, side projection"), ("sag", "CT, side slice"))):
            x = fl.width + gap + i * (S + gap)
            cv.paste(panel(vw, key, angle), (x, top))
            d.text((x + 6, top - 20), label, fill=(223, 231, 238), font=f_small)
        d.text((fl.width + gap + 6, 4), head, fill=colour, font=f_big)
        d.text((fl.width + gap + 6, 32), sub, fill=(159, 176, 189), font=f_small)
        return cv

    blue, white, orange = (0, 200, 255), (223, 231, 238), (255, 150, 30)
    fr, dur = [], []
    fr.append(frame(v0, -90, "1. Supine: the CT as scanned", "lying on the couch; each vertebra outlined in blue; lungs blue, heart red, liver brown, sternum pink", blue)); dur.append(1600)
    for ang in (-75, -60, -45, -30, -15):
        fr.append(frame(v0, ang, "2. Turned upright", "the same CT, only rotated: its shape has not changed", white)); dur.append(130)
    fr.append(frame(v0, 0, "2. Turned upright", "the same CT, only rotated: its shape has not changed", white)); dur.append(1300)
    for vw, s in zip(seq[1:], fracs[1:]):
        fr.append(frame(vw, 0, "3. Posed by the rig: %d%%" % (100 * s), "orange = each vertebra at the fitted pose; thin blue = as scanned", orange))
        dur.append(260)
    dur[-1] = 2200
    for vw in seq[-2:0:-1]:
        fr.append(frame(vw, 0, "3. Posed by the rig", "back to the scanned shape, to compare", orange)); dur.append(200)
    fr.append(frame(v0, 0, "2. Turned upright", "the same CT, only rotated: its shape has not changed", white)); dur.append(900)
    q = [f.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in fr]
    q[0].save(path, save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=False)


def fit_pose(x):
    def f(s):
        p = np.zeros((1, 204), np.float32)
        for k_, idx in enumerate(rf.LOW + rf.HIGH):
            for i in idx:
                p[0, i] = x[k_] * s
        return p
    return f


def truth_pose(s):
    p = np.zeros((1, 204), np.float32)
    for i, v in rf.TRUTH.items():
        p[0, i] = v * s
    return p


rows = []
if (batch / "batch.csv").exists():
    rows = [r for r in csv.DictReader(open(batch / "batch.csv", encoding="utf-8")) if r["status"] == "ok"]
cards = []
for r in rows:
    pid = r["patient"]
    s = json.loads((batch / pid / "summary.json").read_text())["real"]
    g = site / "media" / (pid + "_org.gif")
    if not g.exists():
        make_gif(pid, fit_pose(s["pose_found"]), g)
        print("made", g.name, flush=True)
    k0, k1 = s["kyphosis_deg"]["rest"], s["kyphosis_deg"]["fit"]
    cards.append((pid, k0, k1, s))
shutil.copyfile(overview / "method_steps.png", site / "media" / "method_steps.png")
kp = site / "media" / "known_pose_org.gif"
if not kp.exists():
    make_gif("LIDC-IDRI-0166", truth_pose, kp)
    print("made", kp.name, flush=True)

dk = np.array([c[2] - c[1] for c in cards]) if cards else np.zeros(0)
ds = np.array([np.mean(c[3]["similarity_fit"]) - np.mean(c[3]["similarity_rest"]) for c in cards]) if cards else np.zeros(0)
stats = ("%d patients so far. Change in the thoracic curvature proxy from the scanned CT to the fitted pose: median %+.1f "
         "degrees (range %+.1f to %+.1f). Change in film similarity: median %+.3f." % (
             len(cards), np.median(dk), dk.min(), dk.max(), np.median(ds))) if cards else "No patients finished yet."

card_html = "\n".join(
    '<article class="clip"><img loading="lazy" src="media/%s_org.gif" alt="%s: real side film beside the CT moved by the rig">'
    '<div class="bar"><h3>%s</h3><div class="meta">curvature proxy %.1f to %.1f deg, T1 against T12 %.1f deg</div>'
    '<p>Film similarity, frontal / side: %.3f / %.3f as scanned, %.3f / %.3f after the fit. 300 poses tried in %.0f s.</p>'
    '</div></article>' % (pid, pid, html.escape(pid), k0, k1, s["T1_vs_T12_rotation_deg"], s["similarity_rest"][0],
                          s["similarity_rest"][1], s["similarity_fit"][0], s["similarity_fit"][1], s["seconds"])
    for pid, k0, k1, s in cards)

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Supine to Upright: the rig against real films</title>
<style>
:root { --bg: #f3f5f7; --surface: #ffffff; --ink: #14202b; --muted: #55646f; --line: #d5dce2; --accent: #b45309;
  --screen: #0b1118; --screen-ink: #dfe7ee; --chip: #e7ecf0;
  --display: "Space Grotesk", "Segoe UI", system-ui, sans-serif; --body: "Inter", "Segoe UI", system-ui, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, Consolas, monospace; }
@media (prefers-color-scheme: dark) { :root { --bg: #0c1218; --surface: #131b23; --ink: #e5ecf2; --muted: #93a3b0;
  --line: #24313d; --accent: #f0a53d; --screen: #05090d; --chip: #1b2631; color-scheme: dark; } }
* { box-sizing: border-box; }
body { background: var(--bg); color: var(--ink); font-family: var(--body); font-size: 15px; line-height: 1.55; padding: 28px 16px 56px; margin: 0; }
.wrap { max-width: 1280px; margin: 0 auto; display: flex; flex-direction: column; gap: 28px; }
h1, h2, h3 { font-family: var(--display); text-wrap: balance; margin: 0; letter-spacing: -0.01em; }
h1 { font-size: clamp(28px, 4.4vw, 44px); line-height: 1.05; } h2 { font-size: 20px; }
.lede { max-width: 72ch; color: var(--muted); margin: 10px 0 0; font-size: 16px; }
.eyebrow { font-family: var(--mono); font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); margin-bottom: 10px; }
.legend3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
.legend3 div { background: var(--surface); border: 1px solid var(--line); border-radius: 6px; padding: 12px 14px; color: var(--muted); font-size: 14px; min-width: 0; }
.legend3 b { display: block; color: var(--ink); font-family: var(--display); margin-bottom: 2px; }
.vgrid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 560px), 1fr)); gap: 18px; }
.clip { background: var(--screen); border: 1px solid var(--line); border-radius: 6px; overflow: hidden; min-width: 0; color: var(--screen-ink); }
.clip img { display: block; width: 100%; height: auto; background: var(--screen); }
.clip .bar { display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between; gap: 4px 14px; padding: 10px 12px 12px; }
.clip h3 { font-size: 16px; } .clip p { margin: 2px 0 0; color: #9fb0bd; font-size: 13px; flex-basis: 100%; }
.clip .meta { font-size: 11px; font-family: var(--mono); }
.wide { background: var(--screen); border: 1px solid var(--line); border-radius: 6px; overflow: hidden; }
.wide img { display: block; width: 100%; height: auto; }
.limits { background: var(--surface); border: 1px solid var(--line); border-radius: 6px; padding: 16px 18px; }
.limits ul { margin: 10px 0 0; padding-left: 18px; display: flex; flex-direction: column; gap: 6px; max-width: 90ch; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
.chip { background: var(--chip); border-radius: 3px; padding: 2px 8px; font-family: var(--mono); font-size: 12px; color: var(--muted); }
footer { color: var(--muted); font-size: 13px; max-width: 90ch; }
</style></head><body><div class="wrap">
<header><div class="eyebrow">Rig, supine CT and real chest films</div>
<h1>Supine to Upright</h1>
<p class="lede">A patient's diagnostic CT is taken lying down. Their chest films are not. Here the lab's skeleton rig
moves each supine CT toward the posture on the same patient's films, and the films tell us how well it did.</p></header>

<section class="legend3" aria-label="The steps">
<div><b>1. Supine CT</b>A chest CT from LIDC-IDRI. TotalSegmentator finds each bone; every bone becomes a rigid body.</div>
<div><b>2. The rig</b>The lab rig links the bones: vertebrae in a chain, ribs on their vertebrae. Six body-model numbers bend and twist the spine.</div>
<div><b>3. The films</b>The same patient's frontal and side chest film. The posture is whatever the patient was in; it is not supine.</div>
<div><b>4. The fit</b>300 poses are tried. For each, films are simulated from the posed CT and compared with the real ones. The best pose is kept.</div>
<div><b>5. The warp</b>The lab's CTWarper moves the CT to that pose. Bones stay rigid. Soft tissue is interpolated, not simulated.</div>
</section>

<h2>The steps on one patient</h2>
<div class="wide"><img src="media/method_steps.png" alt="Five steps from supine CT to posed CT on patient LIDC-IDRI-0166"></div>

<h2>The rig moving a CT: a pose we chose</h2>
<p class="lede">A test of the search, not a patient result. The CT was posed by the rig with numbers we set (curvature
proxy 25.6 to 29.9 degrees), films were simulated from it, and the search was started from the scanned pose. It recovered
the vertebra positions to 0.28 mm median (17 vertebrae, one CT). Blue outlines: each vertebra as scanned. Orange outlines: each vertebra posed.</p>
<div class="wide"><img src="media/known_pose_org.gif" alt="The rig bending the CT to the known test pose"></div>

<h2>Patients: the pose found from each patient's real films</h2>
<p class="lede">__STATS__ Each card: the real side film, then the CT as scanned on the couch, turned upright with its shape unchanged, then moved by the rig to the fitted pose.
Outlines are segmentations, not drawings: on the CT, each vertebra (blue as scanned, orange at the fitted pose), lungs, heart, liver and sternum from TotalSegmentator, moved by the same warp as the CT; on the film, the same structures found by FleXray.</p>
<section class="vgrid" aria-label="Patients">
__CARDS__
</section>

<section class="limits"><h2>What this does and does not show</h2><ul>
<li>The patients are a random draw from 63 LIDC-IDRI patients whose two films have a recorded pixel size and equal image size, out of 193 with a frontal and side film.</li>
<li>The posture on the films is not recorded in the headers. A 1.8 m source distance and a frontal plus side pair fit a chest stand, standing or seated; that is an inference.</li>
<li>The reference on the real films is a segmentation of each film by FleXray (60 structures). It is a model output with its own error, not a measurement; it has not been evaluated on side chest films by its authors.</li><li>Only spinal curvature is fitted so far. Arm position, breathing and breast position differ between CT and films and are not yet modelled.</li>
<li>The rig does not model breathing, the diaphragm or gravity on organs. The films are at deep inspiration and the CT often is not, which is a large part of the mismatch.</li>
<li>The spine has three shape numbers in the rig, shared along the vertebrae by fixed fractions. A change concentrated in the thoracic spine may not be reachable.</li>
<li>The search runs on a simplified GPU blend of the bone motions; the final warp is the lab's CTWarper. On one patient the GPU search and the slower CPU search found different small poses.</li>
<li>The curvature proxy is the side-view angle between lines through T4 to T6 and T10 to T12 centroids. It is not a Cobb angle.</li>
<li>Turning the CT upright in the animation is an image rotation. It shows the change of posture the method has to account for; it is not part of the fit.</li>
<li>Research output. Not for clinical use.</li></ul>
<div class="chips"><span class="chip">CT and films: LIDC-IDRI (TCIA), CC BY 3.0</span><span class="chip">CT structures: TotalSegmentator</span><span class="chip">film structures: FleXray (CC BY-NC 4.0)</span><span class="chip">body model: MHR</span><span class="chip">film simulation: DiffDRR</span><span class="chip">rig and warp: 3d-mesh-demo-webcam</span></div>
</section>
<footer>Each animation: the CT as scanned (supine), the same CT turned upright, then five steps from the scanned shape to the fitted pose and back. Display grid 1.5 mm in the plane shown; the fit itself runs at 3 mm. Built on __DATE__ from the study's own outputs.</footer>
</div></body></html>
"""
import datetime
(site / "index.html").write_text(PAGE.replace("__STATS__", stats).replace("__CARDS__", card_html)
                                 .replace("__DATE__", datetime.date.today().isoformat()), encoding="utf-8")
print("wrote", site / "index.html", "patients:", len(cards))


