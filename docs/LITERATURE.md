# Literature check: how novel is the chest abstract?

Done 2026-12-07 with PubMed and web searches (about a dozen queries) and four page reads. It is not a systematic review.
"Read" means the page text was read by a fetch agent in this session; "search result" means only the search summary was
seen, so details need checking before they are cited. Sources already in `EVIDENCE.md` are not repeated in full.

## Short answer

The use case is not new and the idea of the warp is not new. What was not found is a test of a skeleton-driven warp
against real upright images of the same patients, in any body site. The closest published methods were validated on
supine or simulated data, or not at all.

## 1. The same use case: supine diagnostic imaging into upright geometry

| Work | What it does | Validation | Skeleton model |
|---|---|---|---|
| Schreuder, Paragios, Kissick, Lis, Underwood, Mackie 2023, J Appl Clin Med Phys 24(8):e14079 (read). https://pmc.ncbi.nlm.nih.gov/articles/PMC10402665/ | Technical note from Leo Cancer Care and TheraPanacea. States this exact problem. Two workflows that deform a supine MRI into the upright CT geometry through a synthetic CT or synthetic MRI and ordinary deformable registration. Mainly pelvis. | None. No metrics, no patient count; one pelvic example. Authors say the deformable step "will still require special attention". | No |
| Martire et al. 2024, arXiv 2406.04883 (in `EVIDENCE.md`) | Deformable registration between upright and supine CT, six thoracic pairs, region limited to the ribcage. | Lung Dice and Hausdorff distance only; no landmark error. | No |
| Liu, Waddington, Shan, Dong, Keall, AAPM 2021 abstract (read). https://w4.aapm.org/meetings/2021AM/programInfo/programAbs.php?aid=58775 | Supine lung MRI deformed to seated MRI of volunteers with contour-based deformable registration, on an MRI-Linac. | Lung Dice 0.86 after against 0.76 before (repeat upright scan 0.90). Number of volunteers not given. | No |
| ESTRO 2026 abstract, ten volunteers, paired supine and upright MRI (search result only) | Deformable registration with biomechanical regularisation between postures. | Not read. | Not known |

Reviews (Volz 2024, Hegarty 2022, in `EVIDENCE.md`) name the lack of upright MRI and PET as an open problem.

## 2. The same kind of method: rigid bones, interpolated soft tissue

| Work | What it does | Tested against a real second posture? |
|---|---|---|
| Gopalakrishnan, Dey, Golland, "PolyPose", NeurIPS 2025, arXiv 2505.19256 (read; later half from a summary). Code: https://github.com/eigenvivek/polypose | Warps a CT to match as few as two X-rays. Each segmented bone gets a rigid transform; the field between bones is a distance-weighted blend, with no folding by construction. Soft tissue is not fitted, it follows the bones. | Head and neck radiotherapy CTs (31 patients, synthetic X-rays), hip cadavers (6, real X-rays), thorax CBCT (13). Not upright; the paper mentions supine against standing only as an example. |
| Zhang, Zhao, Unberath (Johns Hopkins) 2026, arXiv 2607.02156 (read) | Fits the SMPL body model to a whole-body CT, binds TotalSegmentator bones and organs to a rig, and re-poses them from motion capture. Bones rigid. Soft tissue moved in coarse rigid blocks, remainder filled with one HU value. | No. Three subjects. The authors state it is not validated against ground-truth anatomy or radiographs. No radiotherapy use. |
| Bauer et al. 2023, Phys Med Biol, doi 10.1088/1361-6560/acc7f1; Teske 2017; Steger and Wesarg 2012 (in `EVIDENCE.md`) | Articulated skeleton as the transformation model in head and neck registration. | Supine to supine. |
| Li et al. 2015, Med Image Anal, doi 10.1016/j.media.2014.12.008 (search result) | Patient-specific biomechanical model as a whole-body CT registration tool. | Not read. |
| Articulated whole-body skeleton registration, PET/CT, 16 prostate patients (search result). https://inis.iaea.org/records/mpq33-4ep66 | Each bone aligned rigidly; better than one rigid transform. Bones only. | Supine to supine. |
| Polyaffine and polyrigid transforms for articulated structures (search result). https://pmc.ncbi.nlm.nih.gov/articles/PMC2673624 | The mathematical family the warp belongs to. | Not applicable. |
| Harmouche et al. 2012, Comput Med Imaging Graph, doi 10.1016/j.compmedimag.2012.03.003 (search result) | Articulated spine model to register prone MRI to standing X-rays in scoliosis. | Standing X-rays are the target. Spine only. |

