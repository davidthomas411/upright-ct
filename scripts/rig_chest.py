"""Build the lab rig (atlas + CT correspondence) for a chest-only CT, without changing the lab repo.

Usage: python -I scripts/rig_chest.py <lab repo> <subject dir> <mhr_rest npz with joints> <reference atlas prefix> <out dir>

Why: anatomy/atlas_build.py register_to_mhr places a CT on the body model from five landmarks (femoral heads, humeral
heads, C7). A chest CT has no femoral heads and the arms are raised, so that fit fails (scale 1.36 on LIDC-IDRI-0166).
What this does instead, only when a hip landmark is missing: a similarity fit of the CT's thoracic vertebra, rib and
sternum centroids onto the same bones of a reference atlas the lab already built (for example atlas/subjects/s1159/atlas),
which is already in the body-model rest frame. The skin refinement that follows is the repo's own procedure (three
thin-plate rounds), with the band limited to the scanned length and to the rib cage width.
The replacement is installed in memory (anatomy.atlas_build.register_to_mhr is rebound for this process). The repo's
build() and tools/ct_correspondence.py then run unchanged. The same change as a diff is in patches/.
"""
import runpy
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np

REF_BONES = ("vertebrae_T", "rib_", "sternum")


def install(repo, ref_prefix, log=print):
    sys.path.insert(0, str(repo))
    sys.path.insert(0, str(Path(repo) / "tools"))
    from anatomy import atlas_build as ab
    from anatomy.runtime import Atlas
    from scipy.interpolate import RBFInterpolator
    from scipy.spatial import cKDTree

    original = ab.register_to_mhr
    ref = {s["name"]: np.asarray(s["centroid"], float) for s in Atlas(ref_prefix).structures
           if s["name"].startswith(REF_BONES)}
    info = {}

    def register(skin_v_mm, masks, affine, mhr_v, mhr_joints, rounds=(8.0, 3.0, 1.0), n_ctrl=900, verbose=True):
        lm = ab.ct_landmarks(masks, affine)
        if "lHip" in lm and "rHip" in lm:
            return original(skin_v_mm, masks, affine, mhr_v, mhr_joints, rounds, n_ctrl, verbose)
        names = sorted(n for n in masks if n in ref)
        src = np.array([ab.mask_points(masks[n], affine).mean(0) for n in names]) / 1000.0
        dst = np.array([ref[n] for n in names])
        s, R, t = ab.umeyama(src, dst)
        warp = ab.Warp(s / 1000.0, R, t)
        err = np.linalg.norm(warp(src * 1000.0) - dst, axis=1) * 1000
        info.update(n_bones=len(names), scale=float(s), residual_mean_mm=float(err.mean()), residual_max_mm=float(err.max()))
        # band: from the scan top to the scan bottom (2 cm inside each cut face), no wider than the rib cage + 4 cm
        cur = warp(skin_v_mm)
        y_top, y_bot = cur[:, 1].min() + 0.02, cur[:, 1].max() - 0.02
        ribs = np.vstack([ab.mask_points(masks[n], affine) for n in masks if n.startswith(("rib_", "sternum"))])
        xr = warp(ribs)[:, 0]
        x_mid, x_lim = 0.5 * (xr.min() + xr.max()), 0.5 * (xr.max() - xr.min()) + 0.04

        def in_band(p):
            return (p[:, 1] > y_top) & (p[:, 1] < y_bot) & (np.abs(p[:, 0] - x_mid) < x_lim)

        mhr_sel = np.flatnonzero(in_band(mhr_v))
        sub_tree = cKDTree(mhr_v[mhr_sel])
        rng = np.random.default_rng(0)
        d0 = sub_tree.query(cur[in_band(cur)])[0]
        info.update(skin_before_mean_mm=float(d0.mean() * 1000), band=[float(y_top), float(y_bot), float(x_lim)])
        for smooth in rounds:
            cur = warp(skin_v_mm)
            sel = np.flatnonzero(in_band(cur))
            sel = rng.choice(sel, min(n_ctrl, len(sel)), replace=False)
            d, j = sub_tree.query(cur[sel])
            tgt = mhr_v[mhr_sel[j]]
            keep = d < np.percentile(d, 85)
            f = RBFInterpolator(cur[sel][keep], (tgt - cur[sel])[keep], kernel="thin_plate_spline", smoothing=smooth * 1e-3,
                                degree=1)
            warp.fields.append(f)
        after = warp(skin_v_mm)
        d2 = sub_tree.query(after[in_band(after)])[0]
        info.update(skin_after_mean_mm=float(d2.mean() * 1000), skin_after_p95_mm=float(np.percentile(d2, 95) * 1000))
        if verbose:
            log("chest registration: %d bone centroids, scale %.3f, bone residual mean %.1f max %.1f mm; "
                "torso skin to body model mean %.1f mm before and %.1f mm after the skin rounds (p95 %.1f)" % (
                    len(names), s, err.mean(), err.max(), info["skin_before_mean_mm"], info["skin_after_mean_mm"],
                    info["skin_after_p95_mm"]))
        return warp, lm

    ab.register_to_mhr = register
    return ab, info


def main():
    repo, subject, rest, ref_prefix, out = sys.argv[1:6]
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    ab, info = install(repo, ref_prefix)
    t0 = time.time()
    ab.build(subject, rest, str(out / "atlas"))
    print("atlas build: %.0f s" % (time.time() - t0))
    t0 = time.time()
    argv = sys.argv
    sys.argv = ["ct_correspondence.py", subject, rest, str(out / "atlas"), str(out / "corr.npz")]
    runpy.run_path(str(Path(repo) / "tools" / "ct_correspondence.py"), run_name="__main__")
    sys.argv = argv
    print("correspondence: %.0f s" % (time.time() - t0))
    import json
    (out / "registration.json").write_text(json.dumps(info, indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 6:
        print(__doc__)
        sys.exit(1)
    main()
