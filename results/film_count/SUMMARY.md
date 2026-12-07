# LIDC-IDRI: patients with a frontal and a lateral chest film (2026-12-07)

## Result

193 LIDC-IDRI patients have a chest CT and a film series that holds at least one frontal and one lateral image, by the
DICOM header of each image.

| Step | Patients |
|---|---|
| LIDC-IDRI patients with a CT (TCIA series list) | 1010 |
| with a DX or CR film series | 290 |
| film series has 1 image (not downloaded, no pair possible) | 91 |
| film series has 2 or more images (downloaded, 3.4 GB, headers read) | 199 |
| of those, at least one frontal and one lateral image by header | 193 |
| of those, exactly one frontal and one lateral | 158 |

The other 35 of the 193 have 3 to 8 images (repeats); one frontal and one lateral has to be chosen for each.

The 6 without a pair: 3 patients have only frontal images (0011, 0031, 0093) and 3 have no orientation tag (0098, 0104,
0130, ImageShare CR; these may still be a frontal and a lateral, not checked by eye).

Figure: `film_thumbs.png`, 24 of the 193 patients (every 8th), frontal and lateral as labelled from the header. In all 24
the header label matches the picture. The other 169 were not looked at.

## Header facts (478 images in the 199 series)

- View rule: `PatientOrientation` row direction L = frontal (275 images), P = lateral (197 images), empty = unknown (6).
  `ViewPosition` is empty in 474 of 478 images, so PA against AP is not recorded. Study descriptions say "PA & LATERAL" or
  "2 VIEW".
- Source-to-detector distance is present for all 193 patients (1800 mm in 449 images, 1828 to 1890 mm in the rest).
- Detector pixel size was read for 198 of 478 images (0.194 to 0.200 mm). For the other 280 the two tags the script reads
  (`ImagerPixelSpacing`, `PixelSpacing`) are empty; most of those are 2022 x 2022 images. Another tag may hold it; not
  checked. The fit needs it.
- Detectors: GE Revolution XQi or XRd for 183 of the 193, "Thunder Platform" 8, ADS_1.0 2.

## Caveats

- Posture is not stated in any of the 199 series (no "sitting", "standing", "stretcher" or "portable" in the series,
  processing or protocol text). A source distance of 1800 mm and a PA and lateral pair are what a standing or seated
  chest stand gives, but that is an inference. The words "Sitting" and "Stretcher" seen earlier are in single-image series.
- The time between CT and film cannot be read from TCIA: every date in the collection is set to 2000-01-01. The "within
  7 days" statement in `docs/DATA.md` comes from the collection description, not from these headers.
- The count says nothing about image quality, field of view or whether the CT covers the whole thoracic spine. One of the 24
  sampled frontal images (0116) has unusual processing.
- The CTs for the 193 patients total 15.2 GB. Free disk is 12.6 GB, so they do not fit at once; they have to be processed
  in batches and the DICOM deleted after conversion, or disk freed.

## Files

`series.csv` (all CT, DX, CR series), `pairs.csv` (film series with its CT), `film_images.csv` (one row per image),
`film_patients.csv` (one row per patient, with the series UIDs), `thumbs.npz`, `film_thumbs.png`.
Scripts: `scripts/lidc_list_films.py`, `scripts/lidc_film_headers.py`, `scripts/lidc_film_summary.py`.
Films are in `data/lidc_films/<patient>_film`.
