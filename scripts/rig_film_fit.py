"""Drive the lab rig (CTWarper, spine='physio') from a frontal and a lateral chest film.

Usage: python -I scripts/rig_film_fit.py <lab repo> <rig subject dir> <rig dir with atlas and corr.npz> <mhr_rest npz>
           <mhr_model.pt> <prep dir (polypose_prep.py)> <poses.pt from the rigid camera fit> <out dir>
           [--mode truth|real|both] [--maxfev 150] [--rounds 2]

The pose is six numbers: twist, side bend and flexion (MHR body-model parameters) for the two lower spine joints
(parameters 6/8/10 and 12/14/16, set equal) and for the two upper ones (18/19/20 and 21/22/23, set equal). For each
candidate pose: body model -> skin -> rig (atlas.pose, spine='physio') -> CTWarper field -> warped CT on the 3 mm
grid -> two simulated films (diffdrr) -> similarity to the films (PolyPose ImageLoss). Powell's method searches the six
numbers (no gradients; the rig is numpy). Between rounds the two camera poses are refined by gradient steps.
Before sampling, the posed spine is rigidly re-aligned to the rest spine (thoracic vertebrae), so the pose changes
shape and the cameras keep the position.

truth: pose the CT with known parameters (unequal across the four joints, so the six-number model cannot match it
exactly), simulate films with a different renderer plus gamma and noise, fit from zero, score bone positions.
real: fit the patient's real films.
"""
import argparse
import csv
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
import torch
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "ext" / "polypose" / "src"))
import polypose_trial as pt  # noqa: E402
from diffdrr.data import transform_hu_to_density  # noqa: E402
from diffdrr.drr import DRR  # noqa: E402
from diffdrr.pose import convert  # noqa: E402

DEV = "cuda"
LOW = ((6, 12), (8, 14), (10, 16))     # twist, side bend, flexion: lower two spine joints
HIGH = ((18, 21), (19, 22), (20, 23))  # same, upper two spine joints
TRUTH = {6: .02, 12: .03, 18: .01, 21: .02, 8: .03, 14: .02, 19: .04, 22: .01, 10: .06, 16: .10, 20: .12, 23: .08}


def params6(x):
    p = np.zeros((1, 204), np.float32)
    for k, idx in enumerate(LOW + HIGH):
        for i in idx:
            p[0, i] = x[k]
    return p


class Rig:
    def __init__(self, a):
        sys.path.insert(0, a.repo)
        sys.path.insert(0, str(Path(a.repo) / "tools"))
        from anatomy import atlas_build as ab
        from bind_mhr_joints import MHR
        from ct_warp import CTWarper
        self.ab = ab
        self.rest = np.load(a.rest)["verts"].astype(float)
        self.mhr = MHR(a.mhr)
        self.W = CTWarper(a.subject, str(Path(a.rig) / "corr.npz"), str(Path(a.rig) / "atlas"), self.rest)
        iso = nib.load(str(Path(a.prep) / "ct_iso.nii.gz"))
        self.iso_affine, self.shape = iso.affine, iso.shape
        ijk = np.stack(np.meshgrid(*[np.arange(n) for n in iso.shape], indexing="ij"), -1).reshape(-1, 3).astype(float)
        self.G = ab.vox_to_mhr_mm(ijk, iso.affine)
        self.n_eval = 0

    def warp(self, p):
        """p: 1 x 204 body-model parameters -> (HU volume on the 3 mm grid, {bone: (centroid, R)} in the re-aligned frame)."""
        W = self.W
        skin = self.rest if not np.any(p) else self.mhr.pose(p)[0]
        posed = W.atlas.pose(skin, spine="physio")
        fld = W.field(posed, skin)
        tv = [k for k in fld["bones"] if W.label_names[k].startswith("vertebrae_T")]
        X = np.vstack([fld["bones"][k][2] for k in tv])
        Y = np.vstack([fld["bones"][k][3] for k in tv])
        _, R, t = self.ab.umeyama(Y, X, with_scale=False)          # x ~ R y + t : posed spine back onto the rest spine
        y = (self.G - t) @ R                                       # grid point in the posed frame
        src = W.source_positions(fld, y)
        vol = W.sample(W.hu_c, src).reshape(self.shape).astype(np.float32)
        bones = {W.label_names[k]: ((b[3] @ R.T + t).mean(0), R @ b[0]) for k, b in fld["bones"].items()}
        self.n_eval += 1
        return vol, bones


