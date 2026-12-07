import csv, sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
out = Path(sys.argv[1])
im = list(csv.DictReader(open(out / "film_images.csv", encoding="utf-8")))
pt = list(csv.DictReader(open(out / "film_patients.csv", encoding="utf-8")))
print("study dates:", sorted({r["study_date"] for r in im})[:5])
for k in ("patient_orientation", "view_position", "sdd_mm", "source_patient_mm", "pixel_mm", "body_part"):
    c = {}
    for r in im: c[r[k]] = c.get(r[k], 0) + 1
    print(k, sorted(c.items(), key=lambda kv: -kv[1])[:10])
c = {}
for r in im:
    t = (r["series_desc"], r["processing_desc"], r["protocol"]); c[t] = c.get(t, 0) + 1
print(sorted(c.items(), key=lambda kv: -kv[1])[:15])
print("no pair:", [(q["patient"], q["n_images"], q["n_frontal"], q["n_lateral"], q["n_unknown"], q["film_model"]) for q in pt if q["frontal_and_lateral_by_header"] == "0"])
both = [q for q in pt if q["frontal_and_lateral_by_header"] == "1"]
print("exactly 1 frontal + 1 lateral:", sum(q["n_frontal"] == "1" and q["n_lateral"] == "1" for q in both))
print("with SDD:", sum(q["has_sdd"] == "1" for q in both), "CT GB for these:", round(sum(float(q["ct_mb"]) for q in both) / 1000, 1))
z = np.load(out / "thumbs.npz")
P, V, I = z["patient"], z["view"], z["img"]
sel = [q["patient"] for q in both][::8][:24]
fig, ax = plt.subplots(4, 12, figsize=(18, 6.4))
for i, p in enumerate(sel):
    for j, v in enumerate(("frontal", "lateral")):
        a = ax[i // 6, (i % 6) * 2 + j]
        k = np.where((P == p) & (V == v))[0][0]
        a.imshow(I[k], cmap="gray"); a.set_title(p[-4:] + " " + v, fontsize=7); a.axis("off")
fig.suptitle("LIDC-IDRI films, every 8th patient with a frontal and lateral image by header (view label from header)", fontsize=10)
fig.tight_layout(); fig.savefig(out / "film_thumbs.png", dpi=110)
