# Evidence and sources

Each entry was checked against the page or record on 2026-12-07, except where marked "from the study doc", which means it was
taken from `STUDY_DOC_EXPORT.md` and not rechecked. Numbers are as the sources state them.

## Upright radiotherapy

- Hegarty et al. 2022, "Please Place Your Seat in the Full Upright Position: A Technical Framework for Landing Upright
  Radiation Therapy in the 21st Century" (Frontiers in Oncology, from the DOI 10.3389/fonc.2022.821887). Few solutions exist
  for acquiring CT of upright patients. Patient position can influence the position of some tumours and organs at risk. Dose
  calculation relies on accurate HU values; CBCT scatter makes HU inaccurate.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC8929673/
- Volz et al. 2024, "Opportunities and challenges of upright patient positioning in radiotherapy", Phys Med Biol 69(18):18TR02,
  review covering photon and particle therapy. https://doi.org/10.1088/1361-6560/ad70ee
- Rahim et al. 2020, "Upright Radiation Therapy: A Historical Reflection and Opportunities for Future Applications",
  Front Oncol 10:213. https://pmc.ncbi.nlm.nih.gov/articles/PMC7052284/

## Registration across posture and its limits

- Kim, Matuszak, Saitou and Balter 2013, "Distance-preserving rigidity penalty on deformable image registration of multiple
  skeletal components in the neck", Med Phys 40(12):121907. 25 planning CT and CBCT pairs from five patients. Mean maximum
  registration error (LR, AP, IS): without a penalty 2.11, 2.49, 2.46 mm; with an existing orthonormality-based penalty
  1.53, 1.64, 1.64 mm; with their distance-preserving penalty 0.86, 1.12, 1.33 mm. The main displacement-field discrepancies
  came from a 6.6 degree rotation of C1 about the superior-inferior axis: the new penalty corrected it and the existing
  penalty still showed it. Without a penalty there was considerable local deformation in the vertebral bodies.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC3843756
  The elastix `TransformRigidityPenalty` used in `scripts/bone_metrics.py` is of the orthonormality type (linearity,
  orthonormality and properness conditions). Whether it is the "existing" penalty in this paper was not checked.
- Martire et al. 2024, "Upright to supine image registration and contour propagation for thoracic patients",
  arXiv 2406.04883. Six paired 4DCTs. A region of interest around the ribcage was used to reduce artefacts. There was no
  ground truth; quality was judged by Dice and average Hausdorff distance on lung structures (about 0.94 to 0.95 and 1.5 to
  1.6 mm). Neither target registration error nor landmark error is reported. The study doc lists arm position, adipose
  sagging, organ shift and spine curvature as the challenges named in the paper. https://arxiv.org/abs/2406.04883
- Han et al. 2014, "A nonlinear biomechanical model based registration method for aligning prone and supine MR breast
  images", IEEE Trans Med Imaging 33(3):682-694, PMID 24595342. The authors state that, for this large deformation,
  nonrigid intensity-based registration or biomechanical modelling alone is limited. Their combined method (gravity-loading
  finite element model, then intensity-based registration) gave a target registration error of 8.44 +/- 5.5 mm over 45 skin
  fiducials in five breasts and was best of three nonrigid methods on fiducials. https://www.pubmed.gov/24595342/
- Eiben et al. 2016 (online 2015), "Symmetric Biomechanically Guided Prone-to-Supine Breast Image Registration",
  Ann Biomed Eng 44:154-173. Biomechanical simulation with image-derived forces. Mean target registration error over all 14
  clinical datasets fell from 69.7 mm to 5.6 mm. https://pmc.ncbi.nlm.nih.gov/articles/PMC4690842/
- Articulated skeleton as the transformation model:
  - Steger and Wesarg 2012, "Automated Skeleton Based Multi-modal Deformable Registration of Head&Neck Datasets", MICCAI 2012.
    20 CT and MRI pairs; lymph node centroid error 5.33 +/- 2.44 mm with the skeleton only and 5.00 +/- 2.38 mm with skin
    added. https://rd.springer.com/chapter/10.1007/978-3-642-33418-4_9
  - Teske et al. 2017, "Handling images of patient postures in arms up and arms down position using a biomechanical skeleton
    model", Curr Dir Biomed Eng 3(2):469-472. The authors state that standard spline models likely fail when the arms move
    between raised and lowered. https://doaj.org/article/4d28744993f44960b2492c57d78ea297
  - Bauer et al. 2023, "Biofidelic image registration for head and neck region utilizing an in-silico articulated skeleton as
    a transformation model": median target registration error 1.4 +/- 0.3 mm in three patients (from the study doc).
    https://publikationen.bibliothek.kit.edu/1000158461/150693987