class Films:
    def __init__(self, prep, rig):
        self.films, self.meta = pt.load_films(prep)
        self.drr = pt.make_drr(prep, self.meta, "PA")
        raw = torch.from_numpy(np.asarray(nib.load(str(prep / "ct_iso.nii.gz")).dataobj).astype(np.float32))[None]
        d0 = transform_hu_to_density(raw, 2.0)[0]
        if tuple(d0.shape) != tuple(self.drr.density.shape) or not torch.allclose(d0.to(DEV), self.drr.density, atol=1e-4):
            raise SystemExit("the renderer's volume is not the file's array as stored; grid mapping would be wrong")
        m = self.meta["frontal"]
        self.siddon = DRR(self.drr.subject, sdd=m["sdd_mm"], height=m["shape"][0], width=m["shape"][1], delx=m["pixel_mm"],
                          dely=m["pixel_mm"], renderer="siddon").to(DEV)
        self.sim = pt.similarity()

    @staticmethod
    def density(vol):
        return transform_hu_to_density(torch.from_numpy(vol)[None], 2.0)[0].to(DEV)

    def render(self, vol, rot, xyz, drr=None):
        drr = drr or self.drr
        drr.density = self.density(vol)
        return pt.norm(drr(convert(rot, xyz, parameterization="euler_angles", convention="ZXY")))

    def score(self, vol, rot, xyz, gt):
        with torch.no_grad():
            return self.sim(gt, self.render(vol, rot, xyz)).cpu().numpy()

    def refine(self, vol, rot, xyz, gt, iters):
        self.drr.density = self.density(vol)
        rot, xyz = torch.nn.Parameter(rot.clone()), torch.nn.Parameter(xyz.clone())
        opt = torch.optim.Adam([{"params": [rot], "lr": 2e-3}, {"params": [xyz], "lr": 0.5}], maximize=True)
        for _ in range(iters):
            img = pt.norm(self.drr(convert(rot, xyz, parameterization="euler_angles", convention="ZXY")))
            loss = self.sim(gt, img).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
        return rot.detach(), xyz.detach()


def fit(rig, films, gt, rot, xyz, a, tag):
    log = []
    vol0, bones0 = rig.warp(params6(np.zeros(6)))
    rot, xyz = films.refine(vol0, rot, xyz, gt, 40)
    s0 = films.score(vol0, rot, xyz, gt)
    print("%s: rest pose, cameras refined: similarity frontal %.4f lateral %.4f" % (tag, s0[0], s0[1]), flush=True)
    x = np.zeros(6)
    best = {"x": x.copy(), "f": -float(s0.mean()), "vol": vol0, "bones": bones0}
    t0 = time.time()

    for rnd in range(a.rounds):
        def cost(x_):
            vol, bones = rig.warp(params6(x_))
            f = -float(films.score(vol, rot, xyz, gt).mean())
            if f < best["f"]:
                best.update(x=np.array(x_), f=f, vol=vol, bones=bones)
            log.append([rnd, time.time() - t0, f] + [float(v) for v in x_])
            if len(log) % 25 == 0:
                print("  %s eval %d (%.0f s): best %.4f at %s" % (tag, len(log), time.time() - t0, -best["f"],
                                                                 np.round(best["x"], 3)), flush=True)
            return f
        minimize(cost, best["x"], method="Powell", bounds=[(-0.25, 0.25)] * 6,
                 options={"maxfev": a.maxfev, "xtol": 5e-3, "ftol": 1e-5})
        rot, xyz = films.refine(best["vol"], rot, xyz, gt, 30)
        best["f"] = -float(films.score(best["vol"], rot, xyz, gt).mean())
        print("%s round %d done: similarity %.4f, pose %s" % (tag, rnd + 1, -best["f"], np.round(best["x"], 3)), flush=True)
    s1 = films.score(best["vol"], rot, xyz, gt)
    return {"x": best["x"], "vol0": vol0, "bones0": bones0, "vol": best["vol"], "bones": best["bones"], "rot": rot, "xyz": xyz,
            "sim0": s0, "sim1": s1, "log": log, "seconds": time.time() - t0}


