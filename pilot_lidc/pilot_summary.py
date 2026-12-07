"""Summarise the pilot over all patients: table, paired differences, strip plot and a QC overlay sheet.

Usage: python3 -I pilot_summary.py
Reads /home/claude/out_pilot/<pid>/measures_<pid>.json and masks_<pid>.npz.
"""
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from skimage import measure

OUT = "/home/claude/out_pilot"
METRICS = [("R_dome", "Right dome, below apex"), ("L_dome", "Left dome, below apex"),
           ("R_height", "Right lung height"), ("L_height", "Left lung height"),
           ("R_width", "Right lung width (control)"), ("L_width", "Left lung width (control)")]


def load():
    rows = []
    for f in sorted(glob.glob(os.path.join(OUT, "*", "measures_*.json"))):
        rows.append(json.load(open(f)))
    return rows


def main():
    rows = load()
    print("patients:", len(rows))
    diffs = {k: [] for k, _ in METRICS}
    diffs_mm = {k: [] for k, _ in METRICS}
    print("%-5s %7s %7s | %6s %6s | %6s %6s | %6s %6s | %6s %6s | %6s %6s | width_mm  CT_vol_L" % (
        "pid", "Rdome_f", "Rdome_d", "Ldome_f", "Ldome_d", "Rh_f", "Rh_d", "Lh_f", "Lh_d", "Rw_f", "Rw_d", "", ""))
    for r in rows:
        a, b = r["real"], r["drr_seg"]
        line = [r["patient"]]
        for k, _ in METRICS:
            va, vb = a.get(k), b.get(k)
            if va is None or vb is None:
                diffs[k].append(np.nan); diffs_mm[k].append(np.nan)
                continue
            diffs[k].append(va - vb)
            diffs_mm[k].append((va - vb) * r["lung_width_mm"])
        print("%-5s %7.3f %7.3f | %6.3f %6.3f | %6.3f %6.3f | %6.3f %6.3f | %6.3f %6.3f | width %.0f mm  vol %.2f L  swapped real/drr: %s/%s" % (
            r["patient"], a["R_dome"], b["R_dome"], a["L_dome"], b["L_dome"], a["R_height"], b["R_height"],
            a["L_height"], b["L_height"], a.get("R_width", np.nan), b.get("R_width", np.nan),
            r["lung_width_mm"], r["ct_lung_volume_L"], a["swapped"], b["swapped"]))
    print()
    summ = {}
    for k, label in METRICS:
        d = np.array(diffs[k], float)
        dm = np.array(diffs_mm[k], float)
        ok = ~np.isnan(d)
        d, dm = d[ok], dm[ok]
        try:
            p = stats.wilcoxon(d).pvalue
        except Exception:
            p = float("nan")
        summ[k] = dict(n=int(len(d)), median_ratio=float(np.median(d)), median_mm=float(np.median(dm)),
                       q1_mm=float(np.percentile(dm, 25)), q3_mm=float(np.percentile(dm, 75)),
                       n_positive=int((d > 0).sum()), wilcoxon_p=float(p))
        print("%-14s n=%d median %+.3f of lung width (%+.1f mm; IQR %+.1f to %+.1f); positive in %d of %d; Wilcoxon p=%.3f" % (
            label, len(d), np.median(d), np.median(dm), np.percentile(dm, 25), np.percentile(dm, 75), (d > 0).sum(), len(d), p))
    json.dump(summ, open(os.path.join(OUT, "summary.json"), "w"), indent=1)

    # strip plot of paired differences in mm
    fig, ax = plt.subplots(figsize=(9.2, 4.6), dpi=110)
    for i, (k, label) in enumerate(METRICS):
        dm = np.array(diffs_mm[k], float)
        dm = dm[~np.isnan(dm)]
        rng = np.random.default_rng(3 + i)
        y = i + rng.uniform(-0.15, 0.15, len(dm))
        ax.scatter(dm, y, s=26, color=("#8A8A8A" if "control" in label else "#1F4E79"), alpha=0.85, zorder=3)
        ax.plot([np.median(dm)] * 2, [i - 0.3, i + 0.3], color="#111111", lw=2.2, zorder=4)
    ax.axvline(0, color="#5C5C5C", lw=1)
    ax.set_yticks(range(len(METRICS)))
    ax.set_yticklabels([m[1] for m in METRICS], fontsize=11)
    ax.invert_yaxis()
    ax.set_xlabel("PA film (assumed standing) minus film simulated from the supine CT (mm at detector)", fontsize=11)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x", color="#E3E3E3", lw=0.8, zorder=0)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "summary_paired_differences.png"), facecolor="white")

    # QC sheet: standing-film outlines (blue) and projected CT lungs (dashed) scaled/aligned as in the QA figure
    n = len(rows)
    cols = 5
    nr = int(np.ceil(n / cols))
    fig, axs = plt.subplots(nr, cols, figsize=(cols * 3.2, nr * 3.3), dpi=100)
    axs = np.atleast_2d(axs)
    for a in axs.ravel():
        a.axis("off")
    for ax, r in zip(axs.ravel(), rows):
        pid = r["patient"]
        d = np.load(os.path.join(OUT, pid, "masks_%s.npz" % pid))
        ax.imshow(d["real8"], cmap="gray", vmin=0, vmax=255)
        for m, c, ls in ((d["Rr"], "#00b4ff", "-"), (d["Lr"], "#00b4ff", "-"), (d["Hr"], "#ff2d95", "-")):
            for cc in measure.find_contours(m.astype(float), 0.5):
                ax.plot(cc[:, 1], cc[:, 0], color=c, lw=1.0, ls=ls)
        for m, c, ls in ((d["Rd"], "#ffee00", "--"), (d["Ld"], "#ffee00", "--")):
            rm, sm = r["real"], r["drr_seg"]
            sc = rm["width_px"] / sm["width_px"]
            rcx = 0.5 * (rm["R"]["x0"] + rm["L"]["x1"])
            scx = 0.5 * (sm["R"]["x0"] + sm["L"]["x1"])
            for cc in measure.find_contours(m.astype(float), 0.5):
                ax.plot(rcx + sc * (cc[:, 1] - scx), rm["apex_row"] + sc * (cc[:, 0] - sm["apex_row"]), color=c, lw=1.0, ls=ls)
        ax.set_title("LIDC-IDRI-" + pid, fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "qc_overlay_sheet.png"), facecolor="white")
    print("saved figures")


if __name__ == "__main__":
    main()
