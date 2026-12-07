"""Known-truth test of fitting a CT to two films, and the same fit with neighbouring bones coupled.

Usage: python -I scripts/polypose_truth_test.py <prep dir> <trial dir with poses.pt> <out dir> [--lams 0 1e-4 1e-3]

1. Truth. The CT is posed with a kinematic chain: each joint from T12/T11 up to T5/T4 flexes and bends sideways by an equal
   share of a set total, vertebrae above follow, each rib follows its vertebra plus its own rotation, sternum follows T5,
   shoulder girdle follows T2. The warp that makes the truth image is written here and is not PolyPose's: bones move exactly
   rigidly and tissue between them is blended with inverse cubed distance to the moved bones.
2. Films. Two films are simulated from the posed CT with the Siddon renderer at the camera poses fitted to the real films,
   then given a gamma curve and noise. The fit uses the trilinear renderer and is not told the pose.
3. Fit. PolyPose from the unposed CT, once free and once per coupling weight. Coupling adds a penalty on the difference in
   rigid motion between neighbouring vertebrae, each rib and its vertebra, sternum and T5, shoulder girdle and T2.
4. Score. Vertebra and rib centroid error and Dice against the truth, before and after each fit.
5. The same fits on the real films, where there is no truth: similarity, spread of rotation between neighbours, bone volume.
"""
import argparse
import csv
import json
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
import torch
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import polypose_trial as T  # noqa: E402

from diffdrr.data import read  # noqa: E402
from diffdrr.drr import DRR  # noqa: E402
from diffdrr.pose import convert  # noqa: E402
from polypose import PolyPose  # noqa: E402

DEV = "cuda"
CHAIN = ["L2", "L1"] + ["T%d" % i for i in range(12, 0, -1)] + ["C7"]


def rot_about(axis, deg, pivot):
    a = np.deg2rad(deg)
    c, s = np.cos(a), np.sin(a)
    R = {0: [[1, 0, 0], [0, c, -s], [0, s, c]], 1: [[c, 0, s], [0, 1, 0], [-s, 0, c]], 2: [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis]
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = pivot - M[:3, :3] @ pivot
    return M


def load_names(prep):
    return {int(r["label"]): r["name"] for r in csv.DictReader(open(prep / "bodies.csv"))}


def centroids(mask, mm):
    out = {}
    for k in np.unique(mask):
        if k > 0:
            out[int(k)] = np.argwhere(mask == k).mean(0) * mm
    return out


def truth_transforms(names, cen, flex_total, lat_total, rib_deg, flex_sign):
    by = {n: k for k, n in names.items()}
    Tm = {}
    prev = None
    joints = [("T%d" % (i + 1), "T%d" % i) for i in range(11, 3, -1)]  # T12/T11 ... T5/T4: eight joints
    for v in CHAIN:
        k = by.get("vertebrae_" + v)
        if k is None:
            continue
        if prev is None:
            Tm[k] = np.eye(4)
        else:
            pk, pv = prev
            M = Tm[pk].copy()
            if (pv, v) in joints:
                j = 0.5 * (cen[pk] + cen[k])
                M = M @ rot_about(0, flex_sign * flex_total / len(joints), j) @ rot_about(1, lat_total / len(joints), j)
            Tm[k] = M
        prev = (k, v)
    for k, n in names.items():
        if n.startswith("rib_"):
            lvl = "vertebrae_T" + n.split("_")[-1]
            if lvl in by and by[lvl] in Tm:
                Tm[k] = Tm[by[lvl]] @ rot_about(0, rib_deg, cen[by[lvl]])
        elif n == "sternum" and "vertebrae_T5" in by:
            Tm[k] = Tm[by["vertebrae_T5"]]
        elif n.startswith(("clavicula", "scapula", "humerus")) and "vertebrae_T2" in by:
            Tm[k] = Tm[by["vertebrae_T2"]]
    for k in names:
        Tm.setdefault(k, np.eye(4))
    return Tm


def pose_volume(ct, mask, Tm, mm):
    """Backward warp: exact rigid motion in each moved bone, inverse cubed distance blend elsewhere."""
    shape = ct.shape
    grid = np.stack(np.meshgrid(*[np.arange(s) for s in shape], indexing="ij"), -1).reshape(-1, 3).astype(np.float32) * mm
    num = np.zeros_like(grid)
    den = np.zeros(len(grid), dtype=np.float32)
    for k, M in Tm.items():
        Mi = np.linalg.inv(M)
        src = (grid @ Mi[:3, :3].T.astype(np.float32) + Mi[:3, 3].astype(np.float32))
        moved = ndimage.map_coordinates((mask == k).astype(np.float32), (src / mm).T, order=0, mode="constant").reshape(shape) > 0.5
        if moved.sum() == 0:
            continue
        d = ndimage.distance_transform_edt(~moved, sampling=(mm, mm, mm)).reshape(-1).astype(np.float32)
        w = 1.0 / (d ** 3 + 1e-3)
        num += w[:, None] * src
        den += w
    src = (num / den[:, None] / mm).T
    ct2 = ndimage.map_coordinates(ct, src, order=1, mode="constant", cval=-1000.0).reshape(shape)
    m2 = ndimage.map_coordinates(mask, src, order=0, mode="constant").reshape(shape)
    return ct2.astype(np.float32), m2.astype(mask.dtype)


def kyphosis_proxy(cen, names):
    """Angle in the sagittal (j, k) plane between the centroid lines T4 to T6 and T10 to T12, degrees."""
    by = {n: k for k, n in names.items()}
    try:
        p = [cen[by["vertebrae_T%d" % i]] for i in (4, 6, 10, 12)]
    except KeyError:
        return float("nan")
    u, v = (p[1] - p[0])[1:], (p[3] - p[2])[1:]
    c = np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v))
    return float(np.degrees(np.arccos(np.clip(c, -1, 1))))


