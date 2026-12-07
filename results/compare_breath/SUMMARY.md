# Breathing term added to the deformation

Date: 2026-12-07. 20 LIDC-IDRI patients (each: 1 supine chest CT, 1 frontal and 1 side film). Scripts:
`scripts/breathing.py`, `scripts/compare_build.py`. This supersedes `results/compare` (spine only, 12 patients).

## What was added

Three numbers applied after the rig's posture change: diaphragm descent (mm; lungs stretch from apex to base, organs
below move with it), chest expansion front to back and side to side (ratios, zero at the spine). The fields are built
from each CT's own segmentation. The numbers are fitted to the FleXray outlines of lungs, heart, liver, ribs and
sternum on the real films (Powell search, about 110 tries, median 61 s for three fits per patient).

Because the fit uses the same outlines it is scored on, a held-out score is also reported: breathing fitted on the
frontal film only and scored on the side film, and the reverse.

## Numbers (20 patients; mean outline distance on the detector in mm; median over patients)

| group | before | posture only | posture + breathing | held-out view | closer than before: fitted / held-out |
|---|---|---|---|---|---|
| thoracic vertebrae | 7.8 | 7.6 | 7.7 | 8.0 | 8 / 4 of 20 |
| ribs | 6.3 | 6.4 | 6.5 | 8.1 | 11 / 4 of 20 |
| sternum | 4.3 | 4.3 | 4.1 | 5.9 | 12 / 5 of 20 |
| lungs | 6.0 | 6.2 | 5.1 | 10.0 | 12 / 4 of 20 |
| heart | 6.7 | 7.4 | 5.1 | 9.0 | 16 / 8 of 20 |
| liver | 10.5 | 9.9 | 9.7 | 12.0 | 16 / 7 of 20 |
| clavicles | 8.0 | 8.7 | 8.3 | 8.7 | 7 / 4 of 20 |
| scapulae | 10.4 | 10.4 | 10.8 | 10.2 | 6 / 6 of 20 |
| humeri | 16.3 | 15.1 | 15.7 | 16.9 | 7 / 6 of 20 |

Fitted diaphragm descent: median 4.0 mm, range -19.6 to 27.9 mm; above 5 mm in 10 patients, negative in 7.
Chest expansion: median 0.001 front to back, 0.000 side to side.

Figure: `LIDC-IDRI-0243/stage_4_generated_after.png` (descent 27.9 mm; heart 11.8 to 5.1 mm, liver 20.2 to 11.3 mm).

## Reading

- Fitted on both films, heart, lung and liver outlines are closer in most patients, by 1 to 2 mm in the median.
- In the held-out view the distances are larger than before any deformation. The breathing fit does not carry from one
  film to the other, so the fitted-column gain is not evidence that the anatomy is better placed.
- Bones do not change with either term.

## Caveats and what could be wrong

- A negative descent in 7 of 20 patients is not plausible for films taken at inspiration against a CT. It suggests the
  breathing numbers are absorbing something else, most likely error in the fitted camera position (the camera is fitted
  first, by image similarity, and held fixed during the breathing fit).
- The held-out test is harsh in one respect: side-to-side expansion cannot be seen on a side film, nor front-to-back
  expansion on a frontal film, so a one-film fit leaves one number free. A fairer test fits descent alone on one film.
  Not run.
- The cost is not smooth (outlines come from thresholded masks at 256 x 256), so the search can stop early.
- The breathing field scales ribs by a few percent instead of rotating them, and moves both lung bases together.
- Earlier caveats still hold: FleXray outlines are model outputs; generated films are blurrier than real ones; vertebra
  distances show two clusters that may be a one-level numbering difference; LIDC-IDRI-0170 is an outlier; generated
  films have no arms; film posture is not recorded.
