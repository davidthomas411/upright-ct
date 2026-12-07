# Like-for-like comparison: real film against generated film

Date: 2026-12-07. 12 LIDC-IDRI patients (each: 1 supine chest CT, 1 frontal and 1 side film). Script:
`scripts/compare_build.py`. Page: `site/index.html` (`scripts/site_page.py`).

## What is compared

- REAL FILM (upright): the patient's radiograph.
- GENERATED FILM, before: computed from the supine CT through the fitted camera.
- GENERATED FILM, after: computed from the CT after deformation (spine curvature only, six numbers).

FleXray outlines the structures on all three. The number is the mean distance between the outline on the real film and
the outline on the generated film (mm on the detector, both directions averaged). Per patient, the median over the
outlines of a group on both views. This replaces the earlier comparison in `results/film_seg`, which compared FleXray
on the film against projected 3D CT masks (two different tools).

## Numbers (12 patients; median over patients)

| group | before, mm | after, mm | patients where after is smaller |
|---|---|---|---|
| thoracic vertebrae | 6.6 | 6.2 | 8 of 12 |
| ribs | 6.1 | 6.2 | 8 of 12 |
| sternum | 4.6 | 4.3 | 7 of 12 |
| lungs | 5.3 | 5.2 | 5 of 12 |
| heart | 6.5 | 6.6 | 8 of 12 |
| liver | 10.6 | 11.3 | 5 of 12 |
| clavicles | 8.6 | 8.9 | 4 of 12 |
| scapulae | 10.6 | 10.3 | 3 of 12 |
| humeri | 16.4 | 16.8 | 5 of 12 |

Reading: fitting spinal curvature alone does not change the agreement. No test was run on these differences; they
are within a few tenths of a mm. The remaining gap is largest for arms and shoulder girdle and for the liver, which
fits what is not modelled: arm position, breathing and gravity on soft tissue.

Figure: `LIDC-IDRI-0166/stage_3_real_film_gap.png` (white real, blue generated before).

## Caveats

- FleXray outlines are model outputs. The same tool on both sides removes part of its bias, not all: the generated
  films are computed from a 3 mm CT grid and are blurrier than real films.
- Vertebra numbers fall in two clusters across patients: about 3 mm (0166, 0243, 0232, 0275) and about 13 mm (0279,
  0261, 0286). The second cluster may be FleXray numbering the vertebrae one level apart on the two films, not a real
  13 mm gap. Not checked by eye yet.
- LIDC-IDRI-0170 is an outlier (vertebrae 63 mm, ribs 37 mm). The camera fit has probably failed for this patient.
  It is included in the medians.
- The generated films have no arms (the lab warp removes them), so the humerus and part of the scapula numbers
  describe that as much as arm position.
- Distances are on the detector and include camera error. Cameras are fitted by image similarity, separately before
  and after.
- Film posture is not recorded in the headers; "upright" is inferred.

## What could be wrong

- If the camera fit absorbs part of the posture difference (it is a free rigid fit per film), "before" is smaller than
  the true supine-to-upright gap.
- The pose was fitted to image similarity, not to these outlines. A fit to the outlines may do better with the same
  six numbers.
