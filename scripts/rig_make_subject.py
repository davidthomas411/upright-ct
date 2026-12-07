"""Make a subject folder in the layout the lab repo reads (ct.nii.gz + segmentations/<name>.nii.gz) from a CT and a
TotalSegmentator multilabel file.

Usage: python -I scripts/rig_make_subject.py <ct.nii.gz> <seg_ml.nii.gz> <out subject dir> [--mm 1.5]
Both volumes are resampled to an isotropic grid (CT linear, labels nearest), because the lab's reference subjects are
1.5 mm isotropic. Prints which of the five registration landmarks structures are present.
"""
import argparse
from pathlib import Path

import nibabel as nib
import numpy as np
import SimpleITK as sitk
from totalsegmentator.map_to_binary import class_map


def resample(img, mm, interp, default):
    sp, sz = np.array(img.GetSpacing()), np.array(img.GetSize())
    new = [int(round(s * n / mm)) for s, n in zip(sp, sz)]
    return sitk.Resample(img, new, sitk.Transform(), interp, img.GetOrigin(), (mm, mm, mm), img.GetDirection(), default,
                         img.GetPixelID())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ct")
    ap.add_argument("seg")
    ap.add_argument("out")
    ap.add_argument("--mm", type=float, default=1.5)
    a = ap.parse_args()
    out = Path(a.out)
    (out / "segmentations").mkdir(parents=True, exist_ok=True)
    ct = resample(sitk.ReadImage(a.ct), a.mm, sitk.sitkLinear, -1000)
    seg = resample(sitk.ReadImage(a.seg), a.mm, sitk.sitkNearestNeighbor, 0)
    sitk.WriteImage(ct, str(out / "ct.nii.gz"))
    tmp = out / "_seg_ml.nii.gz"
    sitk.WriteImage(seg, str(tmp))
    img = nib.load(str(tmp))
    lab = np.asanyarray(img.dataobj)
    names = class_map["total"]
    n = 0
    for k, name in names.items():
        m = lab == k
        if m.sum() * a.mm ** 3 < 1000:  # under 1 mL: skip fragments
            continue
        nib.save(nib.Nifti1Image(m.astype(np.uint8), img.affine), str(out / "segmentations" / (name + ".nii.gz")))
        n += 1
    del img
    tmp.unlink()
    print("CT grid", ct.GetSize(), "at", a.mm, "mm; structures written:", n)
    have = {p.name[:-7] for p in (out / "segmentations").glob("*.nii.gz")}
    for s in ("femur_left", "femur_right", "humerus_left", "humerus_right", "vertebrae_C7"):
        print("  landmark structure %-14s %s" % (s, "present" if s in have else "ABSENT"))
    print("  vertebrae:", sorted(x.replace("vertebrae_", "") for x in have if x.startswith("vertebrae_")))
    print("  ribs:", sum(x.startswith("rib_") for x in have), "sternum:", "sternum" in have)


if __name__ == "__main__":
    main()
