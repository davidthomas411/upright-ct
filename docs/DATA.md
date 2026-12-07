# Data

Nothing here is stored in the folder. Download into `data/` (ignored by git), one new empty folder per download.
Treat every download as untrusted: no execution from inside it, and run Python that reads it with `python -I`.

## 1. CT Colonography (TCIA), the main data for Task 1

- Collection "CT COLONOGRAPHY" on The Cancer Imaging Archive. Per the NBIA API on 2026-12-07: 825 patients, 3451 CT series,
  licence CC BY 3.0. Use the citation text on the collection page when reporting results.
- Each patient is scanned supine and prone in one session. The bowel is distended with gas, and gas and contents differ
  between the two scans.
- `scripts/ctc_list_pairs.py` found 597 patients with a supine and a prone series of at least 200 images in one study, and
  570 after leaving out series whose description contains "flip". A pair is about 570 MB (median); 20 pairs about 11 GB;
  all 570 about 324 GB.
- Series descriptions are not uniform: "Colo_supine 1.0 B30f", "SUPINE", "SUPINE 2MM AXIALS",
  "Recon 2: ABD PEL WITHOUT - SUPI", and a "Prone Colon flipped up/down" variant. The script picks by the substrings "supi"
  and "pron". Check the DICOM headers (`PatientPosition`, `ImageOrientationPatient`) of every series before using a pair.
  A patient can have several reconstructions per posture (different kernels or slice thickness). The script keeps the one
  with the most images; check that it is the one you want.
- API base used by the scripts: `https://services.cancerimagingarchive.net/nbia-api/services/v1/`, no login needed. It
  worked from the cloud workspace on 2026-12-07.
- What the pairs can test: registration failure on bone across a large posture change with reversed gravity. What they cannot
  test: standing posture or skeleton articulation. Say so in every summary.

## 2. University of Utah HIVE sets, for Task 2

Both records are open downloads of one zip each, plus a README, on hive.utah.edu. The record pages and README files were read on
2026-12-07 through the web fetch tool. The zips were not downloaded and their contents were not inspected: the cloud shell
cannot reach hive.utah.edu, and neither can the PC's Linux shell. Download from the record page in a browser on this PC, or
test whether Python on the Windows side reaches the host.

| | Record cftes-sc590 (start here) | Record makj2-87f78 |
|---|---|---|
| Link | https://hive.utah.edu/records/cftes-sc590 | https://hive.utah.edu/records/makj2-87f78 |
| Title | Dual Fluoroscopy In Vivo Pelvic and Hip Joint Kinematics in Patients With Cam Femoroacetabular Impingement Syndrome | Standing Anterior Pelvic Tilt is Correlated with the Proximal Femur Shape of Individuals with Cam Morphology |
| DOI, paper | 10.7278/S5d-btv7-ztpw; 10.1002/jor.24509 | 10.7278/S5d-6yyb-3qjg; 10.1016/j.clinbiomech.2026.106767 |
| Collected, released | 2014 to 2016, released 2025 | 2022 to 2025, released 2026 |
| Participants | Two groups, Cam (patients) and Norm (controls). The README says 18 cases; its folder note lists Cam_03 to Cam_09 and Norm_02 to Norm_15, which is 21, so check the real count | 32 participants in three groups (symptomatic cam, asymptomatic with cam morphology, asymptomatic without); per-group counts are in Participant_Demographics.xlsx |
| CT posture | Supine (stated in the README) | Not stated |
| Standing pose | Dual fluoroscopy on an instrumented treadmill; one file per activity, including `Static` (standing, feet hip-width apart), plus Walk, Walk_SS, Incline, Abduction, FHJC, PivotER, PivotIR. Up to two trials per activity; not every participant has every activity | Static standing from biplane videoradiography, averaged over at least 12 frames with quaternion averaging. Pelvic incidence and sacral slope come from supine MRI |
| Transform files | `DFS_SubjID_[Activity].txt`: comma-delimited, one row per time point, 32 columns = two 1x16 row-major 4x4 matrices (femur, then pelvis), native CT space to the lab frame. 100 Hz, 10 Hz low-pass. Units not stated | `SubjID_static_DFS_viconspace.txt`: 32 columns = femur and pelvis 4x4 matrices, native imaging space to the lab (Vicon) frame. Units not stated |
| Per subject | Femur.k, Pelvis.k, Femur_Pelvis.k, Knee.k (meshes), Landmarks.xlsx, Hip_CT.nii.gz, Knee_CT.nii.gz | Femur.k, Pelvis.k, Femur_Pelvis.k, Knee.k, Landmarks.xlsx, hip CT or sCT .nii.gz, knee CT, sCT or VIBE .nii.gz, the static transform. Also femur and pelvis shape models (2,048 and 4,096 particles) |
| Size, licence | 3.2 GB (`Hive_Cam_FAIS_Biomechanics.zip`). Record page: CC BY 3.0. README revised 2025-12-02: CC BY, reuse with attribution. The study doc recorded an older README as CC BY NC | 5.0 GB (`20260223_PelTiltCamMorphology_Anderson.zip`). Record page: CC BY 3.0. README: CC BY |

A third record (Anderson et al. 2026, subtalar joint, https://hive.utah.edu/concern/datasets/bv73c051k) is about the ankle. Leave it
unless David asks.

What these sets can test: for each participant, the change in pelvis and femur pose from the supine CT to measured standing,
which gives the real size of the pelvic change and the error of a population-mean predictor. They hold no standing image volume
and little or no soft tissue beyond the hip and knee region. The READMEs I read do not state the lab frame's axes or which
direction is vertical; pelvic tilt relative to vertical needs that from the papers, while the femur-to-pelvis angles do not.
The repo's warper is built around whole-body CT (see `REPO_NOTES.md`), so running it on these volumes probably needs a patch.

## 3. LIDC-IDRI (TCIA), background for the film pilot

- 290 patients have a chest CT and a chest radiograph within 7 days. Licence CC BY 3.0. See `PILOT_LIDC.md`.
- Posture is not recorded in the radiograph headers.

## 4. Other data in the study doc

- 4D-Lung (TCIA): used by the lab repo for between-scan tests, with CBCT slabs of 15 cm.
- No open paired upright and supine MRI or CT volumes were found. Weight-bearing CT of the legs, pelvis and spine is in
  orthopedic use, and the volumes sit with the authors. The study doc lists the studies.
- Three TCIA patients have supine and upright abdominal radiographs from one visit.
- Everything else (dental CBCT, upright MRI, multi-posture studies, upright proton) is in the study doc and is not needed for
  Tasks 1 to 4.

## Access notes

- On 2026-12-07 the cloud shell and a Linux shell on this PC (both used from the chat) reached TCIA, GitHub and PyPI, and
  neither reached hive.utah.edu, huggingface.co, zenodo.org or download.pytorch.org. This session's own network was not tested;
  test each host in Task 0.
- TotalSegmentator weights come from GitHub releases and uniGradICON weights from
  `github.com/uncbiag/uniGradICON/releases` (checked in the package code of TotalSegmentator 2.18.0 and unigradicon 1.0.6).
  Hugging Face is not needed for Tasks 0 to 3.
- TotalSegmentator downloads its weights on first use. The SAM 3D Body checkpoint used by the lab repo needs a Hugging Face
  login and acceptance of terms; only Task 4 uses it.
