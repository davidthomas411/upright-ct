"""CT loading, lung segmentation and perspective DRR helpers (numpy/scipy/skimage only).

Volume layout: vol[z, y, x] in HU, z increases toward the head, y toward the back
(patient posterior), x toward the patient's left (DICOM LPS, HFS/FFS supine axial data).
"""
import glob
import os

import numpy as np
import pydicom
from scipy import ndimage as ndi
from skimage import measure, morphology


def load_ct(folder):
    """Return (hu float32 [z,y,x], spacing (dz, dy, dx) mm, z positions mm)."""
    files = sorted(glob.glob(os.path.join(folder, "*.dcm")))
    slices = [pydicom.dcmread(f) for f in files]
    slices.sort(key=lambda s: float(s.ImagePositionPatient[2]))
    zs = np.array([float(s.ImagePositionPatient[2]) for s in slices])
    ps = [float(v) for v in slices[0].PixelSpacing]  # row (y), column (x)
    arr = np.stack([s.pixel_array.astype(np.float32) * float(s.get("RescaleSlope", 1)) + float(s.get("RescaleIntercept", 0)) for s in slices])
    dz = np.diff(zs)
    if np.ptp(dz) > 0.05:  # resample to uniform z
        zu = np.arange(zs[0], zs[-1] + 1e-3, np.median(dz))
        idx = np.interp(zu, zs, np.arange(len(zs)))
        lo = np.floor(idx).astype(int)
        hi = np.minimum(lo + 1, len(zs) - 1)
        w = (idx - lo)[:, None, None]
        arr = arr[lo] * (1 - w) + arr[hi] * w
        zs = zu
    return arr.astype(np.float32), (float(np.median(np.diff(zs))), ps[0], ps[1]), zs


def body_mask(hu):
    """Per-slice largest connected soft-tissue/bone object, holes filled (includes the table if attached)."""
    out = np.zeros(hu.shape, bool)
    for k in range(hu.shape[0]):
        m = hu[k] > -300
        lab, n = ndi.label(m)
        if n == 0:
            continue
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = lab == (1 + int(np.argmax(sizes)))
        out[k] = ndi.binary_fill_holes(m)
    return out


def lung_masks(hu, spacing, thr=-320):
    """Return (right_lung, left_lung) boolean volumes; trachea removed by a midline rule per slice."""
    dz, dy, dx = spacing
    body = body_mask(hu)
    air = (hu < thr) & body
    cols = np.where(body.any(axis=(0, 1)))[0]
    xmid = 0.5 * (cols.min() + cols.max())
    keep = np.zeros_like(air)
    area_px = dy * dx
    for k in range(hu.shape[0]):
        lab, n = ndi.label(air[k])
        for i in range(1, n + 1):
            comp = lab == i
            a = comp.sum() * area_px / 100.0  # cm^2
            if a < 0.5:
                continue
            yy, xx = np.nonzero(comp)
            cx = xx.mean()
            near_mid = abs(cx - xmid) * dx < 25.0
            if near_mid and a < 8.0:
                continue  # trachea / main bronchus region
            keep[k] |= comp
    lab, n = ndi.label(keep)
    if n == 0:
        raise RuntimeError("no lung components")
    sizes = ndi.sum(keep, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1]
    comps = [lab == (1 + int(i)) for i in order[:2]]
    if len(comps) == 1 or sizes[order[1]] < 0.15 * sizes[order[0]]:
        c = comps[0]
        xs = np.nonzero(c.any(axis=(0, 1)))[0]
        # lungs joined: split at the column with the smallest projected area near the middle
        proj = c.sum(axis=(0, 1))
        lo, hi = int(xmid - 40 / dx), int(xmid + 40 / dx)
        cut = lo + int(np.argmin(proj[lo:hi]))
        r = c.copy(); r[:, :, cut:] = False
        l = c.copy(); l[:, :, :cut] = False
        comps = [r, l]
    cxs = [np.nonzero(c)[2].mean() for c in comps]
    right, left = (comps[0], comps[1]) if cxs[0] < cxs[1] else (comps[1], comps[0])
    # smooth and close small vessel holes in the projected silhouette sense: closing in 3D
    st = morphology.ball(2)
    right = ndi.binary_closing(right, structure=st)
    left = ndi.binary_closing(left, structure=st)
    return right, left, body, xmid


def perspective_drr(mu, spacing, zs, body, sid=1800.0, ds=1.0, x_range=None, z_range=None, y_det=None):
    """Perspective line-integral projection along y (source posterior, detector at the anterior surface).

    mu: attenuation per mm [z,y,x]. Returns (image [Z,X], x_mm grid, z_mm grid) at the detector plane.
    Detector coordinates are mm in patient x (toward left) and z (toward head), at the detector plane.
    """
    dz, dy, dx = spacing
    nz, ny, nx = mu.shape
    ys = np.arange(ny) * dy
    xs_mm = np.arange(nx) * dx
    rows = np.where(body.any(axis=(0, 2)))[0]
    if y_det is None:
        y_det = ys[rows.min()]
    y_src = y_det + sid
    xc = xs_mm[np.where(body.any(axis=(0, 1)))[0]].mean()
    zc = 0.5 * (zs[0] + zs[-1])
    if x_range is None:
        x_range = (xc - 220.0, xc + 220.0)
    if z_range is None:
        z_range = (zs[0] - 20.0, zs[-1] + 20.0)
    xg = np.arange(x_range[0], x_range[1], ds)
    zg = np.arange(z_range[0], z_range[1], ds)
    XD, ZD = np.meshgrid(xg, zg)  # detector points
    img = np.zeros(XD.shape, np.float32)
    for j in range(rows.min(), rows.max() + 1):
        s = (y_src - ys[j]) / sid  # fraction of the way from source to detector
        xj = xc + (XD - xc) * s
        zj = zc + (ZD - zc) * s
        xi = xj / dx
        zi = (zj - zs[0]) / dz
        sl = mu[:, j, :]
        samp = ndi.map_coordinates(sl, [zi, xi], order=1, mode="constant", cval=0.0)
        img += samp
    # path element per row step along the ray (obliquity), approximated at the detector point
    r = np.sqrt(1.0 + ((XD - xc) / sid) ** 2 + ((ZD - zc) / sid) ** 2)
    img *= (dy * r)
    return img, xg, zg


def project_mask(mask, spacing, zs, body, sid=1800.0, ds=1.0, x_range=None, z_range=None, y_det=None):
    """Perspective projection of a boolean volume: fraction of rays that hit the mask (silhouette)."""
    img, xg, zg = perspective_drr(mask.astype(np.float32), spacing, zs, body, sid, ds, x_range, z_range, y_det)
    return img, xg, zg
