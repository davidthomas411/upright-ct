"""Segment the real films of one patient with FleXray (MIT CSAIL, weights CC-BY-NC-4.0).

Reads the films as prepared for the fit (films.npz from polypose_prep.py), so the masks are on the
same pixel grid as the simulated films. FleXray works at 256 x 256; each film is padded to a square
here, sent through the model, and the probabilities are resized back and cropped to the film grid.

  python -I scripts/film_segment.py <prep dir> <out dir> [--model VictorButoi/flexray]

Writes <out dir>/film_seg.npz (per film: probabilities as uint8 0..255, C x H x W), labels.json and
film_seg.png (overlay figure).
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import numpy as np
import torch
import torch.nn.functional as F
from PIL import Image

GROUPS = {  # for the overlay figure: name -> (colour, label test)
    "lungs": ((0.25, 0.6, 1.0), lambda n: n == "lungs"),
    "heart": ((1.0, 0.3, 0.3), lambda n: n == "heart"),
    "liver": ((0.75, 0.5, 0.2), lambda n: n == "liver"),
    "thoracic vertebrae": ((1.0, 0.85, 0.2), lambda n: n.startswith("vertebra_t")),
    "ribs": ((0.4, 1.0, 0.5), lambda n: n.startswith("rib_")),
    "sternum": ((1.0, 0.4, 1.0), lambda n: n == "sternum"),
}


def square(img):
    h, w = img.shape
    s = max(h, w)
    top, left = (s - h) // 2, (s - w) // 2
    out = np.full((s, s), float(img.min()), np.float32)
    out[top:top + h, left:left + w] = img
    return out, top, left


def segment_array(seg, img, png):
    """One film (2D array, bone bright) -> FleXray probabilities on the film's own grid, uint8 0..255, C x H x W."""
    img = np.asarray(img, np.float32)
    sq, top, left = square(img)
    lo, hi = np.percentile(sq, [0.5, 99.5])
    Image.fromarray((np.clip((sq - lo) / max(hi - lo, 1e-6), 0, 1) * 65535).astype(np.uint16)).save(png)
    p = torch.as_tensor(seg.predict(str(png), threshold=0.5).probabilities).detach().float().cpu()
    p = p.reshape(-1, p.shape[-2], p.shape[-1])
    s = sq.shape[0]
    p = F.interpolate(p[None], size=(s, s), mode="bilinear", align_corners=False)[0]
    return (p[:, top:top + img.shape[0], left:left + img.shape[1]].numpy() * 255).round().astype(np.uint8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prep")
    ap.add_argument("out")
    ap.add_argument("--model", default="VictorButoi/flexray")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    from fxr.inference import FleXraySegmenter
    seg = FleXraySegmenter.from_pretrained(a.model)
    films = np.load(Path(a.prep) / "films.npz")
    res, names = {}, None
    for key in films.files:
        img = films[key].astype(np.float32)
        sq, top, left = square(img)
        lo, hi = np.percentile(sq, [0.5, 99.5])
        u16 = (np.clip((sq - lo) / max(hi - lo, 1e-6), 0, 1) * 65535).astype(np.uint16)
        png = out / (key + ".png")
        Image.fromarray(u16).save(png)
        pred = seg.predict(str(png), threshold=0.5)
        p = torch.as_tensor(pred.probabilities).detach().float().cpu()
        p = p.reshape(-1, p.shape[-2], p.shape[-1])
        if names is None:
            names = list(seg.label_names)
        s = sq.shape[0]
        p = F.interpolate(p[None], size=(s, s), mode="bilinear", align_corners=False)[0]
        p = p[:, top:top + img.shape[0], left:left + img.shape[1]].numpy()
        res[key] = (p * 255).round().astype(np.uint8)
        print(key, img.shape, "channels", p.shape[0])
    np.savez_compressed(out / "film_seg.npz", **res)
    (out / "labels.json").write_text(json.dumps(names, indent=1))
    print("labels:", len(names))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    keys = list(res)
    fig, ax = plt.subplots(2, len(keys), figsize=(5 * len(keys), 11), squeeze=False)
    for j, key in enumerate(keys):
        img = films[key]
        lo, hi = np.percentile(img, [0.5, 99.5])
        g = np.clip((img - lo) / (hi - lo), 0, 1)
        ax[0, j].imshow(g, cmap="gray")
        ax[0, j].set_title("real %s film" % key)
        rgb = np.dstack([g, g, g])
        for gname, (col, test) in GROUPS.items():
            idx = [i for i, n in enumerate(names) if test(n)]
            if not idx:
                continue
            m = (res[key][idx].max(0) > 127)
            rgb[m] = 0.55 * rgb[m] + 0.45 * np.array(col)
        ax[1, j].imshow(rgb)
        ax[1, j].set_title("FleXray: " + ", ".join(GROUPS))
        ax[1, j].title.set_fontsize(7)
    for x in ax.ravel():
        x.axis("off")
    fig.tight_layout()
    fig.savefig(out / "film_seg.png", dpi=130)


if __name__ == "__main__":
    main()


