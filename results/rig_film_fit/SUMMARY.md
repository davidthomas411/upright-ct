# Lab rig driven from two chest films: chest registration, known-pose test, real films (2026-12-07)

All numbers are from one patient, LIDC-IDRI-0166 (one supine chest CT, one frontal and one lateral film).

## 1. Chest-only registration

The repo places a CT on the body model from five landmarks (femoral heads, humeral heads, C7). A chest CT has no femoral
heads. `scripts/rig_chest.py` replaces that step in memory, only when a hip landmark is missing: a similarity fit of
the CT's thoracic vertebra, rib and sternum centroids (37 bones here) onto the same bones of the lab's s1159 atlas,
then the repo's own skin refinement. The repo is not changed. The same change as a diff is in
`patches/chest_registration.patch` (not applied, not tested as a patch).

| | Repo registration | Chest registration | Lab subject s1159 (for reference) |
|---|---|---|---|
| Similarity scale | 1.357 | 1.029 | 1.000 |
| Median CT skin to body-model skin | 20.7 mm | 8.3 mm | 8.7 mm |
| Bone vertices outside the body-model skin after the build | 4.2% | 0.0% | not recorded |

Bone centroid residual of the similarity fit: mean 13.2 mm, max 36.4 mm (two different people's rib cages).
Build time: atlas 61 s, correspondence 23 s.

## 2. How the films drive the rig

`scripts/rig_film_fit.py`. The pose is six body-model numbers: twist, side bend and flexion for the lower two spine
joints and for the upper two. For each candidate pose the chain is the lab's own: body model (`mhr_model.pt`) -> skin
-> `atlas.pose(spine="physio")` -> `CTWarper.field` -> warped CT on a 3 mm grid. Two films are simulated from the
warped CT and compared with the target films. Powell's method searches the six numbers; the two camera poses are refined
between rounds. One rig evaluation takes 1.5 s; one fit used 300 evaluations and about 8 minutes.

In the rig, the spine has three shape numbers in `physio` mode: the rotation of the upper thorax relative to the pelvis,
shared among the vertebrae by fixed per-level fractions. The rest pose of the rig is the CT as scanned (every bone moves
0.00 mm at zero pose), so a pose expresses a change from supine.

## 3. Known-pose test (n = 1 CT, one pose)

The CT was posed by the rig with known parameters (different at each of the four spine joints, so the six-number search
cannot match them exactly). Films were simulated with a different renderer, gamma 0.7 and 2% noise. The fit started
from zero.

| | Rest pose (no fit) | Rig fit | Truth |
|---|---|---|---|
| Vertebra centroid error, median (max), 17 vertebrae | 2.8 (12.0) mm | 0.27 (0.80) mm | 0 |
| Rib centroid error, median (max), 24 ribs | 3.3 (6.0) mm | 0.31 (0.44) mm | 0 |
| Kyphosis proxy (T4-T6 against T10-T12) | 25.6 deg | 29.4 deg | 29.9 deg |
| Rotation of T1 relative to T12, change from rest | 0 | 7.7 deg | 7.7 deg |
| Image similarity, frontal / lateral | 0.594 / 0.461 | 0.743 / 0.585 | |

Errors are after one rigid alignment on the vertebra centroids. Figure: `truth_fit.png`.

This test is easy by construction: the truth was made by the same rig that is fitted, so any pose it contains is one the
rig can reproduce. It shows the search works and two films are enough to find the rig's pose. It does not show the rig
can reproduce a real supine-to-upright change.

## 4. Real films (n = 1 patient, no truth)

| | Rest pose, cameras refined | Rig fit |
|---|---|---|
| Image similarity, frontal / lateral | 0.426 / 0.380 | 0.430 / 0.388 |
| Kyphosis proxy | 25.6 deg | 24.7 deg |
| Rotation of T1 relative to T12, change from rest | 0 | 0.5 deg |
| Largest vertebra rotation from rest | 0 | 0.8 deg |
| Largest vertebra shift from rest | 0 | 1.7 mm |

The fit found almost no spine change in this patient, and similarity rose by 0.004 and 0.008. Figure: `real_fit.png`.
This agrees with the earlier per-bone fit with coupling, which also found no added curvature in this patient
(`results/truth_test/SUMMARY.md`).

In the figure, the real frontal film shows larger lungs and a lower diaphragm than the CT. The rig does not model
breathing or the diaphragm, so that difference stays.

## What could be wrong

- One patient. A null result in one patient is not a result about the method.
- The posture of the patient on these films is not recorded.
- The similarity may be dominated by lung and diaphragm differences, which the rig cannot change, so a small spine
  change may not show in it. A fit scored on bone edges only was not tried.
- Powell's search started at zero with bounds of 0.25 on each number; other starts were not tried on the real films.
- The six numbers enter the rig through the skin. Only the pelvis-to-upper-thorax rotation shapes the spine in `physio`
  mode, with per-level fractions the repo labels as assumed for flexion. A supine-to-upright change that is
  concentrated in the thoracic spine may not be reachable with those fractions.
- The kyphosis proxy here (25.6 deg at rest) uses mesh centroids in the rig frame; the earlier 23.0 deg used voxel
  centroids on the 3 mm grid. They are not the same measure.
- The rig removes the arms and couch from the CT, so its rest-pose films differ slightly from the earlier ones
  (0.426 / 0.380 against 0.427 / 0.399).
- `mhr-body.onnx` is not on this PC; the body model was run from `mhr_model.pt`.

## Files

`truth_fit.png`, `real_fit.png`, `summary.json`, `truth_log.csv`, `real_log.csv`, `real_vertebrae.csv`,
`ct_rig_posed.nii.gz` (the CT posed by the rig fit to the real films, 3 mm grid).
Rig files for the patient: `data/work/LIDC-IDRI-0166/rig_subject`, `data/work/LIDC-IDRI-0166/rig_chest`.
