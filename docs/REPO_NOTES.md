# Lab repo notes (read-only)

Repo: github.com/davidthomas411/3d-mesh-demo-webcam. Do not modify it. If something needs a change, write a patch file in
`patches/` and tell David. These notes come from reading a clone of `main` at commit 488c11d (2026-11-21) in the cloud workspace; nothing here was
run on a GPU. `INSTALL.md` names a branch `local-anatomy`, which that clone does not have. Check the branch and the code on
this PC against these notes.

## Machine and install

- `INSTALL.md` describes a working Windows 11 install with one NVIDIA GPU. `requirements-local.txt` records Python 3.11.9,
  CUDA 12.4, RTX 4060, and torch 2.5.1+cu124.
- That install keeps its environment in `Fast-SAM-3D-Body/.venv`, with `body_models/` and `ct_data/` beside the repo folder.
  Do not install into that environment. The study uses its own `.venv` in this folder.
- The body model needs the SAM 3D Body checkpoint from Hugging Face (login and terms) and `tools/make_mhr_rest.py` to make
  `mhr_rest.npz`. The SKEL files are non-commercial research licence; do not copy them into this folder.

## What the pose deformation is

`tools/ct_warp.py`, class `CTWarper(subject_dir, corr_npz, atlas_prefix, mhr_rest, margin_mm=35.0)`.

- Each TotalSegmentator bone, each vertebra included, gets its own exact rigid motion. Soft tissue is interpolated from the
  moving bones and the posed skin (inverse-distance or moving-least-squares field, applied by backward warping). The brain
  rides rigidly with the skull.
- Not modelled: gravity, sliding, breathing, gas. Arms and couch are removed. Femur and humerus are skipped as landmarks
  (`SKIP_LANDMARKS`).
- The pose enters as a body-model pose: MHR `mhr_params` (a 204-vector) and `shape_params` run through the ONNX model give a
  posed skin; `atlas.pose(skin, spine="physio")` (stage V4 in `experiments/benchmark_versions.py`) turns that into posed bones.
  Vertebrae share a trunk rotation by measured per-level data (Fujimori 2012 CT, lumbar CT and radiography).
- Per-level vertebral limits in `experiments/spine_limits_audit.py` are assumed values (White and Panjabi 1990, Pan 2018), not
  verified. `docs/KINEMATIC_TREE.md` lists fitting them from open supine-prone and 4D-Lung pairs as a next step.

Inputs per subject: `ct.nii.gz` and `segmentations/*.nii.gz` (TotalSegmentator, all structures), a correspondence file from
`PYTHONPATH=. python tools/ct_correspondence.py SUBJECT_DIR MHR_NPZ ATLAS_PREFIX OUT.npz`, the atlas, and `mhr_rest.npz`.

## What the repo already has that Tasks 1, 3 and 4 can reuse

- `experiments/motion_between_scans.py`: two real scans of one patient (4D-Lung CBCT), per-bone rigid poses by trimmed ICP on
  each TotalSegmentator bone, skin landmarks, a warp with exact rigid motion in each bone, and label Dice at the end point
  against identity, one rigid from the surface, one rigid from the bones, diffeomorphic demons and the per-bone model.
  Caveats stated in the file: 15 cm slab, automatic labels, one patient, and the bone poses are oracle (taken from the second
  image). That is a registration-given-the-target test, not a prediction. Task 3 reuses its steps; check first whether it needs the body
  model or a correspondence file, and if it does, write a stand-alone version (see `TEST_DESIGN.md`).
- `experiments/population_consensus.py`: leave-one-patient-out population mean of structure displacement in a
  vertebra-aligned frame (4D-Lung, end-inhale and end-exhale). The same pattern gives arm A4.
- `experiments/s1_surface_vs_bone.py`: `kabsch` and `icp` helpers.
- `docs/PATIENT_RIG_PLAN.md`: stages E0 to E4. E3 is CT colonography supine and prone, "do patient-specific joints beat a
  population rig". Metrics listed there: landmark error, label Dice, bone rigidity (Jacobian near 1 in bone), folding fraction,
  inverse consistency.
- README: the supine CT does not share the body model's spinal curve. For the scan used there, against SKEL fitted to the same
  body, T1 was 40 mm forward, L5 44 mm back and the pelvis 41 mm back; `--skel` moves each vertebra onto SKEL's. That is a
  placement difference to the avatar, not a measured upright change, so do not quote it as one.
- `docs/PROGRESS.md` and `README.md` list what is built and what is not; read them before assuming a feature exists.

## Feasibility check for Task 4 (do this first, report, then stop)

1. Landmark coverage. `anatomy/atlas_build.py::register_to_mhr` fits the CT to the body model from five landmarks:
   femoral head centres, humeral head centres and the C7 centroid (`ct_landmarks`). A similarity needs at least three that
   are not in a line. A colon CT is expected to cover the pelvis and lower chest, so it may have both femoral heads and lack
   the humeral heads and C7 (an expectation, not checked). Read it from `results/ctc_baselines/landmark_coverage.csv` (Task 1),
   which lists which of these structures TotalSegmentator finds in each scan. If fewer than three, the warper cannot be built from the repo code as it is. A patch would add
   landmarks that the atlas also has (sacrum, pelvis, lumbar vertebrae).
2. Rest pose. The CT (supine) is registered to the neutral standing body model by a similarity plus a skin warp, then posed
   from that rest. Work out from the code where the supine-to-neutral spine difference goes, and say whether a supine-to-prone
   or supine-to-upright change can be expressed as body-model parameters at all. State what the lumbar and pelvic angles are in
   the body model's rest pose and in the CT.
3. Pose source. The target pose for arm A5 must come from the target skin or the pose alone, never from target bones. Options:
   fit the body model to the target scan's skin surface (extracted from the CT with the couch removed), or use a camera-style
   fit. Say which one you chose and why.
4. Field of view. The warper needs ribs for the torso band and arm and couch removal. Check what it does on an abdomen and
   pelvis volume.
5. Result of the check: write `results/pose_arm_feasibility/SUMMARY.md` with a yes, no or partial for each item, the smallest
   change needed, and how many of the pairs could run as they are. Do not build anything else until David answers.

## Pitfalls

- Frames: everything in `ct_warp.py` is in the CT's frame in millimetres with body-model axes (x patient left, y down,
  z back). Check axis conversions (`CT_TO_MHR`) when comparing to TotalSegmentator output in RAS.
- The correspondence build needs the vertex order of the atlas meshes to match (`VERTEX COUNT MISMATCH` is printed if not).
- NumPy 2 removed `ndarray.ptp`; use `np.ptp(a)`.
