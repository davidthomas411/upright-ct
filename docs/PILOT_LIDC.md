# Earlier pilot: supine CT against standing chest film (LIDC-IDRI)

This is background. It tests soft tissue that a skeleton-driven model does not move, so it is not the focus of the current
study. Code is in `pilot_lidc/`; its `README.md` has the steps and assumptions. Numbers are in
`pilot_lidc/results/summary.json`, figure in `pilot_lidc/results/summary_paired_differences.png`.

## What was done

- 14 LIDC-IDRI patients (numbers 0020, 0025, 0030, 0038, 0045, 0049, 0078, 0110, 0166, 0188, 0203, 0223, 0261, 0276), each
  with a CT and a chest radiograph from within 7 days. All 14 CTs have a supine patient position in the header.
- For each patient, a frontal film was simulated from the supine CT (perspective projection, water-equivalent line integral,
  1800 mm source to detector). Lungs were segmented on the real film and on the simulated film with the same model
  (ChestX-Det PSPNet from torchxrayvision), so segmenter bias is shared.
- Measures are ratios inside one image, converted to millimetres with the CT lung-field width at the detector plane:
  dome position below the lung apex, lung height, lung width. Difference = real film minus simulated film, so a positive value
  means the structure is lower, or larger, on the real film. Lung width is the control.

## Result (n = 14 patients, median and interquartile range, millimetres)

| Measure | Median | Interquartile range | Patients positive | Wilcoxon p |
|---|---|---|---|---|
| Right dome | +25.9 | +9.8 to +38.0 | 14 of 14 | 0.00012 |
| Left dome | +18.7 | +13.9 to +27.5 | 14 of 14 | 0.00012 |
| Right lung height | +21.6 | +11.4 to +26.0 | 12 of 14 | 0.0012 |
| Left lung height | +14.8 | +5.8 to +20.6 | 14 of 14 | 0.00012 |
| Right lung width (control) | +5.2 | +1.0 to +7.3 | 12 of 14 | 0.020 |
| Left lung width (control) | -2.1 | -5.3 to +0.6 | 4 of 14 | 0.15 |

Both diaphragm domes sit lower on the real film than on the film simulated from the supine CT in every patient. The width
controls change by a few millimetres.

## What could be wrong

- Posture is not recorded. The view position field is empty in all 28 radiographs from these 14 patients. The 1800 mm distance
  (26 of 28 films) and a PA protocol are taken as standing. That is an inference.
- CT and film differ in time (up to 7 days), breath-hold and arm position.
- The film segmenter was trained on other data; the CT lungs were segmented by threshold. Heart width was dropped because the
  segmenter did not outline the heart reliably on simulated films.
- The simulated film has no scatter or detector processing. Film pixels are taken as square.
- Fourteen patients. The segmentations were not reviewed by a clinician.

## Use in this study

It gives one example of organ motion under posture change that is not a bone effect (the right dome is about 26 mm lower).
For a skeleton-driven model it is expected to be unchanged, and it goes in the report as a scope limit.
