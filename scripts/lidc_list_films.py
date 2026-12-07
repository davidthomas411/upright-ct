"""List LIDC-IDRI CT and radiograph series from the TCIA NBIA API and pair them by patient.

Usage: python -I scripts/lidc_list_films.py <out dir>
Writes series.csv (every CT, DX and CR series) and pairs.csv (one row per radiograph series with the nearest CT of the
same patient and the day gap). Uses series metadata only; no images are downloaded.
"""
import csv
import json
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

BASE = "https://services.cancerimagingarchive.net/nbia-api/services/v1/"


def get(endpoint, **params):
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=600) as r:
        return json.loads(r.read().decode("utf-8"))


def parse_date(s):
    if not s:
        return None
    s = str(s)[:10].replace("-", "")
    try:
        return date(int(s[:4]), int(s[4:6]), int(s[6:8]))
    except ValueError:
        return None


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    series = get("getSeries", Collection="LIDC-IDRI")
    studies = get("getPatientStudy", Collection="LIDC-IDRI")
    study_date = {s["StudyInstanceUID"]: s.get("StudyDate") for s in studies}
    study_desc = {s["StudyInstanceUID"]: s.get("StudyDescription", "") for s in studies}
    rows = []
    for s in series:
        d = s.get("SeriesDate") or study_date.get(s["StudyInstanceUID"])
        rows.append({
            "patient": s.get("PatientID", ""), "modality": s.get("Modality", ""), "date": str(parse_date(d) or ""),
            "n_images": s.get("ImageCount", ""), "mb": round(float(s.get("FileSize", 0)) / 1e6, 1),
            "series_desc": s.get("SeriesDescription", ""), "study_desc": study_desc.get(s["StudyInstanceUID"], ""),
            "body_part": s.get("BodyPartExamined", ""), "manufacturer": s.get("Manufacturer", ""),
            "model": s.get("ManufacturerModelName", ""),
            "study_uid": s["StudyInstanceUID"], "series_uid": s["SeriesInstanceUID"]})
    rows.sort(key=lambda r: (r["patient"], r["modality"], r["date"]))
    keys = list(rows[0].keys())
    with open(out / "series.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)

    by_patient = {}
    for r in rows:
        by_patient.setdefault(r["patient"], []).append(r)
    pairs = []
    for p, rs in sorted(by_patient.items()):
        cts = [r for r in rs if r["modality"] == "CT" and r["date"]]
        for film in [r for r in rs if r["modality"] in ("DX", "CR")]:
            if not film["date"] or not cts:
                gap, ct = "", None
            else:
                fd = date.fromisoformat(film["date"])
                ct = min(cts, key=lambda c: abs((date.fromisoformat(c["date"]) - fd).days))
                gap = (fd - date.fromisoformat(ct["date"])).days
            pairs.append({
                "patient": p, "film_modality": film["modality"], "film_date": film["date"],
                "film_n_images": film["n_images"], "film_mb": film["mb"], "film_series_desc": film["series_desc"],
                "film_study_desc": film["study_desc"], "film_model": film["model"],
                "film_minus_ct_days": gap, "ct_n_images": ct["n_images"] if ct else "",
                "ct_mb": ct["mb"] if ct else "", "film_series_uid": film["series_uid"],
                "ct_series_uid": ct["series_uid"] if ct else ""})
    with open(out / "pairs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0].keys()))
        w.writeheader()
        w.writerows(pairs)

    n_ct = len({r["patient"] for r in rows if r["modality"] == "CT"})
    n_film = len({r["patient"] for r in rows if r["modality"] in ("DX", "CR")})
    in7 = [q for q in pairs if q["film_minus_ct_days"] != "" and abs(q["film_minus_ct_days"]) <= 7]
    print("series:", len(rows), "patients:", len(by_patient), "with CT:", n_ct, "with DX or CR:", n_film)
    print("film series:", len(pairs), "within 7 days of a CT:", len(in7), "patients:", len({q["patient"] for q in in7}))
    for n in sorted({str(q["film_n_images"]) for q in in7}):
        sel = [q for q in in7 if str(q["film_n_images"]) == n]
        print("  images in film series =", n, ": series", len(sel), "patients", len({q["patient"] for q in sel}))
    desc = {}
    for q in in7:
        k = (q["film_series_desc"], q["film_study_desc"])
        desc[k] = desc.get(k, 0) + 1
    for k, v in sorted(desc.items(), key=lambda kv: -kv[1])[:40]:
        print("  %4d  series=%r study=%r" % (v, k[0], k[1]))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1])
