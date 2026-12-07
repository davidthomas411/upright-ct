"""Re-segment the real frontal film of each finished patient with square padding and rewrite its 'real' entries.

Usage: python3 -I pilot_resegment_real.py [patient ...]   (default: every patient folder in out_pilot)
"""
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image

import film_seg
import pilot_run

OUT = "/home/claude/out_pilot"


def main(pids):
    for pid in pids:
        mj = os.path.join(OUT, pid, "measures_%s.json" % pid)
        mz = os.path.join(OUT, pid, "masks_%s.npz" % pid)
        if not (os.path.exists(mj) and os.path.exists(mz)):
            print("skip", pid); continue
        res = json.load(open(mj))
        d = dict(np.load(mz))
        real8 = np.asarray(Image.open(pilot_run.frontal_png(pid)).convert("L"))
        p_real = film_seg.segment(real8)
        Lr, Rr, Hr = pilot_run.seg_masks(p_real)
        res["real"] = pilot_run.measures(Lr, Rr, Hr)
        res["real_png"] = os.path.basename(pilot_run.frontal_png(pid))
        res["real_film_shape"] = list(real8.shape)
        d.update(Lr=Lr, Rr=Rr, Hr=Hr, real8=np.asarray(Image.fromarray(film_seg.pad_square(real8)).resize((512, 512), Image.LANCZOS)))
        np.savez_compressed(mz, **d)
        json.dump(res, open(mj, "w"), indent=1)
        print(pid, real8.shape, "real R_dome %.3f L_dome %.3f R_h %.3f L_h %.3f heart %.3f" % (
            res["real"]["R_dome"], res["real"]["L_dome"], res["real"]["R_height"], res["real"]["L_height"], res["real"].get("heart_width", float("nan"))))


if __name__ == "__main__":
    pids = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(OUT, "*", "measures_*.json")))
    main(pids)
