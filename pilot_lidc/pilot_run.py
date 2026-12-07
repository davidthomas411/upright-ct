"""Pilot for one patient: simulated frontal film from the supine CT versus the real frontal film.

Usage: python3 -I pilot_run.py <patient number, e.g. 0261> [--ct-dir DIR] [--out DIR]

Steps: lung masks from the CT, perspective DRR (source behind the patient, SID 1800 mm, detector at the
anterior surface), lung outlines on the real film and on the DRR with the same segmenter, measures as
ratios, QA figure. No pixel size is needed because every measure is a ratio inside one image.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure

import ctlib
import film_seg

MU_W = 0.019  # 1/mm, water at roughly 70 keV; only the contrast between tissues matters here
META = "/home/claude/out_radiographs/meta.json"
PNG_DIR = "/home/claude/out_radiographs"
EYE_CHECKED_FRONTAL = {"0110", "0078"}


def frontal_png(pid):
    m = json.load(open(META))
    rows = m if isinstance(m, list) else list(m.values())
    cand = [r for r in rows if r["patient"] == "LIDC-IDRI-" + pid and r["orient"] and r["orient"][0] in ("L", "R")
            and r["png"].split("__")[-1].split(".")[0] in ("00000001", "00000002")]
    if not cand and pid in EYE_CHECKED_FRONTAL:  # no orientation tag; frontal confirmed by eye earlier
        cand = [r for r in rows if r["patient"] == "LIDC-IDRI-" + pid]
    cand.sort(key=lambda r: r["png"])
    return os.path.join(PNG_DIR, cand[0]["png"])


def to8(img, lo_p=1.0, hi_p=99.7, gamma=0.9):
    h, w = img.shape
    c = img[h // 10: 9 * h // 10, w // 10: 9 * w // 10]
    lo, hi = np.percentile(c, [lo_p, hi_p])
    a = np.clip((img - lo) / max(hi - lo, 1e-6), 0, 1) ** gamma
    return (a * 255).astype(np.uint8)


def largest_cc(m):
    lab, n = ndi.label(m)
    if n == 0:
        return m
    sizes = ndi.sum(m, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(sizes)))


def side_measures(m, side):
    """m: boolean lung mask in image coordinates (rows down). side 'R' = patient's right (image left)."""
    ys, xs = np.nonzero(m)
    x0, x1 = xs.min(), xs.max()
    top, bot = ys.min(), ys.max()
    # lower boundary per column; dome = highest point of the lower boundary away from the lateral and medial ends
    cols = np.arange(x0, x1 + 1)
    low = np.array([np.nonzero(m[:, c])[0].max() if m[:, c].any() else -1 for c in cols])
    w = x1 - x0 + 1
    if side == "R":
        sel = (cols >= x0 + 0.10 * w) & (cols <= x0 + 0.75 * w)
    else:
        sel = (cols >= x0 + 0.25 * w) & (cols <= x0 + 0.90 * w)
    dome = int(low[sel & (low >= 0)].min())
    return dict(x0=int(x0), x1=int(x1), top=int(top), bottom=int(bot), dome=dome)


def measures(L, R, H=None):
    """L, R: masks of the patient's left and right lung. Returns ratios relative to the lung-field width."""
    cxL = np.nonzero(L)[1].mean()
    cxR = np.nonzero(R)[1].mean()
    swapped = bool(cxL < cxR)
    if swapped:
        L, R = R, L
    r = side_measures(R, "R")
    l = side_measures(L, "L")
    wt = float(l["x1"] - r["x0"] + 1)
    out = dict(swapped=swapped, width_px=wt,
               R_height=(r["bottom"] - r["top"]) / wt, L_height=(l["bottom"] - l["top"]) / wt,
               R_dome=(r["dome"] - r["top"]) / wt, L_dome=(l["dome"] - l["top"]) / wt,
               R_width=(r["x1"] - r["x0"] + 1) / wt, L_width=(l["x1"] - l["x0"] + 1) / wt,
               apex_row=int(min(r["top"], l["top"])), R=r, L=l)
    # widest gap between the two lung fields over the middle-to-lower rows, where both lungs are present
    top = min(r["top"], l["top"])
    bot = max(r["bottom"], l["bottom"])
    best = 0
    for row in range(int(top + 0.40 * (bot - top)), int(top + 0.80 * (bot - top))):
        rx = np.nonzero(R[row])[0]
        lx = np.nonzero(L[row])[0]
        if len(rx) > 0.05 * wt and len(lx) > 0.05 * wt:
            best = max(best, int(lx.min() - rx.max() - 1))
    out["med_gap"] = best / wt
    if H is not None and H.any():
        hy, hx = np.nonzero(H)
        out["heart_width"] = float(hx.max() - hx.min() + 1) / wt
        out["heart_x0"], out["heart_x1"] = int(hx.min()), int(hx.max())
    return out


def seg_masks(probs):
    T = film_seg.TARGETS
    L = ndi.binary_fill_holes(largest_cc(probs[T.index("Left Lung")] > 0.5))
    R = ndi.binary_fill_holes(largest_cc(probs[T.index("Right Lung")] > 0.5))
    H = largest_cc(probs[T.index("Heart")] > 0.5)
    return L, R, H