def coupling_pairs(names, labels):
    by = {n: labels.index(k) for k, n in names.items() if k in labels}
    pairs = []
    vs = [by["vertebrae_" + v] for v in CHAIN if "vertebrae_" + v in by]
    pairs += list(zip(vs[:-1], vs[1:]))
    for n, i in by.items():
        if n.startswith("rib_"):
            lvl = "vertebrae_T" + n.split("_")[-1]
            if lvl in by:
                pairs.append((i, by[lvl]))
        elif n == "sternum" and "vertebrae_T5" in by:
            pairs.append((i, by["vertebrae_T5"]))
        elif n.startswith(("clavicula", "scapula", "humerus")) and "vertebrae_T2" in by:
            pairs.append((i, by["vertebrae_T2"]))
    return torch.tensor(pairs, device=DEV)


def fit(drr, weights, cam, gt, lam, pairs, iters, lr_rot=1e-2, lr_xyz=1.0):
    sim = T.similarity()
    model = PolyPose(drr, weights).to(DEV)
    opt = torch.optim.Adam([{"params": [model.poses_rot], "lr": lr_rot}, {"params": [model.poses_xyz], "lr": lr_xyz}], maximize=True)
    with torch.no_grad():
        s0 = sim(gt, T.norm(model(cam)))
    for _ in range(iters):
        s = sim(gt, T.norm(model(cam))).mean()
        if lam > 0:
            dr = (model.poses_rot[pairs[:, 0]] - model.poses_rot[pairs[:, 1]]) * 100.0  # radians times 100 mm lever arm
            dt = model.poses_xyz[pairs[:, 0]] - model.poses_xyz[pairs[:, 1]]
            s = s - lam * (dr.pow(2).sum(-1) + dt.pow(2).sum(-1)).mean()
        opt.zero_grad()
        s.backward()
        opt.step()
    with torch.no_grad():
        img = T.norm(model(cam))
        s1 = sim(gt, img)
        fold = (model.warp.jacdet < 0).float().mean().item() * 100
        wv, wm = model.warp.warp_subject()
    return {"model": model, "sim0": s0.cpu().numpy(), "sim1": s1.cpu().numpy(), "fold": fold, "img": img[:, 0].cpu().numpy(),
            "mask": wm.cpu().numpy().astype(np.int32), "vol": wv.cpu().numpy(),
            "rot_deg": model.poses_rot.detach().cpu().numpy() * 180 / np.pi, "xyz": model.poses_xyz.detach().cpu().numpy()}


def score(mask_fit, mask_truth, names, mm):
    rows = []
    for k, n in names.items():
        a, b = mask_fit == k, mask_truth == k
        if a.sum() < 20 or b.sum() < 20:
            continue
        ce = float(np.linalg.norm(np.argwhere(a).mean(0) - np.argwhere(b).mean(0)) * mm)
        dice = float(2 * (a & b).sum() / (a.sum() + b.sum()))
        rows.append((n, ce, dice))
    return rows


def group_stats(rows, prefix):
    r = [x for x in rows if x[0].startswith(prefix)]
    ce = np.array([x[1] for x in r])
    di = np.array([x[2] for x in r])
    return len(r), float(np.median(ce)), float(ce.max()), float(np.median(di))


