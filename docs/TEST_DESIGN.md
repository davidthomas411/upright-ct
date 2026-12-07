# Test design

Use case corrected by David on 2026-12-07: the upright planning CT exists, and the job is to warp the patient's supine
diagnostic imaging (CT, PET, MRI) into its pose. Read the sections below with these changes: the target image and target
bone poses are available in clinical use, so A7 is the method as used and A1, A2 are direct competitors; "registration needs
an image that does not exist" no longer applies; A4 and A5 are secondary. The arms, measures and written predictions are
otherwise unchanged. See `PLAN.md`, section "Aim".

## Question

Given a supine CT and the target pose, how well can a model predict the anatomy in the target posture without an image
of that posture, and where does standard image registration fail at the same job?

## Why registration is the comparison

- Registration needs the target image. At upright planning that image does not exist (Hegarty 2022: few solutions exist for
  acquiring CT of upright patients).
- Given the image, in the neck (Kim 2013; five patients, 25 planning CT and CBCT pairs) registration without a rigidity
  penalty showed considerable local deformation in the vertebral bodies, with maximum bone error of 2.1 to 2.5 mm. An
  orthonormality-based penalty lowered that to 1.5 to 1.6 mm, their distance-preserving penalty to 0.9 to 1.3 mm, and a
  6.6 degree rotation of C1 still showed in the displacement field with the existing penalty. Those are small setup changes.
  For a large posture change the errors may be larger, which is what Task 1 measures.
- The one upright-versus-supine registration study found (Martire 2024, six pairs) limited the region to the ribcage to reduce
  artefacts and reported no landmark error.
- For large soft-tissue deformation (breast, prone to supine), Han 2014 state that intensity-based registration or a
  biomechanical model alone is limited; their combination gave 8.44 +/- 5.5 mm over 45 skin fiducials in five breasts.
  Eiben 2016 report mean target registration error falling from 69.7 to 5.6 mm over 14 clinical datasets with biomechanically
  guided registration. So the pose model should also be tested as the starting point for registration (arm A6).
- Sources and details are in `EVIDENCE.md`.

## Arms

What each arm may use from the target scan. An arm that uses target bone poses tests the soft-tissue part of the model with
the pose given; it is not a prediction. Every result states which inputs its arm used.

| Arm | Target image | Target bone poses | Target skin | Body model | What it is |
|---|---|---|---|---|---|
| A0 rigid, spine | no | spine only | no | no | one rigid transform from the spine, what a couch shift does |
| A0s rigid, skin | no | no | yes | no | one rigid transform from the body surface, what surface guidance does |
| A1 B-spline | yes | no | no | no | itk-elastix B-spline, mutual information |
| A2 B-spline with rigidity penalty | yes | no | no | no | A1 plus `TransformRigidityPenalty` on all bones |
| A3 learned registration | yes | no | no | no | optional, uniGradICON on GPU |
| A4 population mean pose | no | no | no | no | leave-one-patient-out mean change in each bone's pose, applied to the patient's own supine bones (Task 3) |
| A7 articulated warp, measured bone poses | no | yes | no | no | each bone moved by its own rigid motion fitted to the target bone labels, soft tissue blended from the nearby bone motions (Task 3) |
| A5 pose model | no | no | yes (fitted) | yes | the lab's CTWarper driven by the pose fitted to the target skin (Task 4) |
| A6 pose model then B-spline | yes | no | yes (fitted) | yes | A5 as the starting point for A1 or A2 (Task 4) |

## Measures

Truth: TotalSegmentator labels on both scans (check by eye), plus bones being rigid. A0 and A7 fit rigid motions to the bone
labels, so for them M1 is zero or near zero by construction and M2 is not independent; report them apart from the registration
arms for those two measures. No arm fits to the soft-tissue labels used in M7.

- M1 bone non-rigidity: for each vertebra in the fixed image, the RMS and maximum residual of the registration displacement
  after the best rigid fit (`scripts/bone_metrics.py`). Bone is rigid, so this needs no landmarks.
- M2 vertebral level agreement: Dice and centroid distance between the warped moving vertebra k and the fixed vertebra k;
  flag off-by-one, where a neighbouring level overlaps more than the right one.
- M3 folding: fraction of voxels with Jacobian determinant <= 0, in the body and inside bone.
- M4 image match: normalised cross-correlation and mutual information inside the body, warped versus fixed. Plot M4 against
  M1 and M2 to show whether matched images imply correct anatomy.
- M5 posture change per pair: sagittal angle between L1 and the sacrum, pelvis rotation relative to L5, from rigid fits of the
  bone labels. Plot M1 and M2 against M5.
- M6 (later) water-equivalent path length along AP, PA and lateral rays, warped versus fixed, using a standard HU to relative
  stopping power curve.
- M7 soft-tissue label overlap: Dice and centroid distance between the warped moving label and the fixed label, for muscles
  attached to the spine and pelvis (iliopsoas, autochthon, gluteus maximus, medius and minimus, left and right) and, as a
  separate group, for organs (liver, spleen, kidneys, urinary bladder). Report the two groups separately.
- For the pose arms, also report landmark error by distance from the nearest bone (0 to 20, 20 to 50, over 50 mm) and
  every number after the best local rigid shift of the target region, as a couch shift would apply it.

## Predictions written before any run

