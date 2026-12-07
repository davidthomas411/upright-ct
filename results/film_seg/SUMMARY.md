# Film segmentation as the reference (first patient)

Date: 2026-12-07. One patient: LIDC-IDRI-0166 (1 supine chest CT, 1 frontal and 1 side film).

## What was done

1. The real frontal and side films were segmented with FleXray 1.0.3 (MIT CSAIL; weights `VictorButoi/flexray`,
   CC-BY-NC-4.0, non-commercial). It labels 60 structures, including each rib, each thoracic vertebra, sternum,
   scapulae, clavicles, humeri, lungs, heart, liver, spleen and kidneys. `scripts/film_segment.py`.
2. The CT's own structures (TotalSegmentator) were moved by the rig with the fitted pose and projected through the
   fitted cameras. `scripts/film_seg_score.py`.
3. Each projected structure was compared with the same structure on the film: Dice of the outlines and distance
   between outline centres on the detector (mm). "Before" is the CT as scanned, "after" is the CT posed by the rig
   (six spine numbers only).

Figure: `LIDC-IDRI-0166/overlay.png`. Film masks: `LIDC-IDRI-0166/film_seg.png`. Per structure: `LIDC-IDRI-0166/structures.csv`.

## Numbers (1 patient; median over the structures in each group)

| group | view | structures | Dice before -> after | centre distance before -> after (mm) |
|---|---|---|---|---|
| thoracic vertebrae | frontal | 12 | 0.82 -> 0.83 | 2.7 -> 3.5 |
| thoracic vertebrae | side | 12 | 0.74 -> 0.74 | 8.4 -> 8.7 |
| ribs | frontal | 12 | 0.69 -> 0.69 | 10.1 -> 9.1 |
| ribs | side | 12 | 0.61 -> 0.64 | 13.0 -> 9.8 |
| sternum | frontal / side | 1 | 0.84 -> 0.84 / 0.70 -> 0.72 | 1.7 -> 1.9 / 9.6 -> 8.1 |
| lungs | frontal / side | 1 | 0.92 -> 0.92 / 0.93 -> 0.93 | 2.6 -> 3.2 / 8.0 -> 6.9 |
| heart | frontal / side | 1 | 0.79 -> 0.76 / 0.77 -> 0.74 | 19.4 -> 24.6 / 20.4 -> 25.3 |
| liver | frontal / side | 1 | 0.81 -> 0.81 / 0.84 -> 0.87 | 8.9 -> 9.4 / 13.7 -> 8.5 |
| scapulae | frontal / side | 1 | 0.75 -> 0.75 / 0.75 -> 0.74 | 17.9 -> 20.0 / 14.4 -> 15.5 |
| humeri | frontal / side | 1 | 0.55 -> 0.55 / 0.53 -> 0.46 | 15.5 -> 18.8 / 17.3 -> 20.8 |
| clavicles | frontal / side | 1 | 0.51 -> 0.51 / 0.43 -> 0.45 | 5.9 -> 6.3 / 15.9 -> 18.6 |

Reading: the spine-only pose leaves the result about where it started. The largest remaining differences are the
heart (about 2 cm, the film heart sits lower), the shoulder girdle and arms (1.5 to 2 cm), and ribs (about 1 cm).
These match what the pose does not model yet: breathing, arm position, and soft tissue under gravity.

## Caveats

- One patient. No conclusion about the method follows from this table.
- FleXray is not ground truth. Its paper reports Dice 0.74 for ribs and 0.92 for lungs on frontal chest films, and
  no evaluation on side chest films. Its errors are inside these numbers.
- FleXray works at 256 x 256; the films here are 252 x 217 at 1.56 mm per pixel.
- A film outline and a projected CT outline are not the same thing for organs: the film lung field stops at the
  heart and diaphragm shadows, while the projected CT lung includes lung behind them. Bones are less affected.
- Centre distance is on the detector, not in the patient (magnification about 1.03), and it includes any camera
  error. The cameras were refined on image similarity, separately for before and after.
- A detector pixel counts as inside a projected structure when the ray crosses more than 3 mm of it. This threshold
  was chosen, not tuned.
- The lab rig removes the arms from the warped CT (its couch and arm mask). The humerus labels here were moved by the
  rig's field but the arms are not in the warped image.

## What could be wrong

- Label naming between the two tools was matched by name (for example `vertebrae_T4` to `vertebra_t4`); if FleXray
  counts vertebrae one level off on the film, per-vertebra distances are wrong by one level (about 2 cm). The side
  view value of 8 mm does not suggest that here, but it was not checked by eye for every level.