def plausibility(res, names, labels, mask0):
    by = {n: labels.index(k) for k, n in names.items() if k in labels}
    vs = [by["vertebrae_" + v] for v in CHAIN if "vertebrae_" + v in by]
    d = np.linalg.norm(res["rot_deg"][vs[:-1]] - res["rot_deg"][vs[1:]], axis=1)
    ratios = []
    for k, n in names.items():
        if n.startswith("vertebrae_") and (mask0 == k).sum() > 0:
            ratios.append((res["mask"] == k).sum() / (mask0 == k).sum())
    return float(np.median(d)), float(d.max()), float(min(ratios)), float(max(ratios))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prep")
    ap.add_argument("trial")
    ap.add_argument("out")
    ap.add_argument("--lams", type=float, nargs="+", default=[0.0, 1e-4, 1e-3])
    ap.add_argument("--iters", type=int, default=200)
    ap.add_argument("--flex", type=float, default=7.0)
    ap.add_argument("--lat", type=float, default=3.0)
    ap.add_argument("--rib", type=float, default=4.0)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    prep, trial, out = Path(a.prep), Path(a.trial), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(a.seed)
    rng = np.random.default_rng(a.seed)

    names = load_names(prep)
    ct_img = nib.load(str(prep / "ct_iso.nii.gz"))
    mm = float(ct_img.header.get_zooms()[0])
    ct = np.asarray(ct_img.dataobj).astype(np.float32)
    mask = np.asarray(nib.load(str(prep / "bodies.nii.gz")).dataobj).astype(np.int32)
    cen0 = centroids(mask, mm)

    # Truth: choose the flexion sign that increases the kyphosis proxy.
    best = None
    for sgn in (1.0, -1.0):
        Tm = truth_transforms(names, cen0, a.flex, a.lat, a.rib, sgn)
        ct_t, mask_t = pose_volume(ct, mask, Tm, mm)
        ky = kyphosis_proxy(centroids(mask_t, mm), names)
        if best is None or ky > best[0]:
            best = (ky, ct_t, mask_t, sgn)
    ky_t, ct_t, mask_t, sgn = best
    ky_0 = kyphosis_proxy(cen0, names)
    print("kyphosis proxy: original %.1f deg, truth %.1f deg (flexion sign %+.0f)" % (ky_0, ky_t, sgn))
    nib.save(nib.Nifti1Image(ct_t, ct_img.affine), str(out / "ct_truth.nii.gz"))
    nib.save(nib.Nifti1Image(mask_t.astype(np.uint8), ct_img.affine), str(out / "bodies_truth.nii.gz"))

    films, meta = T.load_films(prep)
    p0 = torch.load(trial / "poses.pt")
    rot = torch.cat([p0["frontal"]["rot"], p0["lateral"]["rot"]]).to(DEV)
    xyz = torch.cat([p0["frontal"]["xyz"], p0["lateral"]["xyz"]]).to(DEV)
    cam = convert(rot, xyz, parameterization="euler_angles", convention="ZXY")

    # Simulated films from the truth, different renderer, gamma and noise.
    m = meta["frontal"]
    subj_t = read(str(out / "ct_truth.nii.gz"), str(out / "bodies_truth.nii.gz"), orientation="PA", bone_attenuation_multiplier=2.0)
    drr_t = DRR(subj_t, sdd=m["sdd_mm"], height=m["shape"][0], width=m["shape"][1], delx=m["pixel_mm"], dely=m["pixel_mm"],
                renderer="siddon").to(DEV)
    with torch.no_grad():
        sim_films = drr_t(cam).sum(dim=1, keepdim=True)
    sim_films = (sim_films / sim_films.amax(dim=(-1, -2), keepdim=True)).clamp(min=0) ** 0.7
    sim_films = sim_films + 0.02 * torch.tensor(rng.standard_normal(tuple(sim_films.shape)), dtype=torch.float32, device=DEV)
    gt_sim = T.norm(sim_films)
    gt_real = T.norm(torch.stack([torch.tensor(films["frontal"]), torch.tensor(films["lateral"])])[:, None].to(DEV))

    drr = T.make_drr(prep, meta, "PA")
    mask_s = drr.subject.mask.data.squeeze().numpy()
    assert mask_s.shape == mask.shape and (mask_s == mask).mean() > 0.999, "subject mask differs from the file on disk"
    labels, weights = T.compute_weights(mask_s, drr.subject.volume.spacing)
    pairs = coupling_pairs(names, labels)
    print("bodies %d, coupling pairs %d" % (len(labels), len(pairs)))

    base = score(mask, mask_t, names, mm)
    summary = {"kyphosis_proxy": {"original": ky_0, "truth": ky_t}, "truth_settings": {"flex": a.flex, "lat": a.lat, "rib": a.rib},
               "baseline": {}, "synthetic": {}, "real": {}}
    for g in ("vertebrae_", "rib_"):
        summary["baseline"][g] = group_stats(base, g)
    rows_csv = [("unfitted", n, ce, d) for n, ce, d in base]
    fig, axes = plt.subplots(2, 2 + len(a.lams), figsize=(3.2 * (2 + len(a.lams)), 7.5))
    with torch.no_grad():
        img0 = T.norm(PolyPose(drr, weights).to(DEV)(cam))[:, 0].cpu().numpy()
    for r in range(2):
        T.show(axes[r, 0], gt_sim[r, 0].cpu().numpy(), "simulated film from the posed CT")
        T.show(axes[r, 1], img0[r], "unposed CT")

    for i, lam in enumerate(a.lams):
        t0 = time.time()
        res = fit(drr, weights, cam, gt_sim, lam, pairs, a.iters)
        sc = score(res["mask"], mask_t, names, mm)
        ky = kyphosis_proxy(centroids(res["mask"], mm), names)
        pl = plausibility(res, names, labels, mask)
        summary["synthetic"][str(lam)] = {"vertebrae_": group_stats(sc, "vertebrae_"), "rib_": group_stats(sc, "rib_"),
                                         "kyphosis_proxy": ky, "sim_before": res["sim0"].tolist(), "sim_after": res["sim1"].tolist(),
                                         "fold_percent": res["fold"], "neighbour_rot_diff_median_max": pl[:2],
                                         "vertebra_volume_ratio_min_max": pl[2:], "seconds": time.time() - t0}
        rows_csv += [("synthetic lam=%g" % lam, n, ce, d) for n, ce, d in sc]
        for r in range(2):
            T.show(axes[r, 2 + i], res["img"][r], "fit, coupling %g" % lam)
        print("synthetic lam %-7g vertebra centroid error median %.1f max %.1f mm; rib median %.1f mm; kyphosis %.1f deg" % (
            lam, *group_stats(sc, "vertebrae_")[1:3], group_stats(sc, "rib_")[1], ky))
        del res
        torch.cuda.empty_cache()
    fig.tight_layout()
    fig.savefig(out / "truth_test.png", dpi=110)

    figr, axr = plt.subplots(2, 1 + len(a.lams), figsize=(3.2 * (1 + len(a.lams)), 7.5))
    for r, key in enumerate(["frontal", "lateral"]):
        T.show(axr[r, 0], gt_real[r, 0].cpu().numpy(), "real %s film" % key)
    for i, lam in enumerate(a.lams):
        res = fit(drr, weights, cam, gt_real, lam, pairs, a.iters)
        pl = plausibility(res, names, labels, mask)
        ky = kyphosis_proxy(centroids(res["mask"], mm), names)
        summary["real"][str(lam)] = {"sim_before": res["sim0"].tolist(), "sim_after": res["sim1"].tolist(), "fold_percent": res["fold"],
                                    "neighbour_rot_diff_median_max": pl[:2], "vertebra_volume_ratio_min_max": pl[2:],
                                    "kyphosis_proxy": ky, "max_vertebra_rot_deg": float(np.linalg.norm(res["rot_deg"], axis=1).max())}
        for r in range(2):
            T.show(axr[r, 1 + i], res["img"][r], "fit, coupling %g (%.3f)" % (lam, float(res["sim1"][r])))
        print("real lam %-7g similarity %s; neighbour rotation difference median %.1f max %.1f deg; vertebra volume %.0f%% to %.0f%%; kyphosis %.1f" % (
            lam, np.round(res["sim1"], 3), pl[0], pl[1], 100 * pl[2], 100 * pl[3], ky))
        del res
        torch.cuda.empty_cache()
    figr.tight_layout()
    figr.savefig(out / "real_films_coupling.png", dpi=110)

    with open(out / "truth_scores.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["fit", "bone", "centroid_error_mm", "dice"])
        for r in rows_csv:
            w.writerow([r[0], r[1], round(r[2], 2), round(r[3], 3)])
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print("baseline (unposed CT against truth): vertebra median %.1f max %.1f mm; rib median %.1f mm" % (
        *summary["baseline"]["vertebrae_"][1:3], summary["baseline"]["rib_"][1]))


if __name__ == "__main__":
    main()
