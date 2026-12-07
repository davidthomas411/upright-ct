"""PolyPose trial on one LIDC patient: fit a supine CT to the patient's frontal and lateral chest films.

Usage: python -I scripts/polypose_trial.py <prep dir> <out dir> <stage> [options]
Stages:
  init    render simulated films from the CT at guessed camera poses, next to the real films (geometry check)
  rigid   fit one rigid camera pose per film (6 degrees of freedom each), save poses.pt and a figure
  poly    run PolyPose (one rigid transform per bone, blended between bones) on both films, save the warped CT and a figure

PolyPose is used from ext/polypose/src (MIT licence, Gopalakrishnan, Dey, Golland 2025), unmodified. Its weight field is
computed here with scipy in place of cupy; the formula is the same (mass / (1 + distance^2), normalised).
"""
import argparse
import json
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ext" / "polypose" / "src"))

from diffdrr.data import read  # noqa: E402
from diffdrr.drr import DRR  # noqa: E402
from diffdrr.pose import RigidTransform, convert  # noqa: E402

DEV = "cuda"


def load_films(prep):
    z = np.load(prep / "films.npz")
    meta = {m["key"]: m for m in json.loads((prep / "films.json").read_text())}
    return {k: z[k] for k in z.files}, meta


def norm(img):
    """Sum the per-label channels the renderer returns, then standardise each image. Output B x 1 x H x W."""
    img = img.sum(dim=1, keepdim=True)
    m = img.mean(dim=(-1, -2), keepdim=True)
    s = img.std(dim=(-1, -2), keepdim=True) + 1e-6
    return (img - m) / s


def make_drr(prep, meta, orientation, resample=None, bone=2.0):
    kw = {"resample_target": resample} if resample else {}
    subject = read(str(prep / "ct_iso.nii.gz"), str(prep / "bodies.nii.gz"), orientation=orientation,
                   bone_attenuation_multiplier=bone, **kw)
    m = meta["frontal"]
    drr = DRR(subject, sdd=m["sdd_mm"], height=m["shape"][0], width=m["shape"][1], delx=m["pixel_mm"], dely=m["pixel_mm"],
              renderer="trilinear", voxel_shift=0.0).to(DEV)
    return drr


def pose_from(rot_deg, xyz):
    rot = torch.tensor([rot_deg], dtype=torch.float32, device=DEV) * torch.pi / 180
    t = torch.tensor([xyz], dtype=torch.float32, device=DEV)
    return convert(rot, t, parameterization="euler_angles", convention="ZXY")


def show(ax, img, title):
    ax.imshow(img, cmap="gray")
    ax.set_title(title, fontsize=8)
    ax.axis("off")


def stage_init(prep, out, a):
    films, meta = load_films(prep)
    drr = make_drr(prep, meta, a.orientation)
    dist = a.source_to_centre
    cands = {"frontal rot z 0": (0, 0, 0), "frontal rot z 180": (180, 0, 0),
             "lateral rot z +90": (90, 0, 0), "lateral rot z -90": (-90, 0, 0)}
    fig, axes = plt.subplots(2, 3, figsize=(10, 8))
    show(axes[0, 0], films["frontal"], "real frontal film")
    show(axes[1, 0], films["lateral"], "real lateral film")
    with torch.no_grad():
        for (name, rot), ax in zip(cands.items(), [axes[0, 1], axes[0, 2], axes[1, 1], axes[1, 2]]):
            img = drr(pose_from(rot, (0.0, dist, 0.0)))[0, 0].cpu().numpy()
            show(ax, img, "simulated: " + name)
    fig.suptitle("orientation=%s, source to volume centre %.0f mm" % (a.orientation, dist), fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "init_check.png", dpi=110)
    print("wrote", out / "init_check.png")


def similarity():
    from polypose.loss import ImageLoss
    return ImageLoss()


