# Plan to the AAPM 2027 abstract

Abstract deadline: January 26, 2027 (AAPM 2027 Annual Meeting, Columbus, July 25 to 28). Planned submission: January 22.
Work starts December 7, 2026.

## Aim

Show on real paired CT scans:

1. where standard image registration fails when posture changes a lot,
2. what a skeleton-driven soft-tissue warp does when the bone poses are known,
3. how well bone poses can be predicted without the target image.

Added by David on 2026-12-07: the study also has to answer "does this method work", where the method is the lab's rig-driven
CT warp shown at https://davidthomas411.github.io/3d-mesh-demo-webcam/ (body-model pose to posed bones by `atlas.pose`, then
`CTWarper`; bones rigid, soft tissue interpolated). That is arms A7 (soft tissue with bones given), A5 and A6 measured against
real paired scans. The repo's own scores (`docs/BENCHMARK.md` there) are on one CT with no second scan, so they are not that test.
The schedule below has not yet been changed for this.

Use case corrected by David on 2026-12-07: the upright planning CT exists. The gap is that the prior diagnostic imaging
(CT, PET, MRI) is supine and has to be warped into the planning CT's pose. Consequences, which override the text below:

- Aim 3 (predicting bone poses without the target image) is no longer the main point. The target CT gives the bone poses.
- A7 (warp with bone poses measured on the target CT) is the method as it would be used, not an oracle.
- A1 and A2 (registration to the target CT) are direct competitors, not methods that lack their input.
- A6 (warp as the starting point for registration) is a candidate for the best result.
- A4, A5 and the Utah data answer a secondary question: how large the posture change is and how far a pose-only guess gets.
- Dose and HU of the warped scan matter less; the measures that matter are where bones, targets and organs land.
- PET and MRI are part of the use case. The colonography pairs are CT to CT only.

Decided by David on 2026-12-07: the chest film and supine CT data (LIDC-IDRI) comes back in as a test of the method, not
only as background. It is the only data here where the second image is plausibly upright. Per `STUDY_DOC_EXPORT.md`, 290
patients have a film within 7 days of the CT, 148 of them labelled PA and lateral or 2 view. Proposed test, not yet agreed
or scheduled:

1. Size of the bone change. On patients with a lateral film, compare the thoracic spine curve on the real film with the
   curve on a lateral film simulated from the supine CT. No model is involved.
2. The method. Warp the supine CT so its spine matches the spine on the film, simulate PA and lateral films from the warped
   CT, and compare with the real films on structures not used in the fit (ribs, lung outline, diaphragm), against the same
   comparison for the unwarped CT.

Limits: the film is 2D, posture is inferred and not recorded, and finding vertebrae on a lateral chest film needs a detector
or manual points.

Decided by David on 2026-12-07: an abstract about upright treatment cannot rest on supine and prone images. The colonography
pairs are therefore not the main evidence. They can at most support a 3D check of the warp, stated as such, and Task 1 is on
hold until David says which data carries the abstract. Data in this plan with a real upright measurement: the LIDC-IDRI
chest films (2D, chest, posture inferred) and the Utah records (measured standing pelvis and femur poses, no image).
The schedule table and "What the abstract can report" below predate this and are not current.

Decided by David on 2026-12-07: the abstract rests on the chest data only (LIDC-IDRI supine chest CT and chest films).
Colonography and Utah are out of the abstract. The current draft is `docs/ABSTRACT_DRAFT.md`. What it needs, none of it done:
the count of patients with a PA and a lateral film and their header fields; a lateral film simulated from the CT; a way to
find the thoracic vertebrae and ribs on real and simulated films; a fit of the CT spine to the lateral film; the warp.
Known from the pilot (14 patients, PA film only): both diaphragm domes are lower on the real film, 26 mm right and 19 mm left
(medians).

The focus is spine and pelvis and the soft tissue attached to them. Organs that move under gravity are a stated scope limit.

## Where the work runs

