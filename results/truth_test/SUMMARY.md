# Known-truth test of fitting a CT to two films

Run on 2026-12-07 with `scripts/polypose_truth_test.py`. One patient's CT (n = 1, LIDC-IDRI-0166), one synthetic pose,
one random seed. This checks whether the fitting step can recover a known bone pose from two films. It is not a result on
real upright anatomy.

## Result

When the true pose is known, fitting the CT to two simulated films cut the median vertebra position error from 5.4 mm to
about 3 mm and recovered the change in spine curvature (23.0 degrees before, 29.6 true, 28.2 to 29.6 recovered). Coupling
neighbouring bones improved the worst-case error on the synthetic test and removed the implausible bone rotations on the
real films, at a small cost in image similarity.

## Method

1. Truth pose. The CT was posed with a kinematic chain: 7 degrees of extra flexion and 3 degrees of side bending spread
   equally over the eight joints from T12/T11 to T5/T4; vertebrae above follow; each rib follows its vertebra and rotates
   a further 4 degrees; the sternum follows T5 and the shoulder girdle follows T2. The 7 degrees is the mean
   supine-to-standing kyphosis difference in Kim 2026. The warp that makes the truth image was written for this test
   (exact rigid motion in each bone, inverse cubed distance blend between bones). It is not PolyPose's warp and it is not
   the lab's `CTWarper`, which cannot run here without the body-model files.
2. Films. Frontal and lateral films were simulated from the posed CT with the Siddon renderer at the two camera poses
   fitted to this patient's real films, then given a gamma of 0.7 and 2 % noise.
3. Fit. PolyPose (unmodified, from `ext\polypose`) started from the unposed CT with 45 free bone bodies, trilinear
   renderer, 200 iterations. The camera poses were given to the fit.
4. Coupling. The same fit with an added penalty on the difference in rigid motion between 44 pairs: neighbouring
   vertebrae, each rib and its vertebra, sternum and T5, shoulder girdle and T2. Weights 0.0001 and 0.001. The penalty is
   in `polypose_truth_test.py`; PolyPose's code is unchanged.
5. Score. Distance between each bone's centroid after the fit and in the truth, and Dice, at 3 mm voxels.

## Synthetic test (truth known; n = 1 CT, 15 vertebrae, 23 ribs)

| | Vertebra centroid error, median (max) mm | Vertebra Dice, median | Rib centroid error, median (max) mm | Kyphosis proxy, degrees |
|---|---|---|---|---|
| Unposed CT (no fit) | 5.4 (22.5) | 0.57 | 7.1 (20.6) | 23.0 |
| Fit, free bodies | 3.3 (5.8) | 0.73 | 4.5 (8.2) | 28.2 |
| Fit, coupling 0.0001 | 3.3 (4.3) | 0.74 | 3.9 (13.0) | 29.1 |
| Fit, coupling 0.001 | 2.9 (3.8) | 0.74 | 3.4 (10.0) | 29.6 |
| Truth | 0 | 1 | 0 | 29.6 |

The kyphosis proxy is the angle in the sagittal plane between the line of centroids T4 to T6 and the line T10 to T12. It is
not a Cobb angle. Each fit took 76 seconds. Voxels with negative Jacobian: 0.04 %, 0.05 % and 0.00 %.

![Simulated films from the posed CT, the unposed CT, and the three fits](truth_test.png)

## Real films (no truth; n = 1 patient)

| | Similarity, frontal | Similarity, lateral | Rotation difference between neighbouring vertebrae, median (max) degrees | Vertebra volume after / before | Negative Jacobian |
|---|---|---|---|---|---|
| Rigid camera fit only | 0.427 | 0.399 | 0 | 100 % | 0 |
| Free bodies | 0.518 | 0.472 | 6.8 (39.4) | 74 % to 161 % | 0.25 % |
| Coupling 0.0001 | 0.501 | 0.460 | 1.8 (3.4) | 62 % to 149 % | 0.13 % |
| Coupling 0.001 | 0.482 | 0.446 | 0.8 (1.7) | 95 % to 102 % | 0.02 % |

The kyphosis proxy on the real-film fits was 21.4, 22.4 and 21.5 degrees against 23.0 in the supine CT. So in this one
patient the fit did not find the spine more curved on the film. Figure: `real_films_coupling.png`.

## What could be wrong

- One CT, one synthetic pose, one seed. No spread is known.
- The residual of about 3 mm equals the voxel size. The error floor of the scoring itself (label resampling at 3 mm) was
  not measured, so the true residual may be smaller.
- The synthetic test is easier than the real problem in four ways: the camera poses were given; the simulated films have
  the same field of view and breath-hold as the CT; soft tissue moved only with the bones; and the film noise is simple.
- The truth pose ties each rib to its vertebra, and so does the coupling. The coupling result on ribs is therefore
  favoured by how the truth was built. The 4 degree rib rotation only partly offsets this.
- The coupling penalty is a simple stand-in for a kinematic chain. It pulls neighbours toward the same motion, which is
  not how joints work. Its weight was not tuned; two values were tried.
- On the real films, stronger coupling gives lower similarity and a fit that stays close to the unposed CT. Whether that
  is under-fitting or correctly refusing to imitate a breathing change with bone motion cannot be told without truth.
- The real-film kyphosis result is one patient with a proxy angle; the lateral film has the arms raised and the CT cuts
  off the shoulders.

## What this means for the study

- Two films carry enough information to recover a 7 degree spine change to about one voxel in this idealised setting.
- A constraint between neighbouring bones is needed on real films. The lab's rig is the principled form of it.
- The next question is no longer whether the fit can work but how it behaves on many real patients, starting with how
  many have a usable frontal and lateral pair.

## Files

`truth_test.png`, `real_films_coupling.png`, `truth_scores.csv` (per bone), `summary.json`, `ct_truth.nii.gz`,
`bodies_truth.nii.gz`. Script: `scripts/polypose_truth_test.py`.