def stage_rigid(prep, out, a):
    films, meta = load_films(prep)
    drr = make_drr(prep, meta, a.orientation)
    sim = similarity()
    starts = {"frontal": [a.frontal_rot, 0.0, 0.0], "lateral": [a.lateral_rot, 0.0, 0.0]}
    result = {}
    fig, axes = plt.subplots(2, 3, figsize=(10, 8))
    for row, key in enumerate(["frontal", "lateral"]):
        gt = norm(torch.tensor(films[key], device=DEV)[None, None])
        best = None
        for dz in a.z_starts:
            rot = torch.nn.Parameter(torch.tensor([starts[key]], device=DEV) * torch.pi / 180)
            xyz = torch.nn.Parameter(torch.tensor([[0.0, a.source_to_centre, dz]], device=DEV))
            opt = torch.optim.Adam([{"params": [rot], "lr": 5e-3}, {"params": [xyz], "lr": 2.0}], maximize=True)
            first = None
            for it in range(a.rigid_iters):
                pose = convert(rot, xyz, parameterization="euler_angles", convention="ZXY")
                img = norm(drr(pose))
                loss = sim(gt, img).mean()
                if it == 0:
                    first = (loss.item(), img.detach()[0, 0].cpu().numpy())
                opt.zero_grad()
                loss.backward()
                opt.step()
            with torch.no_grad():
                pose = convert(rot, xyz, parameterization="euler_angles", convention="ZXY")
                img = norm(drr(pose))
                final = sim(gt, img).mean().item()
            print("%s start dz %+.0f: similarity %.3f -> %.3f, rot deg %s, xyz %s" % (
                key, dz, first[0], final, np.round(rot.detach().cpu().numpy()[0] * 180 / np.pi, 1),
                np.round(xyz.detach().cpu().numpy()[0], 1)))
            if best is None or final > best["sim"]:
                best = {"sim": final, "sim_start": first[0], "start_img": first[1], "img": img[0, 0].cpu().numpy(),
                        "rot": rot.detach().clone(), "xyz": xyz.detach().clone()}
        result[key] = {"rot": best["rot"].cpu(), "xyz": best["xyz"].cpu(), "sim": best["sim"], "sim_start": best["sim_start"]}
        show(axes[row, 0], films[key], "real %s film" % key)
        show(axes[row, 1], best["start_img"], "simulated, start (similarity %.3f)" % best["sim_start"])
        show(axes[row, 2], best["img"], "simulated, rigid fit (similarity %.3f)" % best["sim"])
    torch.save(result, out / "poses.pt")
    fig.tight_layout()
    fig.savefig(out / "rigid_fit.png", dpi=110)
    print("wrote", out / "rigid_fit.png")


def compute_weights(mask, spacing):
    """Same formula as polypose.weights.compute_weights with weightfn='gravity', computed with scipy."""
    labels = [int(v) for v in np.unique(mask) if v > 0]
    masses = np.array([(mask == v).sum() for v in labels], dtype=np.float64)
    masses = masses / masses.sum()
    w = np.zeros((len(labels),) + mask.shape, dtype=np.float32)
    for i, v in enumerate(labels):
        d = ndimage.distance_transform_edt(mask != v, sampling=spacing)
        w[i] = masses[i] / (d ** 2 + 1)
    w /= w.sum(axis=0, keepdims=True)
    return labels, torch.from_numpy(w)


