# Supine CT versus standing chest film: pilot pipeline

Compares, for each patient, a frontal film simulated from the supine CT with the patient's real PA chest radiograph.
Data: LIDC-IDRI on TCIA (CT and chest radiograph from the same patient within 7 days; CC BY 3.0).

## Steps

0. `render_radiographs.py <dir with downloaded radiograph series> <out dir>` writes the 8-bit PNGs and `meta.json`
   that `pilot_run.py` reads (paths are set at the top of `pilot_run.py`).
1. `../scripts/tcia_get_series.py <SeriesInstanceUID> <new empty dir>` downloads one series (CT or radiograph) from the NBIA API.
2. `ctlib.py` loads a CT, segments the lungs (threshold, trachea removed), and renders a perspective projection
   (source behind the patient, 1800 mm source-to-detector, detector at the anterior surface).
3. `film_seg.py` segments lungs and heart on an 8-bit frontal film with the open ChestX-Det PSPNet from
   torchxrayvision (weights download from GitHub on first use). The film segmenter is called the same way for the
   real film and for the simulated film, so segmenter bias is shared. FleXray can replace it where its Hugging Face
   weights are reachable; only `film_seg.segment` changes.
4. `pilot_run.py <patient number>` runs one patient end to end and writes `measures_<id>.json` and `masks_<id>.npz`.
5. `pilot_qa.py <patient number>` draws the three-panel check figure; `pilot_summary.py` gives the paired table, the
   strip plot and the overlay sheet. `pilot_resegment_real.py` repeats only the real-film segmentation.

## Measures

All are ratios inside one image, so no pixel size is needed: dome position below the lung apex, lung height
(apex to lowest lung point), lung width, each divided by the lung-field width of that image. Differences
(standing film minus simulated film) are converted to mm with the CT lung-field width at the detector plane.
Lung width is a control: it should not change much with posture.

## Assumptions to review before using the numbers

- Posture is not recorded in the radiograph headers. PA protocol with 1800 mm source-to-detector distance is taken as standing.
- Film pixels are taken as square. Non-square films are padded, not stretched.
- The CT lungs are segmented by threshold; the film lungs by a model trained on other data.
- Heart width is not used: the segmenter did not outline the heart reliably on simulated films.
- The simulated film uses a plain line integral with water-equivalent attenuation; no scatter, no detector processing.

## Setup

Python 3.10 or newer: numpy, scipy, scikit-image, pydicom, matplotlib, pillow, torch, torchvision, torchxrayvision.
Run scripts with `python3 -I` when they read downloaded data. Paths at the top of `pilot_run.py` and the QA scripts
point to the working folders used here and need editing.