def frame_from_detector(arr, xg, zg, x_c, z_top, side, n, order=1):
    """Resample a detector-plane array (rows = z increasing, cols = x increasing) onto a square frame of n x n px.

    The frame is `side` mm wide, centred on x_c, its top edge at z_top (mm); rows go downward (decreasing z);
    columns run so that the patient's right is on the left of the image (x decreases toward the left)."""
    px = side / n
    cols = x_c + (np.arange(n) - n / 2 + 0.5) * px
    rows = z_top - (np.arange(n) + 0.5) * px
    XI = (cols - xg[0]) / (xg[1] - xg[0])
    ZI = (rows - zg[0]) / (zg[1] - zg[0])
    ZZ, XX = np.meshgrid(ZI, XI, indexing="ij")
    return ndi.map_coordinates(arr, [ZZ, XX], order=order, mode="constant", cval=0.0), px


def run(pid, ct_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    hu, sp, zs = ctlib.load_ct(ct_dir)
    right, left, body, xmid = ctlib.lung_masks(hu, sp)
    body_d = ndi.binary_dilation(body, iterations=2)
    mu = (MU_W * np.clip(1.0 + hu / 1000.0, 0.0, None)).astype(np.float32)
    mu[~body_d] = 0.0
    drr, xg, zg = ctlib.perspective_drr(mu, sp, zs, body, sid=1800.0, ds=1.0)
    silR, _, _ = ctlib.project_mask(right, sp, zs, body, sid=1800.0, ds=1.0)
    silL, _, _ = ctlib.project_mask(left, sp, zs, body, sid=1800.0, ds=1.0)
    # detector columns increase toward the patient's left; the film shows the patient's right on the image left
    # so image column order equals increasing x. Rows: top of the image = largest z.
    sil_both = (silR > 15.0) | (silL > 15.0)
    zi, xi = np.nonzero(sil_both)
    lung_x0, lung_x1 = xg[xi.min()], xg[xi.max()]
    lung_ztop = zg[zi.max()]
    lung_zbot = zg[zi.min()]
    # square frame: lung field no wider than 0.75 and no taller than 0.72 of the frame, 14% margin above the apex
    side = max((lung_x1 - lung_x0) / 0.75, (lung_ztop - lung_zbot) / 0.72)
    x_c = 0.5 * (lung_x0 + lung_x1)
    z_top = lung_ztop + 0.14 * side
    n = 1024
    img_f, px = frame_from_detector(drr, xg, zg, x_c, z_top, side, n)
    # the first array axis of `drr` is z increasing; frame_from_detector already flips to rows downward
    silR_f, _ = frame_from_detector(silR, xg, zg, x_c, z_top, side, n)
    silL_f, _ = frame_from_detector(silL, xg, zg, x_c, z_top, side, n)
    drr8 = to8(img_f)
    Image.fromarray(drr8).save(os.path.join(out_dir, "drr_%s.png" % pid))
    # silhouettes (CT lungs projected)
    sR = ndi.binary_fill_holes(largest_cc(silR_f > 15.0))
    sL = ndi.binary_fill_holes(largest_cc(silL_f > 15.0))
    sz = 512
    def down(m):
        return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((sz, sz), Image.NEAREST)) > 127
    sR5, sL5 = down(sR), down(sL)
    # segmenter on DRR and on the real film
    p_drr = film_seg.segment(drr8)
    real_png = frontal_png(pid)
    real8 = np.asarray(Image.open(real_png).convert("L"))
    p_real = film_seg.segment(real8)
    Ld, Rd, Hd = seg_masks(p_drr)
    Lr, Rr, Hr = seg_masks(p_real)
    dz, dy, dx = sp
    res = dict(patient=pid, real_png=os.path.basename(real_png), sid_mm=1800, px_mm_drr_frame=px, frame_mm=side,
               lung_width_mm=float(lung_x1 - lung_x0),
               ct_lung_volume_L=float((right.sum() + left.sum()) * dz * dy * dx / 1e6),
               ct_R_height_mm=float((np.ptp(np.nonzero(right.any(axis=(1, 2)))[0]) + 1) * dz),
               ct_L_height_mm=float((np.ptp(np.nonzero(left.any(axis=(1, 2)))[0]) + 1) * dz),
               real=measures(Lr, Rr, Hr), drr_seg=measures(Ld, Rd, Hd), drr_sil=measures(sL5, sR5, None))
    json.dump(res, open(os.path.join(out_dir, "measures_%s.json" % pid), "w"), indent=1)
    np.savez_compressed(os.path.join(out_dir, "masks_%s.npz" % pid), Lr=Lr, Rr=Rr, Hr=Hr, Ld=Ld, Rd=Rd, Hd=Hd, sL=sL5, sR=sR5,
                        real8=np.asarray(Image.fromarray(film_seg.pad_square(real8)).resize((sz, sz), Image.LANCZOS)),
                        drr8=np.asarray(Image.fromarray(drr8).resize((sz, sz), Image.LANCZOS)))
    return res


if __name__ == "__main__":
    pid = sys.argv[1]
    ct_dir = "/tmp/lidc_pilot/ct_" + pid
    out = "/home/claude/out_pilot/" + pid
    args = sys.argv[2:]
    if "--ct-dir" in args:
        ct_dir = args[args.index("--ct-dir") + 1]
    if "--out" in args:
        out = args[args.index("--out") + 1]
    r = run(pid, ct_dir, out)
    for k in ("real", "drr_seg", "drr_sil"):
        d = r[k]
        print(k, {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in d.items() if kk not in ("R", "L")})