def kyphosis(bones):
    """Sagittal angle (degrees) between the centroid lines T4->T6 and T10->T12 (a proxy, not a Cobb angle)."""
    c = lambda n: bones["vertebrae_" + n][0][[1, 2]]
    u, v = c("T6") - c("T4"), c("T12") - c("T10")
    return float(np.degrees(np.arccos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1))))


def spine_rotation(bones, ref):
    """Rotation (degrees) of T1 relative to T12 compared with the rest pose."""
    Rrel = lambda b: b["vertebrae_T12"][1].T @ b["vertebrae_T1"][1]
    D = Rrel(ref).T @ Rrel(bones)
    return float(np.degrees(np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1))))


def errors(ab, bones, truth):
    """Centroid error (mm) of vertebrae and ribs against the truth, after one rigid alignment on the vertebra centroids."""
    vn = sorted(n for n in truth if n.startswith("vertebrae_"))
    rn = sorted(n for n in truth if n.startswith("rib_"))
    A, B = np.array([bones[n][0] for n in vn]), np.array([truth[n][0] for n in vn])
    _, R, t = ab.umeyama(A, B, with_scale=False)
    ev = np.linalg.norm(A @ R.T + t - B, axis=1)
    er = np.linalg.norm(np.array([bones[n][0] for n in rn]) @ R.T + t - np.array([truth[n][0] for n in rn]), axis=1)
    return ev, er


def panel(films, res, gt, path, title, names):
    with torch.no_grad():
        b = films.render(res["vol0"], res["rot"], res["xyz"]).cpu().numpy()
        f = films.render(res["vol"], res["rot"], res["xyz"]).cpu().numpy()
    g = gt.cpu().numpy()
    fig, ax = plt.subplots(2, 4, figsize=(13, 8))
    for r, key in enumerate(("frontal", "lateral")):
        for c, (im, tt) in enumerate(((g[r, 0], names[0] % key), (b[r, 0], "CT at rest pose (%.3f)" % res["sim0"][r]),
                                      (f[r, 0], "CT posed by the rig (%.3f)" % res["sim1"][r]))):
            ax[r, c].imshow(im, cmap="gray"); ax[r, c].set_title(tt, fontsize=8); ax[r, c].axis("off")
        ax[r, 3].imshow(f[r, 0] - b[r, 0], cmap="bwr", vmin=-1.5, vmax=1.5)
        ax[r, 3].set_title("posed minus rest", fontsize=8); ax[r, 3].axis("off")
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=110)


