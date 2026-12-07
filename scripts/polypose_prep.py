"""Prepare one LIDC patient for the PolyPose trial.

Usage: python -I scripts/polypose_prep.py <ct.nii.gz> <seg_ml.nii.gz> <film dicom dir> <out dir> [--mm 3.0]

Writes to <out dir>:
  ct_iso.nii.gz     CT resampled to isotropic voxels, everything outside the body set to -1000 HU (couch removed)
  bodies.nii.gz     label map 1..K, one label per rigid body (each vertebra, each rib, sternum, clavicles, scapulae, humeri)
  bodies.csv        label, TotalSegmentator name, volume in mL
  films.npz         each film as float32, bone bright, at reduced size, with its pixel size in mm and header facts
Downloaded files are untrusted: nothing from them is executed.
"""
import argparse
import csv
import json
from pathlib import Path

import nibabel as nib
import numpy as np
import pydicom
import SimpleITK as sitk
from scipy import ndimage
from totalsegmentator.map_to_binary import class_map

RIGID_PREFIXES = ("vertebrae_", "rib_", "sternum", "clavicula_", "scapula_", "humerus_", "sacrum", "costal_cartilages")


def resample(img, mm, nearest):
    size = [int(round(s * sp / mm)) for s, sp in zip(img.GetSize(), img.GetSpacing())]
    f = sitk.ResampleImageFilter()
    f.SetOutputSpacing((mm, mm, mm))
    f.SetSize(size)
    f.SetOutputOrigin(img.GetOrigin())
    f.SetOutputDirection(img.GetDirection())
    f.SetInterpolator(sitk.sitkNearestNeighbor if nearest else sitk.sitkLinear)
    f.SetDefaultPixelValue(0 if nearest else -1000)
    return f.Execute(img)


def body_mask(hu):
    m = hu > -300
    lab, n = ndimage.label(m)
    if n == 0:
        return m
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    m = lab == (1 + int(np.argmax(sizes)))
    for k in range(m.shape[0]):  # axial slices (z is the first numpy axis in SimpleITK arrays)
        m[k] = ndimage.binary_fill_holes(m[k])
    return ndimage.binary_opening(m, iterations=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ct")
    ap.add_argument("seg")
    ap.add_argument("films")
    ap.add_argument("out")
    ap.add_argument("--mm", type=float, default=3.0)
    ap.add_argument("--film-mm", type=float, default=1.5, help="target film pixel size at the detector")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    ct = sitk.ReadImage(a.ct)
    seg = sitk.ReadImage(a.seg)
    ct_r = resample(ct, a.mm, nearest=False)
    seg_r = resample(seg, a.mm, nearest=True)
    hu = sitk.GetArrayFromImage(ct_r).astype(np.float32)
    lab = sitk.GetArrayFromImage(seg_r).astype(np.int32)
    bm = body_mask(hu)
    hu[~bm] = -1000.0
    hu = np.clip(hu, -1000, 3000)

    names = class_map["total"]
    bodies = np.zeros(lab.shape, dtype=np.uint8)
    rows = []
    k = 0
    vox_ml = a.mm ** 3 / 1000.0
    for idx in sorted(names):
        name = names[idx]
        if not name.startswith(RIGID_PREFIXES) or name == "costal_cartilages":
            continue
        m = lab == idx
        n = int(m.sum())
        if n * vox_ml < 2.0:  # skip fragments under 2 mL
            continue
        k += 1
        bodies[m] = k
        rows.append((k, name, round(n * vox_ml, 1)))
    with open(out / "bodies.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["label", "name", "volume_ml"])
        w.writerows(rows)

    o = sitk.GetImageFromArray(hu)
    o.CopyInformation(ct_r)
    sitk.WriteImage(o, str(out / "ct_iso.nii.gz"))
    b = sitk.GetImageFromArray(bodies)
    b.CopyInformation(ct_r)
    sitk.WriteImage(b, str(out / "bodies.nii.gz"))
    print("CT", ct_r.GetSize(), "at", a.mm, "mm; rigid bodies:", k)
    print("  " + ", ".join(r[1] for r in rows))
    print("orientation:", "".join(nib.aff2axcodes(nib.load(str(out / "ct_iso.nii.gz")).affine)))

    films = {}
    meta = []
    for f in sorted(Path(a.films).iterdir()):
        try:
            ds = pydicom.dcmread(f)
        except Exception:
            continue
        if "PixelData" not in ds:
            continue
        px = ds.pixel_array.astype(np.float32)
        if str(ds.get("PhotometricInterpretation", "")) == "MONOCHROME1":
            px = px.max() - px
        sp = [float(v) for v in (ds.get("ImagerPixelSpacing") or ds.get("PixelSpacing") or [0, 0])]
        step = max(1, int(round(a.film_mm / sp[0]))) if sp[0] > 0 else 8
        h, w_ = (px.shape[0] // step) * step, (px.shape[1] // step) * step
        small = px[:h, :w_].reshape(h // step, step, w_ // step, step).mean(axis=(1, 3))
        orient = [str(v) for v in (ds.get("PatientOrientation") or [])]
        # Row direction L or R means a frontal film; A or P means a lateral film.
        view = "frontal" if orient and orient[0] in ("L", "R") else ("lateral" if orient and orient[0] in ("A", "P") else "unknown")
        key = view if view not in films else view + "_" + f.stem
        films[key] = small
        meta.append({"key": key, "file": f.name, "view": view, "patient_orientation": orient,
                     "pixel_mm": sp[0] * step, "sdd_mm": float(ds.get("DistanceSourceToDetector") or 0),
                     "source_to_patient_mm": float(ds.get("DistanceSourceToPatient") or 0),
                     "shape": list(small.shape), "view_position": str(ds.get("ViewPosition", "")),
                     "patient_position": str(ds.get("PatientPosition", "")), "min": float(small.min()), "max": float(small.max())})
        print("film", key, small.shape, "pixel %.3f mm" % (sp[0] * step), "orientation", orient)
    np.savez_compressed(out / "films.npz", **films)
    (out / "films.json").write_text(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
