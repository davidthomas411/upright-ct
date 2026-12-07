# Lab rig running on this PC (2026-12-07)

## Result

The lab's rig-driven CT warp (`tools/ct_warp.py`, `CTWarper`, spine mode `physio`) runs here from this study's `.venv`.
It ran on the lab's own subject s1159 and on one chest patient (LIDC-IDRI-0166). On the chest patient it runs end to end,
but the fit of the CT to the body model is poor, so the result is not usable yet.

## Where the files are

The working install is at `C:\Users\DT\Documents\Thomas-lab\web-demo-skel` (Windows profile `DT`; the earlier search
covered only `C:\Users\david`). Used read-only; nothing was written into it (no bytecode either).

| Needed | Found |
|---|---|
| Repo | `3d-mesh-demo-webcam`, branch `gantry-recording`, commit a1c6f1c (2026-11-21), no uncommitted files |
| Body model | `Fast-SAM-3D-Body\checkpoints\sam-3d-body-dinov3\assets\mhr_model.pt` (664 MB) and `model.ckpt` (2.0 GB) |
| Neutral body | `Fast-SAM-3D-Body\mhr_rest_kp.npz` (verts, joints, faces). `mhr_rest.npz` beside it has no joints |
| Lab CT subjects | `ct_data\s1159`, `ct_data\e0279` with per-structure segmentations; atlases in the repo's `atlas\subjects` |
| `mhr-body.onnx` | Not on this PC (whole drive searched). Not needed: see below |

The repo's scripts get the posed skin from `mhr-body.onnx`. In its place `scripts/rig_smoke.py` uses the repo's own
`tools/bind_mhr_joints.py` class `MHR`, which loads `mhr_model.pt`. With zero parameters it reproduces the neutral body in
`mhr_rest_kp.npz` to 0.000 mm (18,439 vertices). Whether a posed skin from this route equals the ONNX output was not
checked, because the ONNX file is not here.

Added to the study `.venv`: trimesh, fast-simplification, rtree.

## Run 1: lab subject s1159 (n = 1)

Pose: the repo's demo "Forward bend" at its peak (`tools/render_radiology.py` PHASES[4], u = 0.5). Output grid 3 mm.

- CT-to-body-model similarity scale 1.0001. Median CT skin to body-model skin distance 8.7 mm.
- 60 bones moved rigidly, 25 vertebrae. Vertebra rotation rises from 1.5 degrees at S1 to 27.5 degrees at C1.
- At the rest pose every bone moves 0.00 mm.
- Time: correspondence 101 s, warper build 60 s, warp 7 to 21 s.
- Figure: `s1159/rig_smoke.png`. The spine bends, the vertebrae keep their shape.

## Run 2: chest patient LIDC-IDRI-0166 (n = 1)

The CT and its TotalSegmentator labels were resampled to 1.5 mm and written in the repo's subject layout
(`scripts/rig_make_subject.py`, 88 structures). The atlas was built with the repo's `anatomy/atlas_build.py`
(`scripts/rig_build_atlas.py`, 119 s), then the same forward-bend pose was applied.

- It runs: 48 bones moved rigidly, 17 vertebrae (C6 to L3), 0.00 mm at rest. Warp 2 to 4 s. Figure:
  `LIDC-IDRI-0166/rig_smoke.png`.
- The fit to the body model is poor. Only 3 of the 5 landmarks exist (both humeral heads and C7; no femoral heads). The
  similarity scale came out 1.357, with landmark residuals 17, 18 and 34 mm, and median skin distance 20.7 mm (8.7 mm
  for s1159). A scale of 1.36 places the patient on a body 36% larger than theirs.
- Consequences seen: the torso band the builder uses has zero height (it runs from shoulders to hips, and there are no
  hips); the rig's lumbar and lower-thorax levels sit 18 mm apart; L3 moved 34 mm while L1 moved 5 mm; the figure has
  holes near the lower edge.
- Likely cause of the scale: the arms are raised in a chest CT, so the humeral heads are high and close together, and
  with no hips nothing fixes the body's length. This is a reading of the numbers, not a tested explanation.

## What is still needed for the film test

1. A registration for chest-only CTs. Smallest change I can see: when hip landmarks are absent, fit without scale
   (scale 1) and use trunk landmarks the scan does have. This would go in `patches/` as a patch file for you to apply,
   or as a stand-alone script here that calls the repo's functions. Not written yet.
2. A pose source from films. The rig takes a body-model pose (204 numbers). The fit must search the few that move the
   thoracic spine and rib cage until simulated films match the real frontal and lateral films. Not written yet.
3. A check of how the rig expresses supine against seated. The rig poses from a neutral standing body; whether the
   supine-to-seated thoracic change is reachable through body-model parameters has not been examined.

## Caveats

- Two subjects, one pose. Nothing here measures accuracy; it shows the code runs on this PC.
- The forward bend is a demo motion of about 27 degrees, far larger than the supine-to-upright thoracic change of
  about 7 degrees reported in the literature.
- The working install is on branch `gantry-recording` (a1c6f1c). The clone in `ext\` is `main` at 488c11d. They may
  differ in the rig code; all runs here used the working install.
