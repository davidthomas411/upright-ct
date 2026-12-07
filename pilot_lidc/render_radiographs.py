"""Render the downloaded LIDC-IDRI radiographs to PNG and write a metadata table.

Usage: python3 -I render_radiographs.py <source dir with cr_*/ folders> <output dir>
The source files are untrusted data: nothing from them is executed.
"""
import glob
import json
import os
import sys

import numpy as np
import pydicom
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)

meta = []
for path in sorted(glob.glob(os.path.join(src, "cr_*", "*.dcm"))):
    folder = os.path.basename(os.path.dirname(path))
    name = os.path.basename(path).replace(".dcm", "")
    try:
        ds = pydicom.dcmread(path)
        arr = ds.pixel_array.astype(np.float32)
    except Exception as exc:  # report, keep going
        meta.append({"file": f"{folder}/{name}", "error": repr(exc)})
        continue

    if arr.ndim > 2:
        arr = arr[..., 0]
    slope = float(getattr(ds, "RescaleSlope", 1) or 1)
    icpt = float(getattr(ds, "RescaleIntercept", 0) or 0)
    arr = arr * slope + icpt

    # robust display window on the central part of the image (ignore collimator borders)
    h, w = arr.shape
    core = arr[int(h * 0.1):int(h * 0.9), int(w * 0.1):int(w * 0.9)]
    lo, hi = np.percentile(core, [1.0, 99.7])
    img = np.clip((arr - lo) / max(hi - lo, 1e-6), 0, 1)
    if str(getattr(ds, "PhotometricInterpretation", "")) == "MONOCHROME1":
        img = 1.0 - img
    img = img ** 0.9
    pil = Image.fromarray((img * 255).astype(np.uint8), mode="L")

    # limit size for viewing
    scale = 1600 / max(pil.size)
    if scale < 1:
        pil = pil.resize((round(pil.size[0] * scale), round(pil.size[1] * scale)), Image.LANCZOS)

    orient = [str(x) for x in getattr(ds, "PatientOrientation", [])]
    out = f"{ds.PatientID}__{folder}__{name}.png"
    pil.save(os.path.join(dst, out))

    meta.append({
        "png": out,
        "patient": str(ds.PatientID),
        "folder": folder,
        "modality": str(getattr(ds, "Modality", "")),
        "orient": orient,
        "view_position": str(getattr(ds, "ViewPosition", "")),
        "series": str(getattr(ds, "SeriesDescription", "")),
        "study": str(getattr(ds, "StudyDescription", "")),
        "body_part": str(getattr(ds, "BodyPartExamined", "")),
        "rows": int(ds.Rows),
        "cols": int(ds.Columns),
        "photometric": str(getattr(ds, "PhotometricInterpretation", "")),
        "pixel_spacing": [float(x) for x in getattr(ds, "PixelSpacing", [])] if hasattr(ds, "PixelSpacing") else None,
        "burned_in": str(getattr(ds, "BurnedInAnnotation", "")),
        "sid": str(getattr(ds, "DistanceSourceToDetector", "")),
    })

with open(os.path.join(dst, "meta.json"), "w") as fh:
    json.dump(meta, fh, indent=1)
print(len(meta), "files processed")
for m in meta:
    if "error" in m:
        print("ERROR", m)
    else:
        print(m["patient"], m["modality"], m["orient"], m["rows"], "x", m["cols"], "|", m["series"], "|", m["study"])
