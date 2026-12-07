"""A three-number breathing deformation added after the rig's posture change.

  descent   mm     the lung bases and the organs under them move toward the feet; the lungs stretch from apex to base
  ap        ratio  the chest in front of the spine moves forward in proportion to its distance from the spine
  lateral   ratio  the chest moves outward in proportion to its distance from the spine's midline

The displacement is a sum of three fixed fields times the three numbers. The fields are built from the CT's own
segmentation (lungs, soft organs, vertebrae). Vertebrae do not move. Ribs are not kept rigid by this term: a rib is
scaled by the same few percent as the chest (an approximation of rib rotation; stated as a limit).
Frame: the rig's (x patient left, y toward the feet, z toward the back), mm.
"""
import re

import nibabel as nib
import numpy as np
import torch
import torch.nn.functional as F
from scipy import ndimage as ndi

DEV = "cuda"
NAMES = ("descent_mm", "ap_ratio", "lateral_ratio")
BOUNDS = ((-20.0, 80.0), (-0.10, 0.25), (-0.10, 0.20))
TAIL_MM = 150.0      # below the lung bases the descent fades over this length
SOFT_SKIP = ("autochthon", "iliopsoas", "spinal_cord", "costal_cartilages")


def category(name):
    """1 lungs, 2 other soft organs, 3 vertebrae, 4 other bone."""
    if name.startswith("lung_"):
        return 1
    if name.startswith("vertebrae_"):
        return 3
    if re.match(r"(rib_|sternum|scapula|clavicula|humerus|skull|sacrum|hip|femur)", name):
        return 4
    return 0 if name.startswith(SOFT_SKIP) else 2


class Breath:
    def __init__(self, rig, subject_dir):
        W = rig.W
        cat = np.zeros(W.hu.shape, np.uint8)
        for f in sorted((subject_dir / "segmentations").glob("*.nii.gz")):
            c = category(f.name[:-7])
            if c:
                cat[np.asarray(nib.load(str(f)).dataobj) > 0] = c
        self.shape = tuple(rig.shape)
        G = rig.G.reshape(self.shape + (3,))
        cat = W.sample(cat, rig.G, order=0, cval=0).reshape(self.shape)       # the rig is the identity at zero pose
        vox = float(np.linalg.norm(G[1, 0, 0] - G[0, 0, 0]))
        lung, vert = cat == 1, cat == 3
        if lung.sum() < 100 or vert.sum() < 100:
            raise RuntimeError("no lungs or no vertebrae in the segmentation")
        y = G[..., 1]
        ya, yb = np.percentile(y[lung], [2, 95])
        xs, zs = float(np.median(G[..., 0][vert])), float(np.median(G[..., 2][vert]))
        w = np.where(y < ya, 0.0, np.where(y <= yb, (y - ya) / (yb - ya), np.exp(-(y - yb) / TAIL_MM)))
        inner = np.clip(1.5 * ndi.gaussian_filter(((cat == 1) | (cat == 2)).astype(np.float32), 6.0 / vox), 0, 1)
        spine = np.clip(1.5 * ndi.gaussian_filter(vert.astype(np.float32), 6.0 / vox), 0, 1)
        env = np.clip(np.minimum((y - (ya - 40)) / 40.0, ((yb + 80) - y) / 40.0), 0, 1) * (1 - spine)
        B = np.zeros((3,) + self.shape + (3,), np.float32)
        B[0, ..., 1] = w * inner
        B[1, ..., 2] = -np.clip(zs - G[..., 2], 0, None) * env
        B[2, ..., 0] = (G[..., 0] - xs) * env
        self.B = B
        self.landmarks = {"lung_apex_y": float(ya), "lung_base_y": float(yb), "spine_x": xs, "spine_z": zs}
        # mm <-> voxel index of the 3 mm grid
        self.b = G[0, 0, 0].copy()
        M = np.stack([G[1, 0, 0] - self.b, G[0, 1, 0] - self.b, G[0, 0, 1] - self.b], 1)
        self.Minv = np.linalg.inv(M)
        self.Bt = torch.from_numpy(B).to(DEV)
        self.Gt = torch.from_numpy(G.astype(np.float32)).to(DEV)
        self.bt = torch.from_numpy(self.b.astype(np.float32)).to(DEV)
        self.Mit = torch.from_numpy(self.Minv.astype(np.float32)).to(DEV)
        self.size = torch.tensor(self.shape, dtype=torch.float32, device=DEV)

    def apply(self, vol, theta):
        """HU volume on the 3 mm grid (numpy) -> the same volume after breathing (numpy)."""
        if not np.any(theta):
            return vol
        th = torch.tensor(theta, dtype=torch.float32, device=DEV)
        src = self.Gt - torch.einsum("k,kxyzi->xyzi", th, self.Bt)
        g = 2 * ((src - self.bt) @ self.Mit.T) / (self.size - 1) - 1
        v = torch.from_numpy(vol.astype(np.float32)).to(DEV)[None, None] + 1000.0
        out = F.grid_sample(v, g[None][..., [2, 1, 0]], mode="bilinear", padding_mode="zeros", align_corners=True)[0, 0] - 1000.0
        return out.cpu().numpy()

    def displacement(self, pts, theta):
        """Displacement (mm) at points n x 3 (mm)."""
        if not np.any(theta):
            return np.zeros_like(pts)
        ijk = ((pts - self.b) @ self.Minv.T).T
        u = np.zeros_like(pts)
        for k, t in enumerate(theta):
            if t:
                for a in range(3):
                    if self.B[k, ..., a].any():
                        u[:, a] += t * ndi.map_coordinates(self.B[k, ..., a], ijk, order=1, mode="nearest")
        return u