def main():
    ap = argparse.ArgumentParser()
    for k in ("repo", "subject", "rig", "rest", "mhr", "prep", "poses", "out"):
        ap.add_argument(k)
    ap.add_argument("--mode", default="both")
    ap.add_argument("--maxfev", type=int, default=150)
    ap.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    rig = Rig(a)
    films = Films(Path(a.prep), rig)
    poses = torch.load(a.poses)
    rot = torch.cat([poses["frontal"]["rot"], poses["lateral"]["rot"]]).to(DEV)
    xyz = torch.cat([poses["frontal"]["xyz"], poses["lateral"]["xyz"]]).to(DEV)
    print("set-up %.0f s" % (time.time() - t0), flush=True)
    t0 = time.time()
    vol0, bones0 = rig.warp(params6(np.zeros(6)))
    t1 = time.time()
    rig.warp(params6(np.full(6, 0.05)))
    print("one rig warp: %.1f s (rest), %.1f s (posed)" % (t1 - t0, time.time() - t1), flush=True)
    summary = {"kyphosis_rest_deg": kyphosis(bones0)}

    if a.mode in ("truth", "both"):
        p = np.zeros((1, 204), np.float32)
        for i, v in TRUTH.items():
            p[0, i] = v
        volT, bonesT = rig.warp(p)
        torch.manual_seed(0)
        with torch.no_grad():
            img = films.siddon(convert(rot, xyz, parameterization="euler_angles", convention="ZXY"), ) if False else None
            films.siddon.density = films.density(volT)
            raw = films.siddon(convert(rot, xyz, parameterization="euler_angles", convention="ZXY")).sum(1, keepdim=True)
            raw = (raw / raw.amax(dim=(-1, -2), keepdim=True)) ** 0.7
            raw = raw + 0.02 * torch.randn_like(raw)
            gt = pt.norm(raw)
        res = fit(rig, films, gt, rot, xyz, a, "truth")
        ev0, er0 = errors(rig.ab, bones0, bonesT)
        ev1, er1 = errors(rig.ab, res["bones"], bonesT)
        tr = {"evals": len(res["log"]), "seconds": res["seconds"], "pose_found": [float(v) for v in res["x"]],
              "similarity_rest": [float(v) for v in res["sim0"]], "similarity_fit": [float(v) for v in res["sim1"]],
              "vertebra_error_rest_mm": [float(np.median(ev0)), float(ev0.max())],
              "vertebra_error_fit_mm": [float(np.median(ev1)), float(ev1.max())],
              "rib_error_rest_mm": [float(np.median(er0)), float(er0.max())],
              "rib_error_fit_mm": [float(np.median(er1)), float(er1.max())],
              "n_vertebrae": len(ev0), "n_ribs": len(er0),
              "kyphosis_deg": {"rest": kyphosis(bones0), "fit": kyphosis(res["bones"]), "truth": kyphosis(bonesT)},
              "T1_vs_T12_rotation_deg": {"fit": spine_rotation(res["bones"], bones0), "truth": spine_rotation(bonesT, bones0)}}
        summary["truth"] = tr
        print(json.dumps(tr, indent=1), flush=True)
        panel(films, res, gt, out / "truth_fit.png",
              "Known pose applied by the rig, films simulated, pose fitted from zero (LIDC-IDRI-0166 CT)",
              ("simulated %s film (truth)",))
        with open(out / "truth_log.csv", "w", newline="") as f:
            csv.writer(f).writerows([["round", "seconds", "cost", "twist_lo", "bend_lo", "flex_lo", "twist_hi", "bend_hi",
                                      "flex_hi"]] + res["log"])

    if a.mode in ("real", "both"):
        gt = pt.norm(torch.stack([torch.tensor(films.films["frontal"]), torch.tensor(films.films["lateral"])])[:, None].to(DEV))
        res = fit(rig, films, gt, rot, xyz, a, "real")
        rr = {"evals": len(res["log"]), "seconds": res["seconds"], "pose_found": [float(v) for v in res["x"]],
              "similarity_rest": [float(v) for v in res["sim0"]], "similarity_fit": [float(v) for v in res["sim1"]],
              "kyphosis_deg": {"rest": kyphosis(bones0), "fit": kyphosis(res["bones"])},
              "T1_vs_T12_rotation_deg": spine_rotation(res["bones"], bones0)}
        vn = sorted(n for n in bones0 if n.startswith("vertebrae_"))
        with open(out / "real_vertebrae.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["vertebra", "rotation_vs_rest_deg", "shift_vs_rest_mm"])
            for n in vn:
                D = bones0[n][1].T @ res["bones"][n][1]
                w.writerow([n, round(float(np.degrees(np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1)))), 2),
                            round(float(np.linalg.norm(res["bones"][n][0] - bones0[n][0])), 2)])
        nib.save(nib.Nifti1Image(res["vol"].astype(np.int16), rig.iso_affine), str(out / "ct_rig_posed.nii.gz"))
        summary["real"] = rr
        print(json.dumps(rr, indent=1), flush=True)
        panel(films, res, gt, out / "real_fit.png", "Rig fitted to the real films of LIDC-IDRI-0166", ("real %s film",))
        with open(out / "real_log.csv", "w", newline="") as f:
            csv.writer(f).writerows([["round", "seconds", "cost", "twist_lo", "bend_lo", "flex_lo", "twist_hi", "bend_hi",
                                      "flex_hi"]] + res["log"])
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print("finished", flush=True)


if __name__ == "__main__":
    main()
