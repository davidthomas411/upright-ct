# PolyPose trial on one patient, and the kyphosis paper

Run on 2026-12-07. One patient (n = 1): LIDC-IDRI-0166, supine chest CT and a frontal and a lateral chest film.
This is a feasibility check of a published tool, not a result for the abstract.

## Result

PolyPose runs on this PC and fits the supine CT to both films in 75 seconds using 2.8 GB of GPU memory. Image similarity
rose on both films. The bone motions it found are not anatomically believable: neighbouring vertebrae were given very
different rotations, and bones changed volume in the warped CT. So it can be used as the fitting engine, but not as it is.

## 1. Kyphosis paper (read in full from the PDF)

Kim, Namgung, Lee, Park, Lee. "The Effects of Breast Cancer Surgery on Thoracic Kyphosis and the Correlation Between Supine
CT and Standing X-Rays." J Clin Med 2026;15:5951. https://doi.org/10.3390/jcm15155951

| Item | Value |
|---|---|
| Patients | 185 women with breast cancer, one centre (Seoul) |
| Measure | Cobb angle, upper border of T4 to lower border of T12, sagittal images |
| Standing whole-spine lateral film | 32.9 +/- 7.7 degrees |
| Supine chest CT at the matching time point | 25.9 +/- 6.6 degrees |
| Difference | standing about 7.4 degrees higher (their regression figure; the two means differ by 7.0) |
| Correlation | r = 0.799 |
| Time between film and CT | 6.0 +/- 5.6 months |

What it means here: the thoracic spine is more curved standing than supine by about 7 degrees on average, so there is a
bone change in the chest for the warp to act on. Caveats: the films were taken only in patients with a posture concern,
the gap between film and CT is months, and I did not read whether arm position on CT was reported.

## 2. PolyPose trial

Tool: PolyPose (Gopalakrishnan, Dey, Golland, NeurIPS 2025), MIT licence, cloned to `ext\polypose` at commit c8c627c and
used unmodified. Two substitutions, both in `scripts/polypose_trial.py`: the weight field is computed with scipy in place
of cupy (same formula), and diffdrr is called directly in place of the `xvr` helper package, which is not on PyPI.

Data: LIDC-IDRI-0166 from TCIA. CT 512 x 512 x 133 at 0.70 x 0.70 x 2.5 mm, header position FFS. Two DX films,
2022 x 1736 pixels at 0.194 mm, source to detector 1800 mm, source to patient 1750 mm. The films have no view or posture
field; `PatientOrientation` is [L, F] for the frontal and [P, F] for the lateral.

Steps:

1. `scripts/polypose_prep.py`: CT resampled to 3 mm, outside of the body set to air, 45 rigid bodies from TotalSegmentator
   (C7 to L2, 23 ribs, sternum, clavicles, scapulae, humeri); films averaged to 1.56 mm pixels.
2. `polypose_trial.py init`: simulated films at a guessed camera position, to settle orientation (`init_check.png`).
3. `polypose_trial.py rigid`: one rigid camera pose per film, 200 iterations, three starts (`rigid_fit.png`).
4. `polypose_trial.py poly`: PolyPose, 200 iterations, learning rates from its tutorial (`polypose_fit.png`).

| Measure (n = 1 patient) | Frontal film | Lateral film |
|---|---|---|
| Similarity, guessed camera | 0.299 | 0.266 |
| Similarity, rigid camera fit | 0.427 | 0.399 |
| Similarity, after PolyPose | 0.517 | 0.472 |

Similarity is PolyPose's own loss (mean of multiscale and gradient normalised cross-correlation; 1 is identical). It is the
quantity being optimised, so its rise is expected and is not evidence that the anatomy is right.

| Run facts | Value |
|---|---|
| Time, 200 iterations | 75 s |
| Peak GPU memory | 2.8 GB (the tutorial states 24 GB or more at its full resolution) |
| Voxels with negative Jacobian | 0.28 % |

![Real films, CT after rigid camera fit, CT after PolyPose, and the difference](polypose_fit.png)

Figure: top row frontal, bottom row lateral. In the frontal view the CT spine runs obliquely and PolyPose straightens it
toward the film. The real film shows larger lungs and a lower diaphragm than either simulated film.

Plausibility of the fitted bone motion (`body_transforms.csv`, `vertebra_spacing.csv`):

- Vertebra rotations range from 1.7 to 39.8 degrees. T9, T10 and T11 got 3.5, 39.8 and 27.7 degrees. Neighbouring
  vertebrae cannot differ by that much.
- Distance between neighbouring vertebra centroids changed by a median of 1.7 mm and at most 4.3 mm (14 pairs).
- Vertebra label volume after the warp was 74 % to 173 % of the volume before. The warp blends neighbouring bones'
  transforms inside each bone, so bones are not kept exactly rigid at this resolution. Part of this is 3 mm voxels with
  nearest-neighbour sampling.

## What could be wrong

- One patient. Nothing here generalises.
- The camera poses for the two films were fitted separately and rigidly first. The patient turns and moves the arms between
  the films, so one deformed anatomy seen by two cameras is an approximation.
- The CT field of view is 360 mm and cuts off the shoulders and arms; the films include them. The film is 392 mm tall and
  the CT covers 333 mm.
- Real films have scatter and detector processing; the simulated films do not. The similarity measure is partly robust
  to this, not fully.
- The films and CT differ in breath-hold. PolyPose can only move bones, so it may have moved ribs and vertebrae to
  imitate a lung and diaphragm change. That would explain implausible bone rotations.
- Whether left and right are assigned correctly in the lateral view was judged by eye from one figure.
- 3 mm voxels, 1.56 mm film pixels, and the tutorial's learning rates with no tuning.
- No ground truth exists for this patient, so the fit cannot be scored against the true upright bone positions.

## What this means for the study

- The fitting step (CT bones to two films) does not have to be built from nothing. PolyPose's renderer and loss run here.
- Unconstrained per-bone fitting to real upright films is not enough. A kinematic chain with joint limits, which the
  lab's rig has and PolyPose's authors name as possible future work, is the missing part. That is a candidate for the
  study's own contribution: the same fit with the rig's constrained spine and ribs in place of 45 free bodies.
- A test with known truth is possible and has not been run: pose the CT with the rig, simulate two films, and check
  whether the fit recovers the pose.

## Other observations

- Of the 14 pilot patients, one film series (LIDC-IDRI-0223) is described "W Chest Pa Sitting". Posture is therefore
  written in at least some series descriptions, and not every film is standing.
- Seven of the 14 pilot patients have a series described "CHEST, PA & LATERAL" or two DX images; three have a single CR or
  DX image; two have four DX images. This is from series metadata, not from opening the images.

## Files

`init_check.png`, `rigid_fit.png`, `polypose_fit.png`, `body_transforms.csv`, `vertebra_spacing.csv`, `poly_run.json`,
`poses.pt`, `ct_warped.nii.gz`, `bodies_warped.nii.gz`. Scripts: `scripts/polypose_prep.py`, `scripts/polypose_trial.py`,
`scripts/polypose_spacing_check.py`. New packages in `.venv`: diffdrr 0.6.1, torchio 1.2.1, jaxtyping, pypdf.
