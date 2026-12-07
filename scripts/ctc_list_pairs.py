"""List CT Colonography patients that have a supine and a prone CT series in the same study.

Collection: "CT COLONOGRAPHY" on TCIA (ACRIN 6664), 825 patients, CC BY 3.0.
Usage:
    python scripts/ctc_list_pairs.py --out data/ctc_pairs.csv [--n 40] [--seed 0] [--min-images 200]

Standard library only. Needs network access to services.cancerimagingarchive.net.
Series descriptions differ between sites ("SUPINE HELICAL", "Colo_prone 1.0 B30f", "PRONE 2MM AXIAL", ...), so the
posture is taken from the words "supine"/"supi" and "pron" in the description. Scouts, topograms, series described as flipped
and series with fewer than --min-images images are skipped. When a patient has several candidate series for one posture, the one
with the most images is used. Check the result by looking at the descriptions in the CSV before downloading.
"""
import argparse
import csv
import json
import os
import random
import ssl
import sys
import urllib.parse
import urllib.request
from collections import defaultdict

BASE = "https://services.cancerimagingarchive.net/nbia-api/services/v1/"
SKIP_WORDS = ("scout", "topo", "survey", "surview", "localizer", "localiser", "flip")


def _context():
    bundle = os.path.expanduser("~/.ccr/ca-bundle.crt")  # present only in the cloud workspace
    return ssl.create_default_context(cafile=bundle) if os.path.exists(bundle) else ssl.create_default_context()


def nbia(path, **params):
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, context=_context(), timeout=300) as r:
        return json.loads(r.read().decode())


def posture(desc):
    d = (desc or "").lower()
    if any(w in d for w in SKIP_WORDS):
        return None
    if "supi" in d:
        return "supine"
    if "pron" in d:
        return "prone"
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=40, help="number of pairs to keep (random sample); 0 keeps all")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--min-images", type=int, default=200)
    ap.add_argument("--allow-different-study", action="store_true",
                    help="also pair a supine and a prone series that are in different studies")
    a = ap.parse_args()

    series = nbia("getSeries", Collection="CT COLONOGRAPHY", format="json")
    print("series listed:", len(series))
    best = defaultdict(dict)  # (patient, study) -> posture -> series
    for s in series:
        if s.get("Modality") != "CT":
            continue
        p = posture(s.get("SeriesDescription"))
        n = int(s.get("ImageCount") or 0)
        if p is None or n < a.min_images:
            continue
        key = (s["PatientID"], s["StudyInstanceUID"])
        cur = best[key].get(p)
        if cur is None or n > int(cur["ImageCount"]):
            best[key][p] = s

    pairs = []
    for (pid, study), d in best.items():
        if "supine" in d and "prone" in d:
            pairs.append((pid, study, d["supine"], d["prone"]))
    if a.allow_different_study:
        per_patient = defaultdict(dict)
        for (pid, study), d in best.items():
            for p, s in d.items():
                cur = per_patient[pid].get(p)
                if cur is None or int(s["ImageCount"]) > int(cur["ImageCount"]):
                    per_patient[pid][p] = s
        have = {p[0] for p in pairs}
        for pid, d in per_patient.items():
            if pid not in have and "supine" in d and "prone" in d:
                pairs.append((pid, d["supine"]["StudyInstanceUID"], d["supine"], d["prone"]))
    print("patients with a supine and a prone series:", len(pairs))

    random.Random(a.seed).shuffle(pairs)
    if a.n:
        pairs = pairs[: a.n]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["patient_id", "study_uid", "supine_uid", "supine_desc", "supine_images", "supine_mb",
                    "prone_uid", "prone_desc", "prone_images", "prone_mb"])
        for pid, study, su, pr in pairs:
            mb = lambda s: round(int(s.get("FileSize") or 0) / 1e6)
            w.writerow([pid, study, su["SeriesInstanceUID"], su.get("SeriesDescription", ""), su["ImageCount"], mb(su),
                        pr["SeriesInstanceUID"], pr.get("SeriesDescription", ""), pr["ImageCount"], mb(pr)])
    total = sum(int(p[2].get("FileSize") or 0) + int(p[3].get("FileSize") or 0) for p in pairs) / 1e9
    print("wrote %d pairs to %s (about %.1f GB to download)" % (len(pairs), a.out, total))


if __name__ == "__main__":
    sys.exit(main())
