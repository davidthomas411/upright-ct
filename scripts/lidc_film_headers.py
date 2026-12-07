"""Download LIDC-IDRI radiograph series and read the view of every image from its DICOM header.

Usage: python -I scripts/lidc_film_headers.py <pairs.csv> <data dir> <out dir> [--min-images 2] [--workers 4]
Each series goes to its own new folder <data dir>/<patient>_film. A folder that already holds files is not downloaded
again. Writes film_images.csv (one row per image), film_patients.csv (one row per patient) and thumbs.png.
View rule: PatientOrientation row direction L or R = frontal, A or P = lateral. If that tag is empty, ViewPosition
PA or AP = frontal, and LL, RL, LAT or LATERAL = lateral. Otherwise unknown.
"""
import argparse
import csv
import io
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pydicom

BASE = "https://services.cancerimagingarchive.net/nbia-api/services/v1/getImage"


def download(uid, out):
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        return "kept"
    url = BASE + "?" + urllib.parse.urlencode({"SeriesInstanceUID": uid})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=900) as r:
                data = r.read()
            zf = zipfile.ZipFile(io.BytesIO(data))
            for name in zf.namelist():
                base = Path(name).name
                if base:
                    (out / base).write_bytes(zf.read(name))
            return "downloaded"
        except Exception as e:  # network errors are retried, then reported
            err = repr(e)
    return "failed: " + err


def view_of(ds):
    po = [str(x) for x in (ds.get("PatientOrientation") or [])]
    vp = str(ds.get("ViewPosition", "") or "").upper().strip()
    if len(po) == 2 and po[0]:
        c = po[0][0].upper()
        if c in "LR":
            return "frontal"
        if c in "AP":
            return "lateral"
    if vp in ("PA", "AP"):
        return "frontal"
    if vp in ("LL", "RL", "LAT", "LATERAL", "RLD", "LLD"):
        return "lateral"
    return "unknown"


def thumb(ds, n=96):
    a = ds.pixel_array.astype(np.float32)
    if a.ndim != 2:
        return np.zeros((n, n), np.float32)
    lo, hi = np.percentile(a, [1, 99])
    a = np.clip((a - lo) / max(hi - lo, 1e-6), 0, 1)
    if str(ds.get("PhotometricInterpretation", "")) == "MONOCHROME1":
        a = 1 - a
    side = max(a.shape)
    pad = np.zeros((side, side), np.float32)
    pad[: a.shape[0], : a.shape[1]] = a
    idx = (np.arange(n) * side / n).astype(int)
    return pad[np.ix_(idx, idx)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pairs")
    ap.add_argument("data")
    ap.add_argument("out")
    ap.add_argument("--min-images", type=int, default=2)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    data, out = Path(a.data), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(a.pairs, newline="", encoding="utf-8") as f:
        pairs = [r for r in csv.DictReader(f) if int(r["film_n_images"]) >= a.min_images]
    print("series to read:", len(pairs))

    def job(r):
        return r["patient"], download(r["film_series_uid"], data / (r["patient"] + "_film"))

    with ThreadPoolExecutor(a.workers) as ex:
        status = dict(ex.map(job, pairs))
    print("download status:", {s: list(status.values()).count(s) for s in set(status.values())})

    images, patients, thumbs = [], [], []
    for r in pairs:
        p = r["patient"]
        rows = []
        for fp in sorted((data / (p + "_film")).glob("*.dcm")):
            try:
                ds = pydicom.dcmread(str(fp))
            except Exception as e:
                rows.append({"patient": p, "file": fp.name, "view": "unreadable", "error": repr(e)})
                continue
            try:
                t = thumb(ds)
            except Exception:
                t = np.zeros((96, 96), np.float32)
            ps = ds.get("ImagerPixelSpacing") or ds.get("PixelSpacing") or ["", ""]
            row = {
                "patient": p, "file": fp.name, "view": view_of(ds),
                "patient_orientation": "\\".join(str(x) for x in (ds.get("PatientOrientation") or [])),
                "view_position": str(ds.get("ViewPosition", "") or ""),
                "series_desc": str(ds.get("SeriesDescription", "") or ""),
                "processing_desc": str(ds.get("AcquisitionDeviceProcessingDescription", "") or ""),
                "protocol": str(ds.get("ProtocolName", "") or ""),
                "body_part": str(ds.get("BodyPartExamined", "") or ""),
                "image_type": "\\".join(str(x) for x in (ds.get("ImageType") or [])),
                "rows": ds.get("Rows", ""), "cols": ds.get("Columns", ""), "pixel_mm": str(ps[0]),
                "sdd_mm": str(ds.get("DistanceSourceToDetector", "") or ""),
                "source_patient_mm": str(ds.get("DistanceSourceToPatient", "") or ""),
                "study_date": str(ds.get("StudyDate", "") or ""), "content_time": str(ds.get("ContentTime", "") or ""),
                "error": ""}
            rows.append(row)
            thumbs.append((p, row["view"], t))
        images += rows
        nf = sum(x["view"] == "frontal" for x in rows)
        nl = sum(x["view"] == "lateral" for x in rows)
        nu = sum(x["view"] not in ("frontal", "lateral") for x in rows)
        text = " | ".join(sorted({x.get("series_desc", "") + " " + x.get("processing_desc", "") + " " + x.get("protocol", "")
                                  for x in rows})).lower()
        posture = "sitting" if "sit" in text else "stretcher" if "stretcher" in text else "supine" if "supine" in text \
            else "portable" if "port" in text else "standing" if ("stand" in text or "erect" in text or "upright" in text) \
            else "not stated"
        patients.append({"patient": p, "download": status[p], "n_images": len(rows), "n_frontal": nf, "n_lateral": nl,
                         "n_unknown": nu, "frontal_and_lateral_by_header": int(nf >= 1 and nl >= 1),
                         "posture_words": posture, "film_model": r["film_model"], "film_study_desc": r["film_study_desc"],
                         "has_sdd": int(any(x.get("sdd_mm") for x in rows)),
                         "film_series_uid": r["film_series_uid"], "ct_series_uid": r["ct_series_uid"], "ct_mb": r["ct_mb"]})

    keys = []
    for x in images:
        keys += [k for k in x if k not in keys]
    with open(out / "film_images.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(images)
    with open(out / "film_patients.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(patients[0].keys()))
        w.writeheader()
        w.writerows(patients)
    np.savez_compressed(out / "thumbs.npz", patient=[t[0] for t in thumbs], view=[t[1] for t in thumbs],
                        img=np.stack([t[2] for t in thumbs]))

    both = [q for q in patients if q["frontal_and_lateral_by_header"]]
    print("patients read:", len(patients), "with frontal and lateral by header:", len(both))
    for k in ("posture_words", "film_model", "n_images"):
        c = {}
        for q in patients:
            key = (q[k], q["frontal_and_lateral_by_header"])
            c[key] = c.get(key, 0) + 1
        print(k, sorted(c.items(), key=lambda kv: str(kv[0])))
    print("images by view:", {v: sum(x["view"] == v for x in images) for v in sorted({x["view"] for x in images})})


if __name__ == "__main__":
    main()
