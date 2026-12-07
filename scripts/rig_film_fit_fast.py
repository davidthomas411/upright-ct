"""GPU version of the rig film fit (see rig_film_fit.py for the method and the arguments; same command line).

What is the same: the pose (six body-model numbers), the lab chain body model -> skin -> atlas.pose(spine='physio') ->
per-bone rigid motion in the CT frame (CTWarper.bone_ct_positions), the film simulator, the similarity, Powell's search.
What differs, during the search only: the CT is moved on the GPU by blending the bones' rigid motions (each bone exact
inside its own voxels, inverse-cube distance weights elsewhere) in place of CTWarper.field + source_positions, which
also uses soft-tissue and skin landmarks and runs on the CPU. After the search the best pose is applied once with the
full CTWarper; the reported similarity, bone positions and warped CT come from that.
Extra options: --maxfev, --rounds, --mode as before.
"""
import csv
import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
import nibabel as nib
import numpy as np
import torch
from scipy import ndimage
from scipy.optimize import minimize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig_film_fit as rf  # noqa: E402
from diffdrr.data import transform_hu_to_density  # noqa: E402
from diffdrr.pose import convert  # noqa: E402

DEV = "cuda"


class FastRig(rf.Rig):
    def __init__(self, a):
        super().__init__(a)
        W, ab = self.W, self.ab
        self.vol0, self.bones0 = self.warp(rf.params6(np.zeros(6)))
        self.base = torch.from_numpy(self.vol0 + 1000.0).to(DEV)[None, None]
        # bone labels on the 3 mm grid, and one weight volume per bone
        lab = W.sample(W.bone_id, self.G, order=0, cval=0).reshape(self.shape)
        names = [n for n in W.names if ab.is_bone(n) and not n.startswith(("humerus_", "femur_")) and n in W.label_id]
        self.bone_names, w = [], []
        for n in names:
            m = lab == W.label_id[n]
            if m.sum() < 5:
                continue
            d = ndimage.distance_transform_edt(~m, sampling=(3.0, 3.0, 3.0))
            w.append(torch.from_numpy((1.0 / (d + 1.5) ** 3).astype(np.float32)))
            self.bone_names.append(n)
        w = torch.stack(w).to(DEV)
        own = torch.from_numpy(np.stack([lab == W.label_id[n] for n in self.bone_names])).to(DEV)
        anyb = own.any(0, keepdim=True)
        w = torch.where(anyb, own.to(w.dtype), w)                  # inside a bone: that bone only (exact rigid motion)
        self.w = w / w.sum(0, keepdim=True)
        self.xs = {n: W.v_ct[n][::2] for n in self.bone_names}
        M = ab.CT_TO_MHR @ self.iso_affine[:3, :3]
        b = ab.CT_TO_MHR @ self.iso_affine[:3, 3]
        self.Minv = torch.from_numpy(np.linalg.inv(M)).float().to(DEV)
        self.b = torch.from_numpy(b).float().to(DEV)
        self.Gt = torch.from_numpy(self.G).float().to(DEV).reshape(self.shape + (3,))
        self.size = torch.tensor(self.shape, device=DEV).float()

    def bone_motions(self, p):
        """-> {bone: (R, t)} rest -> posed in the CT frame (mm), after re-aligning the posed thoracic spine to rest."""
        W, ab = self.W, self.ab
        skin = self.rest if not np.any(p) else self.mhr.pose(p)[0]
        posed = W.atlas.pose(skin, spine="physio")
        mot, X, Y = {}, [], []
        for n in self.bone_names:
            xs = self.xs[n]
            ys = W.bone_ct_positions(n, posed[n])[::2]
            _, Rb, tb = ab.umeyama(xs, ys, with_scale=False)
            mot[n] = (Rb, tb)
            if n.startswith("vertebrae_T"):
                X.append(xs); Y.append(xs @ Rb.T + tb)
        _, R, t = ab.umeyama(np.vstack(Y), np.vstack(X), with_scale=False)
        return {n: (R @ Rb, R @ tb + t) for n, (Rb, tb) in mot.items()}

    def warp_fast(self, p):
        mot = self.bone_motions(p)
        inv = np.stack([np.hstack([Rb.T, (-Rb.T @ tb)[:, None]]) for Rb, tb in (mot[n] for n in self.bone_names)])
        A = torch.einsum("kxyz,kij->xyzij", self.w, torch.from_numpy(inv).float().to(DEV))
        src = torch.einsum("xyzij,xyzj->xyzi", A[..., :3], self.Gt) + A[..., 3]
        ijk = (src - self.b) @ self.Minv.T
        g = 2 * ijk / (self.size - 1) - 1
        vol = torch.nn.functional.grid_sample(self.base, g[None][..., [2, 1, 0]], mode="bilinear", padding_mode="zeros",
                                              align_corners=True)[0, 0] - 1000.0
        bones = {n: ((self.xs[n] @ mot[n][0].T + mot[n][1]).mean(0), mot[n][0]) for n in self.bone_names}
        self.n_eval += 1
        return vol, bones


