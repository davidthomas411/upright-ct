"""Building blocks for the registration baselines. Tested on a toy volume; check again on real data.

Bone is rigid between two scans of one person, so any non-rigid motion of a bone in a registration result is an
error that needs no extra ground truth. This module has:

  nonrigid_residual(points_xyz, displacement_xyz)  RMS and max residual (same unit as the input) after the best
                                                   rigid fit of the displacement of one bone
  jacobian_nonpositive_fraction(disp_zyx_vec, spacing, mask)  fraction of voxels where det(I + grad u) <= 0
  bspline_parameter_map(...)                       itk-elastix B-spline map, with or without the rigidity penalty

Self-test (needs itk-elastix):  python scripts/bone_metrics.py --selftest
Expected: residual about 2 voxels with weight 0, below 0.1 voxel with weight 50 and 500.
"""
import sys
import numpy as np


def nonrigid_residual(points_xyz, displacement_xyz):
    """points_xyz: (N,3) positions of one bone's voxels or surface points in the fixed image (mm).
    displacement_xyz: (N,3) displacement of those points under the registration (mm), same axis order.
    Returns (rms, max) of the distance between the displaced points and the best rigid (rotation + translation) fit."""
    P = np.asarray(points_xyz, float)
    Q = P + np.asarray(displacement_xyz, float)
    Pc = P - P.mean(0)
    Qc = Q - Q.mean(0)
    U, _, Vt = np.linalg.svd(Pc.T @ Qc)
    R = Vt.T @ U.T
    if np.linalg.det(R) < 0:
        Vt[-1] *= -1
        R = Vt.T @ U.T
    r = np.linalg.norm(Qc - Pc @ R.T, axis=1)
    return float(np.sqrt((r ** 2).mean())), float(r.max())


def jacobian_nonpositive_fraction(disp_zyx_vec, spacing_zyx, mask=None):
    """disp_zyx_vec: (Z,Y,X,3) displacement with components ordered (z, y, x), in mm. spacing_zyx in mm.
    Returns the fraction of voxels (inside mask if given) where det(I + grad u) <= 0."""
    u = np.asarray(disp_zyx_vec, float)
    grads = [np.gradient(u[..., c], *spacing_zyx) for c in range(3)]  # grads[c][axis] = d u_c / d axis
    J = np.zeros(u.shape[:3] + (3, 3))
    for c in range(3):
        for ax in range(3):
            J[..., c, ax] = grads[c][ax] + (1.0 if c == ax else 0.0)
    det = np.linalg.det(J)
    bad = det <= 0
    if mask is not None:
        return float(bad[mask].mean())
    return float(bad.mean())


def bspline_parameter_map(itk, grid_mm=20.0, iterations=300, rigidity_weight=0.0,
                          moving_rigidity_path=None, fixed_rigidity_path=None, resolutions=3):
    """itk-elastix parameter object for a B-spline registration of two CT images.
    With rigidity_weight > 0 the TransformRigidityPenalty metric is added; it needs the bone masks (1 inside bone)
    written as image files (nii or mha) for the moving image, and optionally the fixed image."""
    po = itk.ParameterObject.New()
    pm = po.GetDefaultParameterMap("bspline", resolutions)
    pm["FinalGridSpacingInPhysicalUnits"] = [str(grid_mm)]
    pm["MaximumNumberOfIterations"] = [str(iterations)]
    if rigidity_weight > 0:
        if not moving_rigidity_path:
            raise ValueError("moving_rigidity_path is required when rigidity_weight > 0")
        pm["Metric"] = ["AdvancedMattesMutualInformation", "TransformRigidityPenalty"]
        pm["Metric0Weight"] = ["1.0"]
        pm["Metric1Weight"] = [str(rigidity_weight)]
        pm["MovingRigidityImageName"] = [moving_rigidity_path]
        if fixed_rigidity_path:
            pm["FixedRigidityImageName"] = [fixed_rigidity_path]
        for k in ("UseLinearityCondition", "UseOrthonormalityCondition", "UsePropernessCondition", "DilateRigidityImages"):
            pm[k] = ["true"]
        pm["LinearityConditionWeight"] = ["100.0"]
        pm["OrthonormalityConditionWeight"] = ["1.0"]
        pm["PropernessConditionWeight"] = ["2.0"]
    po.AddParameterMap(pm)
    return po


def _selftest():
    import itk
    import os
    import tempfile
    n = 40
    z, y, x = np.mgrid[:n, :n, :n].astype(np.float32)

    def make(shift, bend):
        img = np.zeros((n, n, n), np.float32)
        for c in [(12, 14, 12), (28, 24, 26), (20, 10, 30)]:
            img += np.exp(-(((z - c[0] - shift * 0.5) ** 2 + (y - c[1]) ** 2 + (x - c[2]) ** 2) / 60.0)) * 0.6
        zz = z - 20 - shift
        yy = y - 20 - bend * np.clip(zz, 0, None) / 6.0
        bone = (abs(zz) < 8) & (abs(yy) < 4) & (abs(x - 20) < 4)
        img[bone] = 1.5
        return img, bone

    fx, fc = make(0, 0)
    mv, mc = make(3, 1.5)  # the moving bone is bent, so matching it needs a non-rigid bone
    F, M = itk.GetImageFromArray(fx), itk.GetImageFromArray(mv)
    old_cwd = os.getcwd()
    d = tempfile.mkdtemp()
    os.chdir(d)  # elastix and transformix write helper files to the working directory
    try:
        mp, fp = os.path.join(d, "mov_rig.nii"), os.path.join(d, "fix_rig.nii")
        itk.imwrite(itk.GetImageFromArray(mc.astype(np.uint8)), mp)
        itk.imwrite(itk.GetImageFromArray(fc.astype(np.uint8)), fp)
        for w in (0, 50, 500):
            po = bspline_parameter_map(itk, grid_mm=6, iterations=200, rigidity_weight=w,
                                       moving_rigidity_path=mp, fixed_rigidity_path=fp, resolutions=2)
            _, tp = itk.elastix_registration_method(F, M, parameter_object=po, log_to_console=False)
            D = np.asarray(itk.transformix_deformation_field(M, tp, log_to_console=False))[..., ::-1]  # to z,y,x
            idx = np.argwhere(fc)
            rms, mx = nonrigid_residual(idx[:, ::-1], D[fc][:, ::-1])
            print("rigidity weight %5s: non-rigid residual in bone rms %.3f max %.3f voxels" % (w, rms, mx))
    finally:
        os.chdir(old_cwd)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        print(__doc__)