| Where | What |
|---|---|
| Claude Code on the Windows PC (GPU, the PC's own network) | Tasks 0 to 4: downloads, segmentation, registration, warps, metrics |
| Chat with Claude (cloud workspace, reads and writes this folder) | Plan; checking `results/` after each task; figures; statistics; abstract text; the study doc |
| David | Starts Claude Code; Hugging Face login and terms if Task 4 goes ahead; browser downloads for any host the PC cannot reach |

After each task, the chat recomputes the headline numbers from `metrics.csv`, checks the case counts, and looks at the figures
and a sample of segmentations before the result is used.

## What each dataset tests

| Data | Contains | Tests | Cannot test |
|---|---|---|---|
| CT Colonography (TCIA, CC BY 3.0) | Supine and prone CT of one patient in one session; 570 patients have a candidate pair by series metadata (image checks are part of Task 1) | Registration failure modes under a large posture change; articulated warp with measured bone poses; population-mean pose prediction | Upright posture. Gas and bowel contents differ between the scans |
| Utah pelvis and femur records (hive.utah.edu, CC BY) | Supine CT of the hip and knee and measured standing bone poses of pelvis and femur | Size of the supine to standing change in pelvis and femur pose per person; error of a group-mean predictor | Spine, soft tissue, any standing image |
| LIDC-IDRI film pilot (done, 14 patients) | CT and a chest film within 7 days | Soft tissue that bones do not drive: both diaphragm domes sit lower on the real film than on a film simulated from the supine CT (medians 26 mm right, 19 mm left) | Posture is not recorded in the headers; 14 patients |

## Arms

The arms, and what each may use from the target scan, are in `TEST_DESIGN.md`. A7 uses the target bone poses, so it tests the
soft-tissue part of the model with the pose given; it is not a prediction. A4 and A5 use neither the target image nor the
target bones.

## Schedule

| Dates | Task | Output | Decision after |
|---|---|---|---|
| Dec 7 to 10 | 0 Environment and reachability; 3-pair run of the Task 1 pipeline | `results/env/SUMMARY.md`, time per pair | Whether the pipeline runs end to end |
| Dec 8 to 18 | 1 CT Colonography registration baselines on 20 pairs; landmark coverage table | `results/ctc_baselines/` | Dec 18: how many more pairs to run; whether Task 4 can run |
| Dec 10 to 23 | 2 Utah pelvis and femur: notes, proposed test, first numbers | `docs/UTAH_NOTES.md`, `results/utah/` | Dec 23: whether Utah goes into the abstract |
| Dec 18 to Jan 8 | 3 Articulated warp with measured bone poses and population-mean pose; more pairs. Task 4 feasibility check if Dec 18 allows it | `results/articulated_warp/` | Jan 8: arms and measures fixed |
| Dec 24 to Jan 1 | Unattended compute only (more pairs, Task 3 runs) | | |
| Jan 8 to 15 | Final runs, figures, numbers fixed | | Jan 15 |
| Jan 15 to 19 | Abstract draft and review | | |
| Jan 22 | Submit | | |

## Choices in this plan

- The number of CT Colonography pairs is set after the 3-pair run from the measured time per pair and the free disk space.
  Twenty pairs is the first look; patient number is the main lever for the abstract.
- Task 3 needs no body model, so a failure of the pose-model arm in Task 4 does not stop the rest.
- Utah starts with reading and a proposed test. Nothing is downloaded or run until David agrees.
- The lab repo is read-only. A change it needs is written as a patch in `patches/`.

## What the abstract can report

| If | The abstract can report |
|---|---|
| Registration distorts bones or mismatches vertebral levels in a share of pairs, and the articulated warp keeps bones rigid with soft-tissue overlap close to registration | Failure modes of registration under a large posture change, the articulated warp as a constrained alternative, and the population-mean pose error as the remaining gap |
| Registration with a rigidity penalty already keeps bones rigid and levels correct | A benchmark showing rigidity-constrained registration is adequate when the target image exists; the contribution is prediction without the image (A4, and A5 if it runs) measured against that benchmark |
| The pose-model arm cannot run on these scans | The benchmark, the articulated warp with measured poses, the population-mean prediction error, and the Utah pelvis result if available; the pose model is stated as not tested |

## Risks

- Supine against prone is not upright. The abstract says so.
- The two scans differ in more than posture: bowel gas and contents, breath-hold, table contact. These affect all arms alike,
  and soft-tissue labels near gas are noisy.
- TotalSegmentator can be wrong on prone scans and on partial fields of view. Check a sample by eye and drop pairs with fewer
  than eight shared vertebrae.
- The body-model fit needs landmarks that colon CT probably lacks (humeral heads, C7). Task 4 may need a patch to the lab repo,
  or a different dataset. The abstract does not depend on it.
- Free disk and time per pair on the PC are not known until Task 0.
- December 24 to January 1: compute runs unattended and reviews wait.
