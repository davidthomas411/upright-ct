"""Chest-radiograph anatomy segmentation with the open ChestX-Det PSPNet from torchxrayvision.

Input: 8-bit frontal image, bone bright (standard display), any size. Output: 14 x 512 x 512 probabilities.
Weights are fetched by torchxrayvision from its GitHub release on first use.
"""
import numpy as np
import torch
import torchxrayvision as xrv
from PIL import Image

TARGETS = ['Left Clavicle', 'Right Clavicle', 'Left Scapula', 'Right Scapula', 'Left Lung', 'Right Lung',
           'Left Hilus Pulmonis', 'Right Hilus Pulmonis', 'Heart', 'Aorta', 'Facies Diaphragmatica',
           'Mediastinum', 'Weasand', 'Spine']
_MODEL = None


def model():
    global _MODEL
    if _MODEL is None:
        torch.set_num_threads(2)
        _MODEL = xrv.baseline_models.chestx_det.PSPNet()
        _MODEL.eval()
    return _MODEL


def pad_square(img8):
    """Pad the shorter side with black so the image is square (no stretching); content stays centred."""
    h, w = img8.shape
    if h == w:
        return img8
    n = max(h, w)
    out = np.zeros((n, n), img8.dtype)
    y0, x0 = (n - h) // 2, (n - w) // 2
    out[y0:y0 + h, x0:x0 + w] = img8
    return out


def segment(img8, size=512):
    """img8: 2D uint8 array. Returns probabilities [14, size, size] (float32) in the padded-square, resized frame."""
    im = Image.fromarray(pad_square(img8)).resize((size, size), Image.LANCZOS)
    a = np.asarray(im, dtype=np.float32)
    a = xrv.datasets.normalize(a, 255)  # -> [-1024, 1024]
    x = torch.from_numpy(a)[None, None]
    with torch.no_grad():
        y = model()(x)
    return torch.sigmoid(y)[0].numpy().astype(np.float32)