def stage_poly(prep, out, a):
    from polypose import PolyPose
    films, meta = load_films(prep)
    poses0 = torch.load(out / "poses.pt")
    rot = torch.cat([poses0["frontal"]["rot"], poses0["lateral"]["rot"]]).to(DEV)
    xyz = torch.cat([poses0["frontal"]["xyz"], poses0["lateral"]["xyz"]]).to(DEV)
    cam = convert(rot, xyz, parameterization="euler_angles", convention="ZXY")
    gt = norm(torch.stack([torch.tensor(films["frontal"]), torch.tensor(films["lateral"])])[:, None].to(DEV))
    sim = similarity()

    drr = make_drr(prep, meta, a.orientation)
    mask = drr.subject.mask.data.squeeze().numpy()
    labels, weights = compute_weights(mask, drr.subject.volume.spacing)
    print("rigid bodies:", len(labels), "weights", tuple(weights.shape), "%.0f MB" % (weights.numel() * 4 / 1e6))
    torch.cuda.reset_peak_memory_stats()
    model = PolyPose(drr, weights).to(DEV)
    opt = torch.optim.Adam([{"params": [model.poses_rot], "lr": a.lr_rot}, {"params": [model.poses_xyz], "lr": a.lr_xyz}],
                           maximize=True)
    t0 = time.time()
    hist = []
    with torch.no_grad():
        before = norm(model(cam))
        s_before = sim(gt, before)
    for it in range(a.poly_iters):
        img = norm(model(cam))
        loss = sim(gt, img)
        opt.zero_grad()
        loss.mean().backward()
        opt.step()
        hist.append([float(v) for v in loss.detach().cpu()])
        if it % 25 == 0:
            print("iter %3d similarity frontal %.4f lateral %.4f" % (it, hist[-1][0], hist[-1][1]))
    with torch.no_grad():
        after = norm(model(cam))
        s_after = sim(gt, after)
        fold = (model.warp.jacdet < 0).to(torch.float32).mean().item() * 100
    secs = time.time() - t0
    peak = torch.cuda.max_memory_allocated() / 1e9
    print("time %.0f s, peak GPU memory %.2f GB, folding %.3f %%" % (secs, peak, fold))
    print("similarity before", [round(float(v), 4) for v in s_before], "after", [round(float(v), 4) for v in s_after])

    rot_deg = model.poses_rot.detach().cpu().numpy() * 180 / np.pi
    xyz_mm = model.poses_xyz.detach().cpu().numpy()
    names = {}
    import csv
    with open(prep / "bodies.csv") as f:
        for r in csv.DictReader(f):
            names[int(r["label"])] = r["name"]
    with open(out / "body_transforms.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["label", "name", "rot_x_deg", "rot_y_deg", "rot_z_deg", "rot_norm_deg", "t_x", "t_y", "t_z", "t_norm"])
        for i, v in enumerate(labels):
            w.writerow([v, names.get(v, "")] + [round(float(x), 3) for x in rot_deg[i]] + [round(float(np.linalg.norm(rot_deg[i])), 3)]
                       + [round(float(x), 3) for x in xyz_mm[i]] + [round(float(np.linalg.norm(xyz_mm[i])), 3)])
    wv, wm = model.warp_subject()
    wv.save(out / "ct_warped.nii.gz")
    wm.save(out / "bodies_warped.nii.gz")
    (out / "poly_run.json").write_text(json.dumps({
        "bodies": len(labels), "iters": a.poly_iters, "seconds": secs, "peak_gpu_gb": peak, "folding_percent": fold,
        "similarity_before": [float(v) for v in s_before], "similarity_after": [float(v) for v in s_after],
        "history": hist}, indent=1))

    fig, axes = plt.subplots(2, 4, figsize=(13, 8))
    for row, key in enumerate(["frontal", "lateral"]):
        g = gt[row, 0].cpu().numpy()
        b = before[row, 0].cpu().numpy()
        af = after[row, 0].cpu().numpy()
        show(axes[row, 0], g, "real %s film" % key)
        show(axes[row, 1], b, "CT, rigid camera fit (%.3f)" % float(s_before[row]))
        show(axes[row, 2], af, "CT after PolyPose (%.3f)" % float(s_after[row]))
        axes[row, 3].imshow(af - b, cmap="bwr", vmin=-1.5, vmax=1.5)
        axes[row, 3].set_title("after minus before", fontsize=8)
        axes[row, 3].axis("off")
    fig.tight_layout()
    fig.savefig(out / "polypose_fit.png", dpi=110)
    print("wrote", out / "polypose_fit.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prep")
    ap.add_argument("out")
    ap.add_argument("stage", choices=["init", "rigid", "poly"])
    ap.add_argument("--orientation", default="PA")
    ap.add_argument("--source-to-centre", type=float, default=1650.0)
    ap.add_argument("--frontal-rot", type=float, default=0.0)
    ap.add_argument("--lateral-rot", type=float, default=90.0)
    ap.add_argument("--z-starts", type=float, nargs="+", default=[0.0])
    ap.add_argument("--rigid-iters", type=int, default=150)
    ap.add_argument("--poly-iters", type=int, default=150)
    ap.add_argument("--lr-rot", type=float, default=1e-2)
    ap.add_argument("--lr-xyz", type=float, default=1.0)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    {"init": stage_init, "rigid": stage_rigid, "poly": stage_poly}[a.stage](Path(a.prep), out, a)


if __name__ == "__main__":
    main()