Report each as held or not held. Do not adjust them after seeing results.

1. Rigid arms (A0, A0s) leave vertebral position errors that grow with M5.
2. A1 reaches a high M4 and still has larger M1 than A2; M1 grows with M5.
3. A2 brings M1 near zero. For large M5, its M2 gets worse than A1's because the penalty stops it matching.
4. Off-by-one level errors occur in some pairs with A1 and not with A2.
5. (Task 4) A5 has smaller bone position error than A0, and smaller than A4 only if the pose carries information beyond the mean.
6. (Task 4) A5 gives no gain for organs that move under gravity.
7. (Task 4) A6 beats A1 started from the rigid alignment, more so as M5 grows.
8. A1 with the target image is expected to win on soft tissue far from bone, because it sees the image.
9. (Task 3) A7 has zero bone non-rigidity (M1) by construction, and its M7 for muscles attached to the spine and pelvis is
   higher than A0's.
10. (Task 3) A4's bone position error is smaller than A0's and grows with M5.

## Task 1: CT Colonography registration baselines

Supine versus prone is a large posture change with reversed gravity. It tests registration failure modes on bone and does
not test upright anatomy or skeleton articulation. State that in the summary.

1. Pairs: `python scripts/ctc_list_pairs.py --out data/ctc_pairs.csv --n 20 --seed 0`. Download each series with
   `scripts/tcia_get_series.py` into its own new folder. About 11 GB for 20 pairs. Check DICOM `PatientPosition` and
   `ImageOrientationPatient` for each series and keep the pair only if the supine is HFS and the prone is HFP (or the
   orientation is otherwise consistent). Write the final list to `results/ctc_baselines/pairs_used.csv`.
2. Preprocess: DICOM to NIfTI, resample to 2 mm isotropic, body mask (HU above -300, largest component, holes filled),
   remove the couch, crop to the body, clip HU to -1000 to 1500.
3. Segment both scans with TotalSegmentator, all structures of the default `total` task. Keep pairs where both scans have at
   least eight labelled vertebrae in common. Write `results/ctc_baselines/landmark_coverage.csv`: for each scan, whether each
   of femur_left, femur_right, humerus_left, humerus_right, vertebrae_C7, sacrum, hip_left, hip_right and vertebrae T12 to L5
   has a label, with its volume in mL.
4. Run arms A0, A0s, A1, A2 (rigidity weight about 50 as a start; also try 10 and 500), and A3 if time allows. Save the
   transform and the displacement field for each.
5. Compute M1 to M5 per pair and per vertebra. Save `metrics.csv` (pair, arm, bone, measure, value).
6. Figures: M1 per arm; M4 against M1; M2 against M5; one example pair with the vertebrae before and after.
7. `SUMMARY.md`: n, a table of medians with ranges per arm, each prediction as held or not held, and what could be wrong
   (segmentation errors, gas in the colon, arms, breathing, couch, registration settings).
8. Record the time each step takes per pair and the free disk space, and propose how many further pairs fit.

## Task 2: Utah pelvis and femur

First step: read the records and READMEs listed in `DATA.md`, write `docs/UTAH_NOTES.md`, and propose the test. Two candidates:

1. Size of the change. For each participant, the pelvis rotation and the femur-to-pelvis angles between the supine CT and the
   measured standing trial, reported as n, median and range, and the leave-one-out error of the group-mean change.
2. Body model check. The standing pelvis orientation relative to the femurs in the lab's body model against the measured values.

Pelvic tilt relative to vertical needs the lab frame's axes, which the READMEs do not give. Take them from the papers, or say
that the test is limited to femur-to-pelvis angles. Do not download or run anything beyond the notes until David agrees.

## Task 3: articulated warp with measured bone poses (A7) and population-mean pose (A4)

Uses the Task 1 pairs and segmentations. No body model is needed.

1. A7: fit one rigid motion to each bone from the moving and fixed bone labels (Kabsch, then trimmed ICP if needed). Move soft
   tissue by blending the nearby bone motions with inverse-distance weights, applied by backward warping. The lab repo's
   `experiments/motion_between_scans.py` does these steps on 4D-Lung pairs; use it if it runs without the body model,
   otherwise write a stand-alone version in `scripts/` and say that it stands in for the lab's warp. The bone poses come from
   the target scan, so A7 tests the soft-tissue part of the model with the pose given. It is not a prediction.
2. A4: leave-one-patient-out mean of each bone's pose change in a pelvis-aligned frame, applied to the patient's own bones.
   Compare its bone position error with A0's, and turn the predicted bone poses into an image with the same warp as A7.
3. Measures M1, M2, M3, M4 and M7 for A0, A0s, A1, A2, A4 and A7 on the same pairs, in the same `metrics.csv`.
4. `results/articulated_warp/SUMMARY.md`: n, medians with ranges per arm, predictions 8, 9 and 10 as held or not held, and what
   could be wrong.

## Task 4: pose-model arm (A5, A6)

Feasibility is in `docs/REPO_NOTES.md`; use `landmark_coverage.csv` from Task 1. In the lab repo's
`experiments/motion_between_scans.py` the bone poses come from the second scan (oracle), so that script is not a prediction
without the target image. For A5, the pose has to come from the target skin surface only (a body-model fit standing in for the
camera). Say which pose source each result uses.