## Size of the supine-to-standing change in spine and pelvis

The change depends on the cohort and on what supine is measured with, and the sign of the lordosis change differs between
studies.

| Study | n | Supine measure and standing measure | Pelvic tilt | Lumbar lordosis |
|---|---|---|---|---|
| Hasegawa 2018 (adult spinal deformity, women; from the study doc) | 24 | CT-derived radiographs against standing EOS | 19.2 to 30.7 deg | L1-S1 33.1 to 21.8 deg |
| Lim, preprint (from the study doc) | 50 | supine CT against standing weight-bearing CT | 11.5 to 27.5 deg | not listed |
| Standing versus supine pelvic incidence study (from the study doc) | 110 | mostly scout CT against standing radiographs | 14.0 to 20.6 deg | not listed |
| Xu, Yin, Mo, Global Spine J 2022;12:79-84 | 105 | supine MRI against standing radiographs | 16.3 to 18.5 deg | 50.8 to 53.7 deg |
| Benditz et al., RoFo 2017;189:233-239 | 63, no back pain | supine MRI against standing radiographs | not reported here | L1-S1 47.9 deg on MRI, 45.0 deg standing; single levels higher standing except L5/S1; largest group difference 8.3 deg |

- Xu: https://pmc.ncbi.nlm.nih.gov/articles/PMC8965307. Sacral slope 33.9 to 38.4 deg. Benditz: reported global difference
  2.9 degrees (the abstract gives it as -2.9 degrees, radiograph minus MRI). https://www.thieme-connect.com/products/ejournals/html/10.1055/s-0042-120112
- Hasegawa: https://pmc.ncbi.nlm.nih.gov/articles/PMC6284293/ (from the study doc).
- Supine is the outlier among postures (from the study doc): Beillas 2009, 9 subjects, positional MRI, found organ volumes and
  positions relative to the spine mostly unaffected by posture apart from supine, which moved solid organs by up to 39 mm
  (liver most). Sato 2021 found lumbar lordosis more pronounced standing and supine than seated. Forman 2024 found the pelvis
  rotated rearward by 62 +/- 14% of the seat-back change.
- Arithmetic, not from a source. Pelvis: a tilt change of angle t moves a point at lever arm r from the hip axis by r times t
  in radians; at r = 120 mm, 2.2 degrees is about 5 mm, 6.6 degrees about 14 mm, 16 degrees about 33 mm. Lumbar curve: for an
  arc of length 200 mm with uniform curvature and the sacral end held fixed, a change of 3 degrees in total turning angle moves
  the free end across the curve by about 200 mm x 0.052 / 2 = 5 mm.

## What a camera can constrain

From the lab's own simulation (an earlier chat, 2026-11-10, "Skeleton fitting for point cloud body tracking"): an articulated
fit to a depth point cloud, with 2D keypoints where the start was far off, reached a thorax joint error of about 7 to 10 mm
in the simulated radiotherapy setup; from the planning pose the floor was about 11 mm. The simulation assumed an exact
skeleton-to-skin relationship and had no blankets, breathing or gantry occlusion, so these are not clinical accuracy figures.
Inference: an error of that size can set gross posture but cannot resolve a lordosis change of a few degrees (about 5 mm).

## Tools checked

- `TransformRigidityPenalty` runs in itk-elastix 0.25.4 (ITK 5.4.8) and reduces non-rigid bone motion in a toy test
  (`scripts/bone_metrics.py --selftest`).
- PyPI files: itk-elastix has win_amd64 wheels (cp310; abi3 for cp311 and newer); TotalSegmentator 2.18.0 and unigradicon 1.0.6
  are pure-Python wheels; antspyx 0.6.3 has win_amd64 wheels for cp310 to cp313.
