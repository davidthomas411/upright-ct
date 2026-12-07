"""Check the rig-posed CT against structures segmented on the patient's real films.

The real films are segmented by FleXray (scripts/film_segment.py). The CT's own structures (TotalSegmentator) are
moved by the rig with the fitted pose, projected through the fitted cameras, and compared per structure with the
film masks: Dice of the silhouettes and distance between silhouette centroids on the detector (mm).
"Rest" is the CT as scanned (supine), projected through cameras refined on that CT.

  python -I scripts/film_seg_score.py <lab repo> <rig subject dir> <rig dir> <mhr_rest npz> <mhr_model.pt>
         <prep dir> <poses.pt> <fit summary.json> <film seg dir> <out dir>

Writes structures.csv, summary.json, overlay.png, cameras.pt and labels_rest / labels_fit (.nii.gz, 3 mm grid).
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import rig_film_fit as rf  # noqa: E402
from diffdrr.pose import convert  # noqa: E402

DEV = "cuda"
MIN_PATH = 3.0   # a detector pixel counts as inside a projected structure when the ray crosses more than this (mm)
MIN_PIX = 30     # structures smaller than this on either side are not scored


def ct_group(name):
    """TotalSegmentator structure name -> FleXray label name (or None)."""
    m = re.fullmatch(r"rib_(left|right)_(\d+)", name)
    if m:
        return "rib_" + m.group(2)
    m = re.fullmatch(r"vertebrae_([CTL])(\d+)", name)
    if m:
        return "vertebra_%s%s" % (m.group(1).lower(), m.group(2))
    for pre, g in (("lung_", "lungs"), ("kidney_", "kidneys"), ("scapula_", "scapulae"), ("clavicula_", "clavicles"),
                   ("humerus_", "humeri")):
        if name.startswith(pre):
            return g
    return name if name in ("heart", "liver", "spleen", "sternum") else None


def family(g):
    if g.startswith("rib_"):
        return "ribs"
    if g.startswith("vertebra_t"):
        return "thoracic vertebrae"
    if g.startswith("vertebra_"):
        return "other vertebrae"
    return g


def main():
    ap = argparse.ArgumentParser()
    for k in ("repo", "subject", "rig", "rest", "mhr", "prep", "poses", "fit", "seg", "out"):
        ap.add_argument(k)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rig = rf.Rig(a)
    W = rig.W
    films = rf.Films(Path(a.prep), rig)
    x = np.array(json.loads(Path(a.fit).read_text())["real"]["pose_found"])

    # CT structures as one label volume on the rig's CT grid
    groups, L = [], np.zeros(W.hu.shape, np.uint8)
    for f in sorted((Path(a.subject) / "segmentations").glob("*.nii.gz")):
        g = ct_group(f.name[:-7])
        if g is None:
            continue
        if g not in groups:
            groups.append(g)
        L[np.asarray(nib.load(str(f)).dataobj) > 0] = groups.index(g) + 1

    def warp(p):
        skin = rig.rest if not np.any(p) else rig.mhr.pose(p)[0]
        posed = W.atlas.pose(skin, spine="physio")
        fld = W.field(posed, skin)
        tv = [k for k in fld["bones"] if W.label_names[k].startswith("vertebrae_T")]
        X = np.vstack([fld["bones"][k][2] for k in tv])
        Y = np.vstack([fld["bones"][k][3] for k in tv])
        _, R, t = rig.ab.umeyama(Y, X, with_scale=False)
        src = W.source_positions(fld, (rig.G - t) @ R)
        return (W.sample(W.hu_c, src).reshape(rig.shape).astype(np.float32),
                W.sample(L, src, order=0, cval=0).reshape(rig.shape).astype(np.uint8))

    vol0, lab0 = warp(rf.params6(np.zeros(6)))
    vol1, lab1 = warp(rf.params6(x))
    for n, lab in (("labels_rest", lab0), ("labels_fit", lab1)):
        nib.save(nib.Nifti1Image(lab, rig.iso_affine), str(out / (n + ".nii.gz")))

    poses = torch.load(a.poses)
    rot = torch.cat([poses["frontal"]["rot"], poses["lateral"]["rot"]]).to(DEV)
    xyz = torch.cat([poses["frontal"]["xyz"], poses["lateral"]["xyz"]]).to(DEV)
    gt = rf.pt.norm(torch.stack([torch.tensor(films.films["frontal"]), torch.tensor(films.films["lateral"])])[:, None].to(DEV))
    cam0 = films.refine(vol0, rot, xyz, gt, 40)
    cam1 = films.refine(vol1, cam0[0], cam0[1], gt, 60)
    torch.save({"order": ["frontal", "lateral"], "rest": [c.cpu() for c in cam0], "fit": [c.cpu() for c in cam1],
                "pose_found": x.tolist()}, out / "cameras.pt")

    def project(lab, cam, k):
        films.drr.density = torch.from_numpy((lab == k).astype(np.float32)).to(DEV)
        with torch.no_grad():
            img = films.drr(convert(cam[0], cam[1], parameterization="euler_angles", convention="ZXY")).sum(1)
        return (img > MIN_PATH).cpu().numpy()          # 2 x H x W, frontal then lateral

    seg = np.load(Path(a.seg) / "film_seg.npz")
    names = json.loads((Path(a.seg) / "labels.json").read_text())
    views = ["frontal", "lateral"]
    mm = [films.meta[v]["pixel_mm"] for v in views]
    rows, sil = [], {}
    for gi, g in enumerate(groups):
        if g not in names:
            continue
        s0, s1 = project(lab0, cam0, gi + 1), project(lab1, cam1, gi + 1)
        sil[g] = (s0, s1)
        for vi, v in enumerate(views):
            fm = seg[v][names.index(g)] > 127
            if fm.sum() < MIN_PIX or s0[vi].sum() < MIN_PIX or s1[vi].sum() < MIN_PIX:
                continue
            r = {"structure": g, "family": family(g), "view": v, "film_pixels": int(fm.sum())}
            for tag, s in (("rest", s0[vi]), ("fit", s1[vi])):
                r["dice_" + tag] = 2 * float((fm & s).sum()) / float(fm.sum() + s.sum())
                d = (np.argwhere(s).mean(0) - np.argwhere(fm).mean(0)) * mm[vi]
                r["centroid_mm_" + tag] = float(np.linalg.norm(d))
                r["centroid_down_mm_" + tag] = float(d[0])
            rows.append(r)
    with open(out / "structures.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    summary = {"pose_found": x.tolist(), "min_path_mm": MIN_PATH, "families": {}}
    for fam in sorted({r["family"] for r in rows}):
        for v in views:
            rr = [r for r in rows if r["family"] == fam and r["view"] == v]
            if rr:
                summary["families"]["%s / %s" % (fam, v)] = {
                    "n_structures": len(rr),
                    **{k: float(np.median([r[k] for r in rr])) for k in
                       ("dice_rest", "dice_fit", "centroid_mm_rest", "centroid_mm_fit")}}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    for k, v in summary["families"].items():
        print("%-30s n=%2d  Dice %.2f -> %.2f   centroid %.1f -> %.1f mm" % (
            k, v["n_structures"], v["dice_rest"], v["dice_fit"], v["centroid_mm_rest"], v["centroid_mm_fit"]))

    # figure: film with film-segmented vertebrae / lungs / heart, and the CT's projected outlines before and after
    show = [g for g in groups if g in names and (g.startswith("vertebra_t") or g in ("lungs", "heart", "liver", "sternum"))]
    col = {"lungs": "#4aa3ff", "heart": "#ff5a5a", "liver": "#c98a3a", "sternum": "#ff66ff"}
    fig, ax = plt.subplots(2, 3, figsize=(15, 11.5))
    for vi, v in enumerate(views):
        img = films.films[v]
        lo, hi = np.percentile(img, [0.5, 99.5])
        titles = ("real %s film: structures found on the film (FleXray)" % v,
                  "CT as scanned (supine), projected", "CT posed by the rig, projected")
        for j in range(3):
            ax[vi, j].imshow(np.clip((img - lo) / (hi - lo), 0, 1), cmap="gray")
            ax[vi, j].set_title(titles[j], fontsize=9)
            ax[vi, j].axis("off")
            for g in show:
                c = col.get(g, "#ffd633")
                fm = seg[v][names.index(g)] > 127
                if j == 0:
                    if fm.sum() >= MIN_PIX:
                        ax[vi, j].contour(fm, [0.5], colors=c, linewidths=0.9)
                else:
                    if fm.sum() >= MIN_PIX:
                        ax[vi, j].contour(fm, [0.5], colors=c, linewidths=0.5, alpha=0.6, linestyles="dotted")
                    s = sil[g][j - 1][vi]
                    if s.sum() >= MIN_PIX:
                        ax[vi, j].contour(s, [0.5], colors=c, linewidths=0.9)
    fig.suptitle("Solid: outline shown in that panel. Dotted: the film's own outline, for comparison. "
                 "Yellow thoracic vertebrae, blue lungs, red heart, brown liver, pink sternum.", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "overlay.png", dpi=120)
    print("finished")


if __name__ == "__main__":
    main()
