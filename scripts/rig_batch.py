"""Run the rig film fit on a batch of LIDC-IDRI patients with a paired chest CT and frontal + lateral films.

Usage: python -I scripts/rig_batch.py <eligible patient list txt> <film_patients.csv> <lab install dir> <out dir>
           [--n 20] [--seed 0]
Patients are drawn at random (seed) from the list. For each: download the CT, convert, TotalSegmentator, prepare films,
rigid camera fit, build the rig (chest registration), fit the rig to the real films. A step whose output exists is
skipped. A failed patient is recorded and the batch goes on. Writes batch.csv after every patient.
"""
import argparse
import csv
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = [sys.executable, "-I"]


def run(cmd, log):
    t0 = time.time()
    with open(log, "a", encoding="utf-8", errors="replace") as f:
        f.write("\n>>> " + " ".join(str(c) for c in cmd) + "\n")
        f.flush()
        r = subprocess.run([str(c) for c in cmd], stdout=f, stderr=subprocess.STDOUT, cwd=str(ROOT))
    if r.returncode != 0:
        raise RuntimeError("step failed: " + Path(str(cmd[2])).name if len(cmd) > 2 else "step failed")
    return round(time.time() - t0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("eligible")
    ap.add_argument("patients")
    ap.add_argument("lab")
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fit-script", default="scripts/rig_film_fit.py")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    lab = Path(a.lab)
    repo, rest = lab / "3d-mesh-demo-webcam", lab / "Fast-SAM-3D-Body" / "mhr_rest_kp.npz"
    mhr = lab / "Fast-SAM-3D-Body" / "checkpoints" / "sam-3d-body-dinov3" / "assets" / "mhr_model.pt"
    ref = repo / "atlas" / "subjects" / "s1159" / "atlas"
    ids = sorted(x.strip().lstrip("ï»¿") for x in Path(a.eligible).read_text(encoding="utf-8-sig").split() if x.strip())
    random.Random(a.seed).shuffle(ids)
    ids = ids[: a.n]
    info = {r["patient"]: r for r in csv.DictReader(open(a.patients, encoding="utf-8"))}
    rows = []
    for k, pid in enumerate(ids):
        d, work = out / pid, ROOT / "data" / "work" / pid
        d.mkdir(exist_ok=True)
        work.mkdir(parents=True, exist_ok=True)
        log = d / "log.txt"
        row, t = {"patient": pid, "status": "ok"}, {}
        try:
            ct_dir = ROOT / "data" / "lidc" / (pid + "_ct")
            if not ct_dir.exists() or not any(ct_dir.iterdir()):
                t["download"] = run(PY + ["scripts/tcia_get_series.py", info[pid]["ct_series_uid"], ct_dir], log)
            if not (work / "ct.nii.gz").exists():
                t["convert"] = run(PY + ["scripts/dicom_to_nifti.py", ct_dir, work / "ct.nii.gz"], log)
            if not (work / "seg_ml.nii.gz").exists():
                exe = Path(sys.executable).parent / "TotalSegmentator.exe"
                t["segment"] = run([exe, "-i", work / "ct.nii.gz", "-o", work / "seg_ml.nii.gz", "--ml"], log)
            if not (work / "pp" / "films.npz").exists():
                t["prep"] = run(PY + ["scripts/polypose_prep.py", work / "ct.nii.gz", work / "seg_ml.nii.gz",
                                      ROOT / "data" / "lidc_films" / (pid + "_film"), work / "pp"], log)
            if not (d / "poses.pt").exists():
                t["camera"] = run(PY + ["scripts/polypose_trial.py", work / "pp", d, "rigid", "--orientation", "PA",
                                        "--source-to-centre", "-1650", "--z-starts", "-40", "0", "40", "--rigid-iters",
                                        "200"], log)
            if not (work / "rig_subject" / "ct.nii.gz").exists():
                t["subject"] = run(PY + ["scripts/rig_make_subject.py", work / "ct.nii.gz", work / "seg_ml.nii.gz",
                                         work / "rig_subject"], log)
            if not (work / "rig_chest" / "corr.npz").exists():
                t["rig_build"] = run(PY + ["scripts/rig_chest.py", repo, work / "rig_subject", rest, ref, work / "rig_chest"],
                                     log)
            if not (d / "summary.json").exists():
                t["fit"] = run(PY + [a.fit_script, repo, work / "rig_subject", work / "rig_chest", rest, mhr,
                                     work / "pp", d / "poses.pt", d, "--mode", "real"], log)
            s = json.loads((d / "summary.json").read_text())["real"]
            reg = json.loads((work / "rig_chest" / "registration.json").read_text())
            row.update(sim_rest_frontal=s["similarity_rest"][0], sim_rest_lateral=s["similarity_rest"][1],
                       sim_fit_frontal=s["similarity_fit"][0], sim_fit_lateral=s["similarity_fit"][1],
                       kyphosis_rest_deg=s["kyphosis_deg"]["rest"], kyphosis_fit_deg=s["kyphosis_deg"]["fit"],
                       t1_t12_rotation_deg=s["T1_vs_T12_rotation_deg"], pose=" ".join("%.3f" % v for v in s["pose_found"]),
                       reg_scale=reg.get("scale", ""), reg_skin_mm=reg.get("skin_after_mean_mm", ""))
        except Exception as e:  # recorded; the batch continues
            row["status"] = "failed: " + str(e)[:150]
        row["seconds"] = json.dumps(t)
        rows.append(row)
        keys = []
        for r in rows:
            keys += [x for x in r if x not in keys]
        with open(out / "batch.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)
        print("%d/%d %s %s %s" % (k + 1, len(ids), pid, row["status"], row["seconds"]), flush=True)
    print("batch finished", flush=True)


if __name__ == "__main__":
    main()
