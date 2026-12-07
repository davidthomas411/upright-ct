"""QA figure for one pilot patient: real film, simulated film from the supine CT, and the outlines overlaid.

Usage: python3 -I pilot_qa.py <patient number> [<out png>]
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from skimage import measure

OUT = "/home/claude/out_pilot"


def contours(m):
    return measure.find_contours(m.astype(float), 0.5)


def draw(ax, m, color, ls="-", lw=1.6, tf=None):
    for c in contours(m):
        r, x = c[:, 0], c[:, 1]
        if tf:
            r, x = tf(r, x)
        ax.plot(x, r, color=color, ls=ls, lw=lw)


def main(pid, out_png=None):
    d = np.load(os.path.join(OUT, pid, "masks_%s.npz" % pid))
    res = json.load(open(os.path.join(OUT, pid, "measures_%s.json" % pid)))
    real8, drr8 = d["real8"], d["drr8"]
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.4), dpi=100)
    for a in axs:
        a.axis("off")
    # 1 real film with segmenter outlines
    axs[0].imshow(real8, cmap="gray", vmin=0, vmax=255)
    draw(axs[0], d["Rr"], "#00b4ff"); draw(axs[0], d["Lr"], "#ff9a00"); draw(axs[0], d["Hr"], "#ff2d95")
    axs[0].set_title("PA film (assumed standing), segmenter outlines", fontsize=13, loc="left")
    # 2 simulated film with segmenter outlines
    axs[1].imshow(drr8, cmap="gray", vmin=0, vmax=255)
    draw(axs[1], d["Rd"], "#00b4ff"); draw(axs[1], d["Ld"], "#ff9a00"); draw(axs[1], d["Hd"], "#ff2d95")
    axs[1].set_title("Film simulated from supine CT, segmenter outlines", fontsize=13, loc="left")
    # 3 overlay: lung outlines of the simulated film scaled to the real lung-field width, aligned on the apex and the lung-field centre
    rm, sm = res["real"], res["drr_seg"]
    sc = rm["width_px"] / sm["width_px"]
    real_cx = 0.5 * (rm["R"]["x0"] + rm["L"]["x1"])
    sim_cx = 0.5 * (sm["R"]["x0"] + sm["L"]["x1"])
    sim_apex, real_apex = sm["apex_row"], rm["apex_row"]
    tf = lambda r, x: (real_apex + sc * (r - sim_apex), real_cx + sc * (x - sim_cx))
    axs[2].imshow(real8, cmap="gray", vmin=0, vmax=255)
    draw(axs[2], d["Rr"], "#00b4ff", lw=1.4); draw(axs[2], d["Lr"], "#00b4ff", lw=1.4)
    draw(axs[2], d["Rd"], "#ffee00", ls="--", lw=1.6, tf=tf); draw(axs[2], d["Ld"], "#ffee00", ls="--", lw=1.6, tf=tf)
    axs[2].set_title("PA film (blue) and simulated film (dashed)", fontsize=13, loc="left")
    fig.tight_layout()
    out_png = out_png or os.path.join(OUT, pid, "qa_%s.png" % pid)
    fig.savefig(out_png, facecolor="white")
    print("saved", out_png)


if __name__ == "__main__":
    main(*sys.argv[1:])
