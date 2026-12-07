"""Pictures that show what the study does, from its own outputs for one patient (CPU only).

Usage: python -I scripts/overview_figures.py <lab repo> <rig subject dir> <rig dir> <mhr_rest npz> <mhr_model.pt>
           <prep dir> <real-fit summary.json> <out dir>
Writes method_steps.png, known_pose.gif, real_fit.gif, before_after.png.
Every image is the patient's CT (as scanned, or posed by the lab rig), the patient's real films, or a projection of
that CT. The poses are the known test pose (rig_film_fit.TRUTH) and the pose the fit found on the real films.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rig_film_fit as rf  # noqa: E402

repo, subject, rigdir, rest, mhr, prep, summ, out = sys.argv[1:9]
out = Path(out)
out.mkdir(parents=True, exist_ok=True)
rig = rf.Rig(SimpleNamespace(repo=repo, subject=subject, rig=rigdir, rest=rest, mhr=mhr, prep=prep))
ab, W = rig.ab, rig.W

# voxel grid -> body axes (x left, y down, z back)
M = ab.CT_TO_MHR @ rig.iso_affine[:3, :3]
b = ab.CT_TO_MHR @ rig.iso_affine[:3, 3]
perm = [int(np.argmax(np.abs(M[a]))) for a in range(3)]
sign = [np.sign(M[a, perm[a]]) for a in range(3)]
step = abs(M[0, perm[0]])


def to_body(vol):
    v = np.transpose(vol, perm)
    for a in range(3):
        if sign[a] < 0:
            v = np.flip(v, a)
    return v


origin = np.array([min(b[a], b[a] + M[a, perm[a]] * (rig.shape[perm[a]] - 1)) for a in range(3)])
pix = lambda p: (np.asarray(p) - origin) / step          # body mm -> index along (x, y, z)


def views(vol, bones):
    v = to_body(vol)
    vert = sorted((n for n in bones if n.startswith("vertebrae_")), key=lambda n: bones[n][0][1])
    cen = np.array([pix(bones[n][0]) for n in vert])
    ix = int(round(np.median(cen[:, 0])))
    sag = v[ix - 2: ix + 3].mean(0)                       # rows y (down), columns z (back): patient faces left
    bone = np.clip(v - 150, 0, None)
    lat = bone.sum(0)
    fro = np.clip(v + 1000, 0, None).sum(2).T             # frontal projection, rows y, columns x
    return {"sag": sag, "lat": lat, "fro": fro, "cen": cen, "names": vert}


def pose_vec(d, s):
    p = np.zeros((1, 204), np.float32)
    for i, v in d.items():
        p[0, i] = v * s
    return p


real_x = json.load(open(summ))["real"]["pose_found"]
real_d = {}
for k, idx in enumerate(rf.LOW + rf.HIGH):
    for i in idx:
        real_d[i] = real_x[k]
steps = [0, 0.25, 0.5, 0.75, 1.0]
seq = {"known": [views(*rig.warp(pose_vec(rf.TRUTH, s))) for s in steps],
       "real": [views(*rig.warp(pose_vec(real_d, s))) for s in steps]}
rest_v = seq["known"][0]
lab = to_body(W.sample(W.bone_id, rig.G, order=0, cval=0).reshape(rig.shape))

gray = lambda im, lo, hi: (np.clip((im - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
K = 4


def frame(vw, title, sub):
    a = Image.fromarray(gray(vw["sag"], -900, 500)).resize((vw["sag"].shape[1] * K, vw["sag"].shape[0] * K), Image.BICUBIC)
    bb = Image.fromarray(gray(vw["lat"], 0, np.percentile(rest_v["lat"], 99.7))).resize(a.size, Image.BICUBIC)
    cv = Image.new("RGB", (a.width * 2 + 12, a.height + 46), (255, 255, 255))
    cv.paste(a.convert("RGB"), (0, 46)); cv.paste(bb.convert("RGB"), (a.width + 12, 46))
    d = ImageDraw.Draw(cv)
    for off in (0, a.width + 12):
        for c, col, wd in ((rest_v["cen"], (0, 200, 255), 2), (vw["cen"], (255, 140, 0), 2)):
            pts = [(off + z * K, 46 + y * K) for _, y, z in c]
            d.line(pts, fill=col, width=wd)
            for q in pts:
                d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], outline=col)
    d.text((6, 4), title, fill=(0, 0, 0))
    d.text((6, 18), sub, fill=(60, 60, 60))
    d.text((6, 32), "blue: spine as scanned (supine)   orange: spine after the rig pose   left: CT slice   right: bones, side view",
           fill=(60, 60, 60))
    return cv


def gif(key, title, path):
    fr = [frame(v, title, "pose applied: %d%%" % (100 * s)) for v, s in zip(seq[key], steps)]
    order = fr + fr[-2:0:-1]
    order[0].save(path, save_all=True, append_images=order[1:], duration=[700] + [160] * 3 + [700] + [160] * 3, loop=0)


kt = rf.kyphosis({n: (c, None) for n, c in zip(rest_v["names"], [None] * 0)}) if False else None
gif("known", "Known test pose applied to the supine CT by the lab rig (LIDC-IDRI-0166)", out / "known_pose.gif")
gif("real", "Pose the fit found from this patient's real films (LIDC-IDRI-0166)", out / "real_fit.gif")

# ---- static: before / after
fig, ax = plt.subplots(2, 3, figsize=(12, 8.6))
for r, (key, name) in enumerate((("known", "known test pose"), ("real", "pose fitted to the real films"))):
    v0, v1 = seq[key][0], seq[key][-1]
    ax[r, 0].imshow(gray(v0["sag"], -900, 500), cmap="gray"); ax[r, 0].set_title("CT as scanned (supine)", fontsize=9)
    ax[r, 1].imshow(gray(v1["sag"], -900, 500), cmap="gray"); ax[r, 1].set_title("CT posed by the rig: " + name, fontsize=9)
    hi = np.percentile(v0["lat"], 99.7)
    rgb = np.stack([gray(v0["lat"], 0, hi), gray(v1["lat"], 0, hi), gray(v0["lat"], 0, hi)], -1)
    ax[r, 2].imshow(rgb); ax[r, 2].set_title("bones, side view: magenta = as scanned, green = posed, white = same", fontsize=9)
    for c in range(3):
        ax[r, c].plot(v0["cen"][:, 2], v0["cen"][:, 1], "-o", color="deepskyblue", ms=3, lw=1, label="spine as scanned")
        if c > 0:
            ax[r, c].plot(v1["cen"][:, 2], v1["cen"][:, 1], "-o", color="darkorange", ms=3, lw=1, label="spine posed")
        ax[r, c].axis("off")
    ax[r, 1].legend(fontsize=7, loc="lower left")
fig.suptitle("Supine CT before and after the rig pose, LIDC-IDRI-0166 (patient faces left)", fontsize=11)
fig.tight_layout()
fig.savefig(out / "before_after.png", dpi=120)

# ---- static: the steps
import polypose_trial as pt  # noqa: E402
films, _ = pt.load_films(Path(prep))
fig, ax = plt.subplots(2, 5, figsize=(17, 7.6))
v0, v1 = seq["real"][0], seq["real"][-1]
ix = int(round(np.median(v0["cen"][:, 0])))
show = lambda a_, im, t, **kw: (a_.imshow(im, **kw), a_.set_title(t, fontsize=9), a_.axis("off"))
show(ax[0, 0], gray(v0["sag"], -900, 500), "1. Supine diagnostic CT (side slice)", cmap="gray")
show(ax[1, 0], gray(to_body(seq["real"][0]["sag"][None].repeat(1, 0))[0] if False else v0["fro"], *np.percentile(v0["fro"], [1, 99.5])),
     "   same CT, projected front to back", cmap="gray")
lb = np.ma.masked_equal(lab[ix - 2: ix + 3].max(0), 0)
show(ax[0, 1], gray(v0["sag"], -900, 500), "2. Each bone found and made a rigid body (%d bones)" % len(np.unique(lab[lab > 0])), cmap="gray")
ax[0, 1].imshow(lb % 20, cmap="tab20", alpha=0.75, interpolation="nearest")
lf = np.ma.masked_equal(lab.max(2).T, 0)
show(ax[1, 1], gray(v0["fro"], *np.percentile(v0["fro"], [1, 99.5])), "   bones, front view", cmap="gray")
ax[1, 1].imshow(lf % 20, cmap="tab20", alpha=0.6, interpolation="nearest")
show(ax[0, 2], gray(v0["lat"], 0, np.percentile(v0["lat"], 99.7)), "3. Lab rig: spine chain, ribs on vertebrae", cmap="gray")
ax[0, 2].plot(v0["cen"][:, 2], v0["cen"][:, 1], "-o", color="deepskyblue", ms=3, lw=1)
show(ax[1, 2], gray(seq["known"][-1]["lat"], 0, np.percentile(v0["lat"], 99.7)), "   the rig poses the bones (known test pose)", cmap="gray")
ax[1, 2].plot(v0["cen"][:, 2], v0["cen"][:, 1], "-", color="deepskyblue", lw=1)
ax[1, 2].plot(seq["known"][-1]["cen"][:, 2], seq["known"][-1]["cen"][:, 1], "-o", color="darkorange", ms=3, lw=1)
show(ax[0, 3], films["frontal"], "4. The patient's real films (not supine)", cmap="gray")
show(ax[1, 3], films["lateral"], "   real side film", cmap="gray")
show(ax[0, 4], gray(v1["sag"], -900, 500), "5. Pose searched until simulated films match;\nCT warped to that pose", cmap="gray")
ax[0, 4].plot(v0["cen"][:, 2], v0["cen"][:, 1], "-", color="deepskyblue", lw=1)
ax[0, 4].plot(v1["cen"][:, 2], v1["cen"][:, 1], "-o", color="darkorange", ms=3, lw=1)
hi = np.percentile(v0["lat"], 99.7)
show(ax[1, 4], np.stack([gray(v0["lat"], 0, hi), gray(v1["lat"], 0, hi), gray(v0["lat"], 0, hi)], -1),
     "   bones before (magenta) and after (green)")
fig.suptitle("From a supine CT to the posture on the patient's films: the steps, on LIDC-IDRI-0166", fontsize=12)
fig.tight_layout()
fig.savefig(out / "method_steps.png", dpi=120)
kv = lambda v: rf.kyphosis({n: (np.array([0, c[1], c[2]]) * step, None) for n, c in zip(v["names"], v["cen"])})
print(json.dumps({"kyphosis_rest": kv(rest_v), "kyphosis_known": kv(seq["known"][-1]), "kyphosis_real": kv(seq["real"][-1])}))
