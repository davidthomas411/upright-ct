"""Task 0 check of one TotalSegmentator result: label volumes and one figure.

Usage: python -I scripts/env_seg_check.py <ct.nii.gz> <seg_ml.nii.gz> <out dir>
Writes <out dir>/seg_check.png (mid-coronal and mid-sagittal CT slices with bone label outlines) and
<out dir>/seg_labels.csv (label, voxels, volume in mL) for every label present.
"""
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import nibabel as nib
import numpy as np
from totalsegmentator.map_to_binary import class_map

KEY = ["femur_left", "femur_right", "humerus_left", "humerus_right", "vertebrae_C7", "sacrum", "hip_left", "hip_right",
       "vertebrae_T12", "vertebrae_L1", "vertebrae_L2", "vertebrae_L3", "vertebrae_L4", "vertebrae_L5"]


def main(ct_path, seg_path, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ct = nib.as_closest_canonical(nib.load(ct_path))
    seg = nib.as_closest_canonical(nib.load(seg_path))
    a = np.asarray(ct.dataobj, dtype=np.int16)
    s = np.asarray(seg.dataobj).astype(np.uint8)
    zooms = ct.header.get_zooms()[:3]
    vox_ml = float(np.prod(zooms)) / 1000.0
    names = class_map["total"]
    counts = np.bincount(s.ravel(), minlength=256)
    present = {names[i]: int(counts[i]) for i in names if counts[i] > 0}
    with open(out / "seg_labels.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["label", "voxels", "volume_ml"])
        for k, v in sorted(present.items()):
            w.writerow([k, v, round(v * vox_ml, 1)])
    verts = sorted(k for k in present if k.startswith("vertebrae_"))
    print("labels present:", len(present), "of", len(names))
    print("vertebrae:", len(verts), ", ".join(v.replace("vertebrae_", "") for v in verts))
    for k in KEY:
        print("  %-16s %s" % (k, ("%.1f mL" % (present[k] * vox_ml)) if k in present else "absent"))

    bone_ids = [i for i, n in names.items() if n.startswith(("vertebrae_", "sacrum", "hip_", "femur_", "rib_"))]
    bone = np.isin(s, bone_ids)
    idx = np.argwhere(np.isin(s, [i for i, n in names.items() if n.startswith("vertebrae_")]))
    cx, cy = (int(v) for v in idx[:, :2].mean(axis=0)) if len(idx) else (a.shape[0] // 2, a.shape[1] // 2)
    fig, axes = plt.subplots(1, 2, figsize=(10, 6))
    for ax, img, lab, asp, title in [
        (axes[0], a[:, cy, :].T, s[:, cy, :].T, zooms[2] / zooms[0], "coronal, through the vertebrae"),
        (axes[1], a[cx, :, :].T, s[cx, :, :].T, zooms[2] / zooms[1], "sagittal, through the vertebrae"),
    ]:
        ax.imshow(img, cmap="gray", vmin=-200, vmax=400, origin="lower", aspect=asp)
        m = np.ma.masked_where(~np.isin(lab, bone_ids), lab)
        ax.imshow(m, cmap="tab20", alpha=0.55, origin="lower", aspect=asp, interpolation="nearest")
        ax.set_title(title)
        ax.axis("off")
    fig.suptitle("TotalSegmentator bone labels on one CT Colonography supine scan (%d vertebrae labelled, bone voxels %d)"
                 % (len(verts), int(bone.sum())), fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "seg_check.png", dpi=130)
    print("wrote", out / "seg_check.png")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)
    main(*sys.argv[1:])