def density(vol):
    if isinstance(vol, np.ndarray):
        vol = torch.from_numpy(vol)
    return transform_hu_to_density(vol.to(DEV)[None], 2.0)[0]


rf.Films.density = staticmethod(density)


def fit(rig, films, gt, rot, xyz, a, tag):
    log = []
    rot, xyz = films.refine(rig.vol0, rot, xyz, gt, 40)
    x = np.zeros(6)
    best = {"x": x.copy(), "f": -float(films.score(rig.warp_fast(rf.params6(x))[0], rot, xyz, gt).mean())}
    t0 = time.time()
    for rnd in range(a.rounds):
        def cost(x_):
            vol, _ = rig.warp_fast(rf.params6(x_))
            f = -float(films.score(vol, rot, xyz, gt).mean())
            if f < best["f"]:
                best.update(x=np.array(x_), f=f)
            log.append([rnd, time.time() - t0, f] + [float(v) for v in x_])
            return f
        minimize(cost, best["x"], method="Powell", bounds=[(-0.25, 0.25)] * 6,
                 options={"maxfev": a.maxfev, "xtol": 5e-3, "ftol": 1e-5})
        rot, xyz = films.refine(rig.warp_fast(rf.params6(best["x"]))[0], rot, xyz, gt, 30)
        best["f"] = -float(films.score(rig.warp_fast(rf.params6(best["x"]))[0], rot, xyz, gt).mean())
        print("%s round %d: %d evaluations, %.0f s, similarity (GPU blend) %.4f, pose %s" % (
            tag, rnd + 1, len(log), time.time() - t0, -best["f"], np.round(best["x"], 3)), flush=True)
    search_s = time.time() - t0
    t1 = time.time()
    vol, bones = rig.warp(rf.params6(best["x"]))                   # the full CTWarper, once
    final_s = time.time() - t1
    s0 = films.score(rig.vol0, rot, xyz, gt)
    s1 = films.score(vol, rot, xyz, gt)
    sf = films.score(rig.warp_fast(rf.params6(best["x"]))[0], rot, xyz, gt)
    print("%s: similarity rest %.4f / %.4f, CTWarper at the found pose %.4f / %.4f, GPU blend %.4f / %.4f; search %.0f s, "
          "final CTWarper warp %.1f s" % (tag, s0[0], s0[1], s1[0], s1[1], sf[0], sf[1], search_s, final_s), flush=True)
    return {"x": best["x"], "vol0": rig.vol0, "bones0": rig.bones0, "vol": vol, "bones": bones, "rot": rot, "xyz": xyz,
            "sim0": s0, "sim1": s1, "sim_fast": sf, "log": log, "seconds": search_s + final_s}