## 3. Supine CT against upright radiographs of the same patient

| Work | Finding |
|---|---|
| Hajnal et al. 2022, Sci Rep 12:20382 (read). https://pmc.ncbi.nlm.nih.gov/articles/PMC9701766/ | 50 patients. CT vertebra meshes L1 to sacrum moved rigidly onto biplanar standing radiographs. Lumbar lordosis differed by 5.6 degrees (mean absolute) between supine CT and standing film, 2 to 3.4 degrees per segment. Up to an hour of manual work per case. Bone meshes only; no soft tissue, no image volume. |
| Bayat et al. 2020 to 2022, arXiv 2007.06612, PMID 35202204 (search result) | Network that infers the 3D standing spine from two radiographs. No CT warp. |
| Kim, Namgung, Lee, Park, Lee 2026, J Clin Med 15:5951 (read in full). https://doi.org/10.3390/jcm15155951 | 185 women. T4 to T12 Cobb angle 32.9 +/- 7.7 degrees on standing film against 25.9 +/- 6.6 on supine chest CT; standing about 7.4 degrees higher; r = 0.799; 6.0 +/- 5.6 months between the two. So the thoracic spine is more curved standing. Angle only; nothing is warped. |
| Dworzak et al. 2010 (search result). https://www.doi.org/10.1007/S11548-009-0390-2 | Rib cage pose from chest radiographs with a shape model; a related paper found silhouette fitting unreliable for ribs because neighbouring ribs look alike. |

## 4. How the chest differs upright (upright CT, Keio group and others; abstracts read through PubMed)

- Yamada et al. 2020, Respiration, doi 10.1159/000507265 (32 volunteers) and Sci Rep, doi 10.1038/s41598-020-73240-8
  (100 volunteers): lung and lobe volumes are larger standing than supine.
- Yang et al. 2014, Pract Radiat Oncol, doi 10.1016/j.prro.2013.04.005: upright against supine MRI in 5 volunteers, lung
  volume and breathing motion, framed for upright thoracic radiotherapy.
- Summerfield et al. 2026, arXiv (PubMed-indexed preprint): position of cardiac substructures on upright against supine CT
  in thoracic patients.
- Blumenfeld et al. 2026, Radiother Oncol, doi 10.1016/j.radonc.2026.111885: upright proton therapy for thoracic
  re-irradiation, ten patients, interim results. Shows the chest is a current clinical site for upright treatment.
- Suzuki et al. 2024, Eur J Cardiothorac Surg, doi 10.1093/ejcts/ezae408: thoracic shape on upright against supine CT
  (21 pectus patients, 35 volunteers), including a T6 to T12 plumb-line distance.

These report volumes and shapes. None was found that maps one posture onto the other with a skeleton model.

## What this means for the abstract

Not novel, and should be cited rather than claimed:

- the problem statement (Schreuder 2023);
- deformable registration between supine and upright chest images (Martire 2024, Liu 2021);
- warping a CT with rigid bones and blended soft tissue, including to match X-rays (PolyPose 2025);
- re-posing a CT with a body-model rig (Zhang 2026).

Not found, and so the claim the abstract can make:

- a skeleton-driven warp tested against real upright images of the same patients;
- a measurement, in tens of patients or more from public data, of how much of the supine to upright chest difference bone
  motion explains and how much it leaves (diaphragm, lungs);
- any quantitative validation of the Schreuder workflow's deformable step.

Risks:

- PolyPose is the nearest competitor and has public code. A reviewer may ask why it was not used or compared. It is also a
  candidate tool for the step this study has not built yet, fitting the CT bones to the films.
- Zhang 2026 names validation against radiographs as its missing piece. That group could publish it.
- The size of the thoracic spine change: about 7 degrees of kyphosis on average (Kim 2026, above), so it is not negligible.
- PolyPose was tried on one LIDC patient on 2026-12-07 (`results/polypose_trial/SUMMARY.md`). It runs here, but the
  unconstrained per-bone fit gave implausible vertebra rotations. A fit constrained by the lab's kinematic rig is a
  candidate contribution.
- Unpublished and vendor work (Leo Cancer Care, TheraPanacea, P-Cure) would not show in these searches, and neither would
  2027 conference abstracts.
