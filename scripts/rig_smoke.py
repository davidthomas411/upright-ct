"""Run the lab's rig-driven CT warp (tools/ct_warp.py, CTWarper) on one subject with one body-model pose.

Usage: python -I scripts/rig_smoke.py <lab repo> <subject dir> <atlas prefix> <mhr_rest npz with joints> <mhr_model.pt>
           <out dir> [--phase 4] [--u 0.5] [--step 3.0]
The lab repo is imported read-only (no bytecode is written into it). The body-model pose is one of the repo's own demo
motions (tools/render_radiology.py PHASES; 4 = forward bend). The skin comes from mhr_model.pt through the repo's
bind_mhr_joints.MHR, in place of mhr-body.onnx, which is not on this PC.
Writes corr.npz (if absent), rig_smoke.png and rig_smoke.json to the out dir.
"""
import argparse
import json
import runpy
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    for k in ("repo", "subject", "atlas", "rest", "mhr", "out"):
        ap.add_argument(k)
    ap.add_argument("--phase", type=int, default=4)
    ap.add_argument("--u", type=float, default=0.5)
    ap.add_argument("--step", type=float, default=3.0)
    a = ap.parse_args()
    repo, out = Path(a.repo), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(repo))
    sys.path.insert(0, str(repo / "tools"))
    times = {}

    corr = out / "corr.npz"
    if not corr.exists():
        t0 = time.time()
        argv = sys.argv
        sys.argv = ["ct_correspondence.py", a.subject, a.rest, a.atlas, str(corr)]
        runpy.run_path(str(repo / "tools" / "ct_correspondence.py"), run_name="__main__")
        sys.argv = argv
        times["correspondence_s"] = round(time.time() - t0, 1)

    from bind_mhr_joints import MHR
    from ct_warp import CTWarper
    import render_radiology as rr

    rest = np.load(a.rest)["verts"].astype(float)
    mhr = MHR(a.mhr)
    v0 = mhr.pose()[0]
    rest_err_mm = float(np.abs(v0 - rest).max() * 1000)
    print("neutral body from mhr_model.pt against mhr_rest: max difference %.3f mm" % rest_err_mm)

    t0 = time.time()
    W = CTWarper(a.subject, str(corr), a.atlas, rest)
    times["warper_build_s"] = round(time.time() - t0, 1)

    name, fn = rr.PHASES[a.phase]
    p = np.zeros((1, 204), np.float32)
    for i, v in fn(a.u).items():
        p[0, i] = v
    skin = mhr.pose(p)[0]

    res, vols = {}, {}
    for label, sk in (("rest", rest), (name, skin)):
        t0 = time.time()
        posed = W.atlas.pose(sk, spine="physio")
        fld = W.field(posed, sk)
        vol, bone, axes, st = W.warped_volume(fld, step=a.step, soft_bone=True)
        times["warp_%s_s" % label.replace(" ", "_")] = round(time.time() - t0, 1)
        vols[label] = (vol, bone)
        rot = {}
        for k_, (Rb, tb, xs, ys) in fld["bones"].items():
            n = W.label_names[k_]
            ang = np.degrees(np.arccos(np.clip((np.trace(Rb) - 1) / 2, -1, 1)))
            rot[n] = (float(ang), float(np.linalg.norm(ys.mean(0) - xs.mean(0))))
        res[label] = rot

    vert = sorted(n for n in res[name] if n.startswith("vertebrae_"))
    print("bones moved rigidly:", len(res[name]), "vertebrae:", len(vert))
    for n in vert:
        print("  %-14s rest %.2f deg %.1f mm | %s %.1f deg %.1f mm" % ((n,) + res["rest"][n] + (name,) + res[name][n]))
    d0 = np.abs(vols["rest"][0] - np.asarray(vols["rest"][0]))  # placeholder zero; rest check is against the CT below
    rest_move = max(v[1] for v in res["rest"].values())

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(9, 11))
    for j, label in enumerate(("rest", name)):
        vol, bone = vols[label]
        ix = vol.shape[0] // 2
        ax[0, j].imshow(np.clip(vol[ix], -200, 400), cmap="gray", aspect="equal")
        ax[0, j].set_title("%s: sagittal slice through the volume centre" % label, fontsize=9)
        L = rr.radiograph(vol, bone, 0, a.step)
        ax[1, j].imshow(L, cmap="gray", aspect="equal")
        ax[1, j].set_title("%s: bone-only lateral projection" % label, fontsize=9)
        for q in ax[:, j]:
            q.axis("off")
    fig.suptitle("Lab rig (CTWarper, spine='physio') on %s: body-model pose '%s' (u=%.2f)" % (Path(a.subject).name, name, a.u),
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "rig_smoke.png", dpi=110)
    json.dump({"subject": a.subject, "atlas": a.atlas, "pose": name, "u": a.u, "step_mm": a.step, "times": times,
               "neutral_vs_rest_max_mm": rest_err_mm, "n_rigid_bones": len(res[name]),
               "max_bone_shift_at_rest_mm": rest_move,
               "vertebra_rotation_deg_shift_mm": {n: res[name][n] for n in vert}}, open(out / "rig_smoke.json", "w"), indent=1)
    print("times:", times, "max bone shift at rest pose (should be near 0): %.2f mm" % rest_move)


if __name__ == "__main__":
    main()