def main():
    import argparse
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
    rig = FastRig(a)
    films = rf.Films(Path(a.prep), rig)
    poses = torch.load(a.poses)
    rot = torch.cat([poses["frontal"]["rot"], poses["lateral"]["rot"]]).to(DEV)
    xyz = torch.cat([poses["frontal"]["xyz"], poses["lateral"]["xyz"]]).to(DEV)
    setup_s = time.time() - t0
    t0 = time.time()
    for _ in range(5):
        rig.warp_fast(rf.params6(np.full(6, 0.05)))
    torch.cuda.synchronize()
    print("set-up %.0f s; one GPU pose %.3f s; rigid bones %d" % (setup_s, (time.time() - t0) / 5, len(rig.bone_names)),
          flush=True)
    bones0 = rig.bones0
    summary = {"kyphosis_rest_deg": rf.kyphosis(bones0), "setup_seconds": setup_s}

    if a.mode in ("truth", "both"):
        p = np.zeros((1, 204), np.float32)
        for i, v in rf.TRUTH.items():
            p[0, i] = v
        volT, bonesT = rig.warp(p)                                  # truth made with the full CTWarper
        torch.manual_seed(0)
        with torch.no_grad():
            films.siddon.density = density(volT)
            raw = films.siddon(convert(rot, xyz, parameterization="euler_angles", convention="ZXY")).sum(1, keepdim=True)
            raw = (raw / raw.amax(dim=(-1, -2), keepdim=True)) ** 0.7
            gt = rf.pt.norm(raw + 0.02 * torch.randn_like(raw))
        res = fit(rig, films, gt, rot, xyz, a, "truth")
        ev0, er0 = rf.errors(rig.ab, bones0, bonesT)
        ev1, er1 = rf.errors(rig.ab, res["bones"], bonesT)
        summary["truth"] = {
            "evals": len(res["log"]), "seconds": res["seconds"], "pose_found": [float(v) for v in res["x"]],
            "similarity_rest": [float(v) for v in res["sim0"]], "similarity_fit": [float(v) for v in res["sim1"]],
            "vertebra_error_rest_mm": [float(np.median(ev0)), float(ev0.max())],
            "vertebra_error_fit_mm": [float(np.median(ev1)), float(ev1.max())],
            "rib_error_rest_mm": [float(np.median(er0)), float(er0.max())],
            "rib_error_fit_mm": [float(np.median(er1)), float(er1.max())],
            "kyphosis_deg": {"rest": rf.kyphosis(bones0), "fit": rf.kyphosis(res["bones"]), "truth": rf.kyphosis(bonesT)},
            "T1_vs_T12_rotation_deg": {"fit": rf.spine_rotation(res["bones"], bones0),
                                       "truth": rf.spine_rotation(bonesT, bones0)}}
        print(json.dumps(summary["truth"]), flush=True)
        rf.panel(films, res, gt, out / "truth_fit.png", "Known rig pose, GPU search, final warp by CTWarper",
                 ("simulated %s film (truth)",))

    if a.mode in ("real", "both"):
        gt = rf.pt.norm(torch.stack([torch.tensor(films.films["frontal"]), torch.tensor(films.films["lateral"])])[:, None].to(DEV))
        res = fit(rig, films, gt, rot, xyz, a, "real")
        summary["real"] = {
            "evals": len(res["log"]), "seconds": res["seconds"], "pose_found": [float(v) for v in res["x"]],
            "similarity_rest": [float(v) for v in res["sim0"]], "similarity_fit": [float(v) for v in res["sim1"]],
            "similarity_fit_gpu_blend": [float(v) for v in res["sim_fast"]],
            "kyphosis_deg": {"rest": rf.kyphosis(bones0), "fit": rf.kyphosis(res["bones"])},
            "T1_vs_T12_rotation_deg": rf.spine_rotation(res["bones"], bones0)}
        vn = sorted(n for n in bones0 if n.startswith("vertebrae_"))
        with open(out / "real_vertebrae.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["vertebra", "rotation_vs_rest_deg", "shift_vs_rest_mm"])
            for n in vn:
                D = bones0[n][1].T @ res["bones"][n][1]
                w.writerow([n, round(float(np.degrees(np.arccos(np.clip((np.trace(D) - 1) / 2, -1, 1)))), 2),
                            round(float(np.linalg.norm(res["bones"][n][0] - bones0[n][0])), 2)])
        nib.save(nib.Nifti1Image(res["vol"].astype(np.int16), rig.iso_affine), str(out / "ct_rig_posed.nii.gz"))
        print(json.dumps(summary["real"]), flush=True)
        rf.panel(films, res, gt, out / "real_fit.png", "Rig fitted to the real films (GPU search, final warp by CTWarper)",
                 ("real %s film",))
        with open(out / "real_log.csv", "w", newline="") as f:
            csv.writer(f).writerows([["round", "seconds", "cost", "twist_lo", "bend_lo", "flex_lo", "twist_hi", "bend_hi",
                                      "flex_hi"]] + res["log"])
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print("finished", flush=True)


if __name__ == "__main__":
    main()
