<!-- Export of the Claude Doc 'Reposing supine CT to upright: data review and study plan' (rev 106, 2026-12-07). Reference copy: the live doc is on claude.ai. Link text that was empty in the doc stays empty here; the URL is kept. -->

# Reposing supine CT to upright: data review and study plan

2026-12-06 · David Thomas

## Summary

A reposing study needs paired supine and upright CT of the same subjects, and no public set of this kind was found.

- Data: paired CT is held by Northwestern Medicine Proton Center (patients, 6 to 18 pairs per paper) and Keio University (volunteers, 32 and 100). New Leo Cancer Care installations at UW Health, McLaren and Centre Léon Bérard have no paired patient data reported yet. No center states open access; one Keio study states access on reasonable request.
- Proxy: TCIA CT Colonography holds prone and supine CT for pipeline development.
- Other imaging: UK Biobank whole-body DXA is acquired supine and no upright PET images were found. Standing radiographs paired with CT are in clinical series with data available on reasonable request and could serve as a 2D upright reference.
- Other upright imaging: paired supine and upright MRI is reported for the pelvis in 15 volunteers at 0.6 T and in 10 volunteers, and for the lumbar spine in 40 volunteers at 0.6 T. Weight-bearing CT of the legs, pelvis and spine is in orthopedic use, with supine pairs published for the knee, the hip and the pelvis. No open dataset of paired upright MRI or standing CT volumes was found. Open Utah datasets pair CT with measured standing poses of the pelvis and femur.
- Dental and head CBCT: 80% of surveyed dental CBCT models scan the patient standing. The five datasets found hold CBCT only, with no posture stated and no paired CT. Upright CBCT with supine CT of the same people is published for 20 to 55 people, with no data statement, and CBCT in both postures for 5 people. DentalSegmentator segments the skull and mandible on CBCT.
- Multi-posture studies: crash-safety, orthodontic and forensic groups imaged 6 to 90 volunteers seated, standing, supine or prone and report organ shifts of about 10 to 50 mm; none states that image volumes are shared. The Australian DST report tabulates landmark positions for 23 men in three breathing and posture conditions, and TCIA holds CT with a chest radiograph for 290 patients in LIDC-IDRI, with posture not recorded. Seven questions with first tests that need no paired upright CT are listed.
- Upright proton: Stanford treated the first patient with Leo Cancer Care's Marie on 4 June 2026, and chair-based systems treat patients at P-Cure in Israel, the Tsyb center in Russia and SPHIC in Shanghai. Two papers offer raw data from the authors, and none says whether that includes patient images.
- Prior work: lung MRI deformation, skeleton posing from CT and supine-to-upright registration exist. None validates a reposed full CT against real upright CT.
- Study: a reposed CT is compared with the real upright CT by landmarks and structure overlap, against rigid, skeleton-driven, organ-term and population methods. Data requests go out first.
- Proof of principle: tiers that use public data and published values run while data requests are pending, and a volunteer tier needs a partner site. A single patient cannot be rebuilt as a paired volume from video or screenshots, and figure pairs and video support a visual check and a test of the pose step only.

## Upright CT data

No public upright CT dataset was found. Paired supine and upright CT exists at a few centers, and none of the papers opened points to a data repository.

| Center | Upright CT system | Paired supine and upright data reported | Data access stated |
|---|---|---|---|
| [Northwestern Medicine Proton Center](https://protoncenter.nm.org/whats-new), Warrenville IL | Philips Brilliance Big Bore configured by P-Cure, backrest 20° from vertical, vertical CT in use since October 2016; supine on a GE LightSpeed | Thoracic proton patients with supine and upright 4DCT from the Proton Collaborative Group registry: [18 pairs for lung volume](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10691637/), [6 pairs](https://arxiv.org/abs/2406.04883) in a registration study, [8 patients](https://arxiv.org/abs/2609.36449) in a cardiac study | No statement in two papers; "not available at this time" in the third |
| [Keio University Hospital](https://pmc.ncbi.nlm.nih.gov/articles/PMC12659745/), Tokyo | Canon (formerly Toshiba) 320-row upright and seated CT, installed 2017 | Same-day supine and standing CT of healthy volunteers: [32 volunteers](https://pmc.ncbi.nlm.nih.gov/articles/PMC7490509) for lung and lobe volumes with arms down in both positions, [100](https://pmc.ncbi.nlm.nih.gov/articles/PMC7530723)[volunteers](https://pmc.ncbi.nlm.nih.gov/articles/PMC7530723) for lung and lobe volumes with arms raised supine and down standing, and [100 volunteers](https://doi.org/10.1186/s13018-020-01934-w) for shoulder girdle alignment with arms down in both positions | Shoulder paper and 100-volunteer lung paper: data available from the corresponding author on reasonable request; a [venous study](https://link.springer.com/article/10.1007/s00234-024-03357-4) limits viewing to the Keio facility; no statement in the 32-volunteer lung paper |
| [UW Health and UW–Madison](https://leocancercare.com/news-and-events/press-release/first-of-its-kind-proton-therapy-upright-solution-moves-forward-at-uw-health/), Madison WI | Leo Cancer Care Marie, installation announced September 2025 | Phantom studies only: [reliability](https://arxiv.org/abs/2511.02090) and [technical assessment](https://pmc.ncbi.nlm.nih.gov/articles/PMC12904084/) | "Research data are not available at this time" in the first paper; no statement in the second |
| [McLaren Proton Therapy Center](https://leocancercare.com/news-and-events/case-study/mclaren-proton-therapy-center-flint-michigan/), Flint MI | Two Marie units | First patients planned for 2026 | None found |
| [Centre Léon Bérard](https://leocancercare.com/news-and-events/news/leo-cancer-care-and-centre-leon-berard-mark-europes-first-clinical-installation-of-the-marie-upright-radiotherapy-system/), Lyon | Marie, installed July 2026 | None reported; a planned clinical study will use upright CT for lung, breast, and head and neck cancers | None found |
| [University of Kansas Medical Center](https://www.kumc.edu/about/news/news-archive/standing-ct-scanner.html) | Planmed XFI, scans the whole body standing; arrived October 2023 | None reported | Not stated |
| [University Health Network, Toronto](https://www.newswire.ca/news-releases/canon-s-multi-position-ct-system-debuts-in-canada-853937264.html) | Canon multi-position CT, installed June 2026, scans standing, sitting and supine | More than 200 patients evaluated; paired scans of the same patients not stated | Not stated |

Patient cohorts at Northwestern are 6 to 18 pairs and the Keio volunteer cohorts are 32 and 100. The Northwestern pairs differ in more than posture: supine and upright scans come from different scanners, with 2.5 mm supine and 3 mm upright slice spacing in the six-patient study, and in the cardiac study the arms were raised supine and at the side upright. The Keio pairs use Canon scanners in both positions, with arms down in both positions in the 32-volunteer lung and shoulder studies and raised supine in the 100-volunteer lung study.

Holders to approach are the Proton Collaborative Group registry or Northwestern for patient 4DCT, Keio for volunteer CT, and Leo Cancer Care with UW–Madison, whose staff co-authored the cardiac study. Because one Keio paper limits viewing to its facility, a collaboration may need to run the analysis there. The University of Kansas Medical Center has a CT that scans the whole body standing, and its news page reports no paired data. No public mention of an upright CT at Thomas Jefferson University Hospital was found.

## Proxy data

The only public CT with a posture change that was found is the TCIA CT Colonography collection, which holds prone and supine scans. It can test pipeline code and soft-tissue propagation under reversed gravity, and it contains no upright anatomy.

| Collection | Content | Limits |
|---|---|---|
| [TCIA CT Colonography](https://wiki.cancerimagingarchive.net/x/cwBdC) (ACRIN 6664) | 825 participants, 836 studies, 3,451 series, 462.6 GB of DICOM; prone and supine series; CC BY 3.0 | Colon and rectum scans, acquired for polyp detection with bowel preparation, tagging and gas insufflation on [CT scanners of 16 rows or more at 15 centers](https://pmc.ncbi.nlm.nih.gov/articles/PMC2654614). The collection page lists no scanner vendor or technique. The page names prone and supine images for 243 negative cases, 69 cases with polyps of 6 to 9 mm and 35 cases with a polyp of 10 mm or more; the number of participants with both series is taken from the DICOM metadata. |

## Other imaging

Of DXA, PET and X-ray, only standing radiographs were found with real upright anatomy and a paired CT of the same subjects, in published clinical series whose authors state that data are available on reasonable request. UK Biobank whole-body DXA is acquired supine, and no upright PET images were found.

| Source | Imaging and posture | Same-subject data | Access stated |
|---|---|---|---|
| [UK Biobank DXA](https://biobank.ctsu.ox.ac.uk/ukb/ukb/docs/DXA_explan_doc.pdf) and [OSSO](https://osso.is.tue.mpg.de/Dataset.html) | Whole-body DXA with the participant lying flat on the back | No upright scan. OSSO pairs skeleton and body meshes for 2,400 subjects from UK Biobank DXA | OSSO: through a UK Biobank application, with Tier 3 membership |
| [Aziz et al., 2025](https://orbi.uliege.be/handle/2268/341107) | Walk-through PET with the patient standing, tested on a mock-up scanner | Infrared motion tracking of 30 patients and 12 volunteers; PET images from the upright system not stated | No dataset found |
| [Yu et al., 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC13389557/) | Standing biplanar radiographs of 16 patients; biplanar radiographs of 48 subjects during lumbar movements | Lumbar CT of the same subjects; time between CT and radiographs not stated | Not public for privacy and ethical reasons; from the corresponding author on reasonable request |
| [Sevin et al., 2025](https://www.mdpi.com/1648-9144/61/9/1654) | Standing lateral cervical radiographs | Supine CT and supine MRI of the same 108 patients within 30 days | From the corresponding author on reasonable request |
| [TCIA COVID-19-AR](https://wiki.cancerimagingarchive.net/x/JZQvB) | Chest CT and X-ray; radiograph posture not stated | 105 patients and 256 studies; number of patients with both not stated | Public download; CC BY 4.0 on the collection page |
| [Li et al., 2025](https://www.nature.com/articles/s41598-025-06626-1) | Weight-bearing cone-beam CT of the knee | Multidetector CT of the same four patients within ten days, and ten cadaver knees | From the corresponding author on reasonable request |
| [Osteoarthritis Initiative](https://www.niams.nih.gov/grants-funding/funded-research/osteoarthritis-initiative) | Bilateral knee MRI and bilateral PA fixed-flexion knee radiographs; posture of the MRI not stated | 4,796 participants; knee MRI and radiographs of the same participants at baseline and follow-up visits | Images released publicly through OAI Online since 2004 |
| [Multicenter Osteoarthritis Study](https://agingresearchbiobank.nia.nih.gov/studies/most/documents/download/Manual_of_Procedures/Cycle%203%20MOST%20Operations%20Manuals/3J_Knee&FullLimbRadiography_v1.0pMarch2023.pdf/) | Knee MRI; standing PA fixed-flexion radiographs of both knees, weight-bearing lateral radiographs of each knee and AP full-limb radiographs; posture of the MRI not stated | 3,026 existing-cohort and 1,525 new-cohort participants; knee MRI and radiographs of the same participants | Images by request through the [AgingResearchBiobank](https://agingresearchbiobank.nia.nih.gov/news/23), [with restrictions and no commercial use](https://agingresearchbiobank.nia.nih.gov/studies/most/details) |
| [Segal et al., 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4818011) | Standing cone-beam CT of both knees on a modified CurveBeam pedCAT; the MRI was non-weight-bearing | Standing PA fixed-flexion radiographs and 1 T MRI of the same 20 participants from the Multicenter Osteoarthritis Study | No data statement on the page |

OAI and MOST pair knee MRI with knee radiographs of the same participants; the pages opened describe radiographs and MRI, not CT.

A standing radiograph can serve as a 2D upright reference. A digitally reconstructed radiograph of the reposed CT is compared with the same subject's standing radiograph for spine curvature and the outlines of the lungs and diaphragm. Standing cervical radiographs in the Sevin series showed lordosis greater by a mean of 6.21° than on supine CT. Projection geometry, magnification, breathing state, arm position and the time between radiograph and CT affect the comparison.

A published whole-spine comparison ([Hasegawa et al., 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6284293/)) converted supine CT to digitally reconstructed radiographs using the EOS cabin calibration and geometry, and measured both sets with the same software in 24 women with spinal deformity. Pelvic tilt was 19.2° supine and 30.7° standing, and L1–S1 lordosis was 33.1° supine and 21.8° standing. No data availability statement was found.

The [EOS review](https://pmc.ncbi.nlm.nih.gov/articles/PMC4763151) describes simultaneous anteroposterior and lateral whole-body images taken with the patient standing, in 10 to 25 seconds. The TCIA collection does not state radiograph posture, so the view position of each radiograph is checked in the DICOM headers before use.

## Upright MRI, CBCT and surface imaging

Upright MRI images people standing or seated, mostly at a lower field strength than conventional MRI. Volunteer studies pair supine and upright MRI of the pelvis, the lumbar spine, the brain and other regions, and none of them states that data are open.

| Source | Imaging and posture | Same-subject data | Access stated |
|---|---|---|---|
| [Schreuder et al., 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10647982) | Fonar 0.6 T upright MRI of the male pelvis; supine and upright with a semi-full bladder, and upright after voiding | 15 men aged 55 to 75 | Not stated |
| [Weber et al., 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6613826) | Fonar 0.6 T upright MRI of the lumbar spine; supine after 10 minutes lying, then standing | 40 healthy volunteers aged 18 to 30 | Not stated |
| [Vegeas et al., ESTRO 2026 abstract](https://online.flippingbook.com/view/700996046/553/) | Supine and upright pelvic MRI; mean Dice of 0.785 between postures after deformable registration, across prostate, bladder, rectum, small bowel and colon; scanner not stated | 10 healthy volunteers | Not stated |
| [UBC Shared Platform for Upright Open MRI Research](https://uprightopenmri.ubc.ca/our-services) | Walk-in scanner for standing, sitting, squatting and lying; make and field strength not stated | No study data listed | Researchers in industry and government can request services; a limited number of studies a year receive full support for pilot data |
| [Shaikh et al., 2021](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8505414/) | 0.5 T MROpen vertical MRI of the lumbopelvic region; supine, standing, standing with pelvic retroversion and standing with 30° hip flexion | 6 asymptomatic volunteers | Not public; from the corresponding author on reasonable request |
| [Ke et al., 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12436370/) | Rotatable 1.5 T MRI of the brain; supine and upright | 31 healthy volunteers, mean age 26.5 years, scanned in both postures | Not open; from the corresponding author on reasonable request |
| [Leo Cancer Care whitepaper](https://leocancercare.com/news-and-events/news/leo-cancer-care-releases-landmark-whitepaper-anatomical-variations-between-supine-and-upright-positions-across-multiple-body-regions/) | MRI of the pelvis, abdomen, thorax, head and neck and brain; upright imaging at 0°, 20° and 90° inclinations; synthetic CTs derived from the MRI; scanner not stated | 159 MRI scans of healthy volunteers; number of volunteers not stated; 64 paired supine and upright treatment plans | Whitepaper behind a contact form; terms not stated |

A [2026 review](https://discovery.ucl.ac.uk/id/eprint/10231246/7/Jolly_Enabling%20gantry-less%20radiotherapy%20through%20upright%20patient%20positioning_VoR.pdf) notes lower signal-to-noise and fewer imaging techniques at low field, and most reports above cover the pelvis and lumbar spine.

A directory lists an upright MRI center in Philadelphia, [Advanced Diagnostics Upright MRI](https://expectedhealthcare.com/place/imaging-clinic/pa/philadelphia/advanced-diagnostics-upright-mri/). Its scanner and whether it scans research volunteers are not checked.

Paired supine and upright MRI gives a pair without radiation for the volunteer tier. Reposing an MRI needs the segmentation step to work on low-field images, which is checked first.

Cone-beam CT on a linac with a turntable is proposed in a [technical framework](https://pmc.ncbi.nlm.nih.gov/articles/PMC8929673) that reports no patient numbers, and the 2026 review lists a clinical trial at Peter MacCallum on a Varian TrueBeam without a patient count. The review describes surface guidance as still under development. A [structured-light study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7445296) scanned the breast of 10 participants supine and standing: the standing scans left the lower breast unseen, mainly in women with larger breasts, and the page gives no data statement.

## Dental and head CBCT

Dental cone-beam CT images the head and neck, and 80% of the 279 models in a [2020 survey](https://pmc.ncbi.nlm.nih.gov/articles/PMC7719864) scan the patient standing, against 3% supine. The five open or by-request datasets below describe CBCT only, with no second scan of the same people, and none states the posture.

| Dataset | Content | Posture data | Access |
|---|---|---|---|
| [ToothFairy3](https://ditto.ing.unimore.it/toothfairy3) | 532 CBCT volumes in NIfTI from two scanners that are not named; 77 classes including jaws, inferior alveolar canals, maxillary sinus and pharynx | Not stated; no CT or supine scan | Account needed; CC BY-NC-SA 4.0 |
| [ToothFairy2, Bolelli et al., 2025](https://openaccess.thecvf.com/content/CVPR2025/papers/Bolelli_Segmenting_Maxillofacial_Structures_in_CBCT_Volumes_CVPR_2025_paper.pdf) | 530 CBCT volumes, 480 for training and 50 for evaluation, 42 classes; training scans on a NewTom unit (NTVGiMK4) at 0.3 mm, test scans on an i-CAT at 0.4 mm with a 16 cm by 22 cm field of view | Not stated; a chin support is mentioned | CC BY-SA after registration |
| [STS-3D-Tooth](https://huggingface.co/datasets/MedOtter/STS-3D-Tooth) | 371 CBCT volumes, 32 with tooth masks: 241 full head and jaw volumes that store a 1 mm voxel size, with the true spacing not kept, and 130 volumes cropped to the dental arch at about 0.15 mm | Not stated | Open download; CC BY 4.0 per the Zenodo release |
| [CTooth+](https://ar5iv.labs.arxiv.org/html/2208.01643) | 22 labelled and 146 unlabelled CBCT volumes of the teeth on an Instrumentarium OP300, about 0.25 mm in plane | Not stated | GitHub link in the abstract; licence not stated |
| [GEPAR3D dataset](https://zenodo.org/records/15739014) | Labelled CBCT scans from two Polish centers as an external test set, and labels only for 150 volumes from another group's CBCT; number of scans not stated | Not stated | Restricted; requests go to the dataset owners; non-commercial academic licence that bars redistribution and use in projects with commercial entities |

ToothFairy3 and GEPAR3D allow non-commercial use only. Device sheets give a partial indication of posture: the [manufacturer sheet](https://cdn.shopify.com/s/files/1/0556/4393/0705/files/NEWTOM_VGIEvo_Technical_Specifications.pdf) for the NewTom VGi evo, in the same VGi line as the unit named for ToothFairy2, lists standing, sitting or wheelchair positioning, and the thesis in the next table scanned upright on an i-CAT. Neither is a statement about the datasets.

Published studies pair upright and supine scans of the same people for the airway, and one pairs head postures on CBCT. None states that data are shared.

| Source | Imaging and posture | Same-subject data | Access stated |
|---|---|---|---|
| [Abdullah, 2021, MBRU thesis](https://repository.mbru.ac.ae/mbru_server/api/core/bitstreams/e719c7f4-f432-46ed-b686-eaa8b85eeb30/content) | Supine low-dose CT (Toshiba X-vision EX) and upright CBCT (i-CAT), both at 0.4 mm, taken the same day; patients with obstructive sleep apnea | 30 men aged 26 to 60; the count after exclusions is not given | No data statement on the page |
| [Upper airway geometry study, 2014](https://pesquisa.bvsalud.org/portal/resource/pt/mdl-23509935), registered as [NCT01594164](https://ctv.veeva.com/study/clinical-study-to-assess-change-in-upper-airway-geometry-between-upright-and-supine-position) | Upright CBCT and supine low-dose CT of the upper airway during tidal nasal breathing; industry sponsor | 20 healthy volunteers aged 37 to 78; five left the analysis because of movement on the upright CBCT | No data sharing statement on either page |
| [Camacho et al., 2014](https://www.cambridge.org/core/product/D958E5D9E76F630B9C96B9B6B7F771D4) | CBCT in both upright and supine positions; scanner not named; retrospective chart review | 5 men with sleep apnea | No data statement on the page |
| [Ayoub et al., 2019](https://link.springer.com/article/10.1007/s00784-018-2478-y) | CBCT upright and seated, CT supine, superimposed in Brainlab ENT 3.0; scanners not named | 55 patients | No data statement on the page |
| [Hong Kong cephalometric study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13160627/) | Upright lateral cephalometric radiograph and supine CT within 3 months; the upright image is 2D | 27 men with sleep apnea | No data statement on the page |
| [Coppelson et al., 2023](https://pubmed.ncbi.nlm.nih.gov/36841260/) | CBCT in natural head position and in one of five other conditions: head tilted up, head tilted down, sitting versus standing, chin rest or swallow; abstract only | 90 adult volunteers | Not stated in the abstract |

A [systematic review](https://pmc.ncbi.nlm.nih.gov/articles/PMC13063646/) of CBCT and CT in dental sleep medicine searched to September 2025 and included 11 studies. It found none with paired upright and supine measurements in the same individuals, and its authors state that acquiring such pairs would not be ethically justifiable. The 2014 airway study above was a prospective study approved by its institutional review boards.

The hyoid moves in opposite directions in two of these studies. The Hong Kong study measures against the Frankfort plane and finds the hyoid lower when supine, and Ayoub et al. find the hyoid and mandible lower on the upright CBCT; their page does not say which structure the scans were superimposed on. The reference frame for aligning the skeleton is therefore fixed per case before soft tissue is compared.

Published differences between upright and supine for the head and neck give a range to compare with a reposed scan. Repeat variation is listed with them because it sets how small a difference can be read.

| Quantity | Published change | Source |
|---|---|---|
| Hyoid position, upright to supine | Hyoid to Frankfort plane distance 99.1 to 106.1 mm and hyoid to cervical vertebra distance 35.7 to 41.7 mm, in 27 men with sleep apnea | [Hong Kong cephalometric study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13160627/) |
| Tongue, upright to supine | Length 74.8 to 70.7 mm and height 36.9 to 38.4 mm | [Hong Kong cephalometric study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13160627/) |
| Airway cross-section, supine to upright | Average area +9.76% and minimum area +26.90%, in 20 healthy volunteers | [Upper airway geometry study, 2014](https://pesquisa.bvsalud.org/portal/resource/pt/mdl-23509935) |
| Total airway volume, upright to supine | 32.6% smaller supine in 5 men with sleep apnea, and cross-sectional area measures 32.3% to 75.9% smaller | [Camacho et al., 2014](https://www.cambridge.org/core/product/D958E5D9E76F630B9C96B9B6B7F771D4) |
| Airway volume, supine to upright | Oropharynx volume larger upright (p = 0.02) and total airway volume not different (p = 0.24), in 30 men with sleep apnea | [Abdullah, 2021](https://repository.mbru.ac.ae/mbru_server/api/core/bitstreams/e719c7f4-f432-46ed-b686-eaa8b85eeb30/content) |
| Head tilt against natural head position | Nasion-basion-C3 angle −10.5° with the head tilted down and +14.4° tilted up, in a study of 90 volunteers across five conditions | [Coppelson et al., 2023](https://pubmed.ncbi.nlm.nih.gov/36841260/) |
| Repeat variation, two supine CTs 3 to 6 months apart | Total airway volume 21.3% and minimum cross-section 35.5% on average, in 10 people | [Intra-individual variation study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8570503) |

Open tools that segment the structures above on CBCT:

| Tool | Structures | Input and licence | Evidence |
|---|---|---|---|
| [DentalSegmentator](https://github.com/gaudot/SlicerDentalSegmentator) | Maxilla and upper skull, mandible, upper teeth, lower teeth, mandibular canal | CT or CBCT, and the page states results do not depend on field of view; 3D Slicer extension, or nnU-Net on the command line with weights on Zenodo; GPU advised, and 32 GB RAM advised on Linux; licence type not named on the page | Trained on 470 scans; on 123 external CBCT scans from 5 institutions, Dice 94.2 ± 7.4% and normalised surface distance 98.4 ± 3.6% ([Dot et al., 2024](https://research.vu.nl/en/publications/dentalsegmentator-robust-open-source-deep-learning-based-ct-and-c/)) |
| [TotalSegmentator](https://github.com/wasserth/TotalSegmentator) | The default task includes the skull and C1 to C7; head and neck subtasks cover nasopharynx, oropharynx, hypopharynx, soft palate, hyoid, tongue, pharyngeal constrictors and prevertebral muscles | Apache-2.0 for the default and head and neck tasks; the head and neck subtasks are listed for CT images; runs on CPU, with a 3 mm fast mode | The page does not state validation on CBCT; its teeth task, which includes jawbone and pharynx classes, is based on ToothFairy3, a CBCT dataset |
| Upper airway programs: InVesalius, ITK-SNAP, Seg3D, 3D Slicer, Dolphin 3D | Upper airway, semi-automatic | Four free programs and one commercial program | [20 CBCT scans against manual segmentation](https://pmc.ncbi.nlm.nih.gov/articles/PMC9189077): mean volume bias from −6.06 to +3.21 cm³ and surface match 78% to 90%; the authors state that volumes should not be expected to agree between programs |

Auto-segmentation would test the lab model on a paired upright CBCT and supine CT as follows:

- Segment the skull, mandible, cervical vertebrae, hyoid, tongue and pharynx on both scans with the tools above, using the same tool and settings on both, and review each result by eye. TotalSegmentator is first run on a few CBCT scans to see whether it works on them, starting with its teeth task, which is based on a CBCT dataset.
- Take the rigid motion of the head, mandible and hyoid relative to the cervical spine between the two scans from the bone segmentations, with one reference frame fixed per case.
- Repose the supine scan to the upright pose with the lab model and compare it with the upright scan: landmark error for bones, and overlap and surface distance for the tongue and pharynx.
- Report airway volume beside the repeat variation of the measure, which is 21.3% on average between two supine CTs of one person.
- Before any paired data arrive, run the tools on open CBCT volumes: the ToothFairy3 pharynx labels give an open reference for airway segmentation on CBCT.

Differences other than posture can look like model error, so each is recorded per case: head tilt, tongue position, swallowing and breathing. The authors of one [airway segmentation study](https://link.springer.com/10.1038/s41598-022-15920-1) state that inconsistent head, tongue and breathing positions cause errors in volume, and that limited soft-tissue contrast in CBCT led one tool in the study to include the epiglottis and the posterior nasal aperture in the airway volume. The field of view of each scan is checked for the hyoid and the cervical spine. The lab's CT warp is built around whole-body CT, with couch and arm removal and a correspondence to the body model, so a head and neck volume needs a code check before the first run.

## Multi-posture studies

Crash-safety, orthodontic, forensic and radiography studies image people seated or standing and rarely use the word upright. Their terms include seated, occupant, human body model, natural head position, positional or open MRI, and PA or AP. Searches in these terms found the studies below. Most are small and none states that image volumes are openly shared, but they report measured organ and surface shifts that can test a reposing model before paired upright CT is available.

Volunteer MRI studies of the torso, heart, spine and brain:

| Study | Participants, scanner and postures | Main differences | Data |
|---|---|---|---|
| [Beillas et al., 2009](https://saemobilus.sae.org/content/2009-22-0005) | 9 subjects; positional MRI; seated, standing, forward flexed and supine | Apart from supine, organ volumes and positions relative to the spine were mostly unaffected by posture. Supine moved the solid organs by up to 39 mm, the liver most, and reduced thoracic volume by up to 1300 cm³. Spleen volume ranged from 120 to 400 cm³ between subjects, and individual differences were larger than most posture effects | Abstract page only; no data statement seen |
| [Hayes et al., 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3861817/) | 6 volunteers (3 male, 3 female, sized to the 5th, 50th and 95th percentile); CT, supine MRI and upright MRI; supine and seated with a 23° seat back | Head-to-foot movement of the organ centers was significant for the liver, spleen and kidneys, tested on size-scaled data; the unscaled liver shift was 14.3 to 24.8 mm across the six volunteers. Liver surface deviations ran from 14.8 mm of compression to 20.7 mm of expansion. Rib coverage rose 7.5% for the spleen and fell 9.1% for the right kidney | No data statement. A [companion paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC3623390/) on one volunteer notes over 15,000 images and does not say whether they are shared |
| [Laing and Jaffrey, 2019](https://www.dst.defence.gov.au/sites/default/files/publications/documents/DST-Group-TR-3636.pdf), Defence Science and Technology (DST) Group report | 25 men aged 20 to 42 recruited, 23 analysed and 14 of them scanned upright; 3 T supine and 0.6 T upright MRI; supine inspiration, supine expiration, and upright with the table 5° from vertical and shallow breathing near expiration | Upright landmarks sat 29 to 50 mm lower than in supine expiration (liver 49.7, spleen 43.4, right lung base 40.1, left lung base 29.1, cardiac border 30.4, kidneys 28.7 and 30.3 mm), all significant. Against supine inspiration the differences were 16 mm or less, significant only for the inferior cardiac border (11.2 mm) and the lateral liver and spleen edges (about 9 mm) | Landmark coordinates relative to the sternal notch are tabulated as mean, SD, minimum, median and maximum for each condition. No per-participant values or repository; marked approved for public release |
| [Kondaveeti et al., Cardiovasc Eng Technol 14(1)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9699900/) | 10 healthy adults aged 22 to 66 (5 male, 5 female); upright 0.6 T and other postures 3 T MRI; supine at end inspiration (10) and end expiration (5), upright (10), left and right decubitus (8 each), prone (5) | Heart centroid to the xiphisternal junction was 9.7 ± 7.9 mm greater supine than upright. Landmarks moved 13 to 23 mm toward the feet upright and 23 to 50 mm sideways between left and right decubitus, against 7 to 20 mm and 5 to 17 mm from breathing. Posture effects were about 2 to 3 times those of normal breathing | No data statement seen |
| [Safavi et al., 2020](https://nottingham-repository.worktribe.com/OutputFile/4794584) | 20 healthy volunteers, 6 with bilateral diaphragm weakness and 5 with COPD with hyperinflation; 0.5 T open MRI; seated and supine, 10-second breath-holds at end expiration and end inspiration | In healthy volunteers the volume under the diaphragm dome was similar seated and supine at the same breath-hold state (about 1450 and 1500 mL at end inspiration, 820 and 840 mL at end expiration), and diaphragm excursion did not differ significantly with posture | No data statement seen |
| [Sato et al., 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8365515/) | 23 volunteers (11 female, 12 male) aged 21 to 38 in three groups; upright open MRI (Fonar and GE systems); seat back 20° and 25°, standing and supine, not every group in every posture | Lumbar lordosis was more pronounced standing and supine than seated, and lower thoracic kyphosis was greater standing than supine. Total thoracic kyphosis was 3.2° to 8.0° greater at a 25° seat back than at 20°, depending on cervical curvature | In the article and supplement; further inquiries to the corresponding author |
| [Forman et al., 2024](https://research.chalmers.se/publication/539882/file/539882_Fulltext.pdf) | 10 volunteers (5 male, 5 female), mean age 32; Paramed MROpen EVO open MRI; self-selected driving posture (seat back 10° to 20°) and reclined (50°) | The pelvis rotated rearward by 62 ± 14% of the seat back change. In males with substantial abdominal fat the tissue tended to overhang the pelvis, and on reclining the lap belt moved closer to the pelvis in some volunteers and farther in others (lap belt to pelvis distance change in men 2 ± 31 mm). Tissue behaviour is described in words, with no tissue thickness values | All data are stated to be in the paper |
| [Ke et al., 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12436370/) | 31 healthy volunteers aged 20 to 35 (16 male, 15 female); rotatable 1.5 T MRI; supine (0°) and upright (90°); brain | Intracranial volume was 1,407,982 mm³ supine and 1,402,849 mm³ upright (p = 0.89), and most of 109 brain regions changed by less than 5% | Not open; available from the corresponding author on reasonable request |
| [Supine to prone thoracoabdominal deformation, Biomed Sci Instrum, 2015](https://www.ncbi.nlm.nih.gov/pubmed/25996713) | 22 healthy young adults (11 male, 11 female); 3 T MRI; supine and prone | Prone against supine, the abstract reports 8.5% compression of thoraco-abdominal depth at L4/L5 (78.7 to 71.6 mm), 17.7% for the liver (134.8 to 110.4 mm) and 3.5% for the spleen (57.3 to 53.8 mm). It does not say which liver and spleen dimensions were measured, and the percentages do not equal the changes in the mean values | Abstract only; no data statement seen |

Three points bear on a reposing model:

- Supine is the outlier. Beillas et al. found similar organ positions relative to the spine in seated, standing and forward-flexed postures, so one upright organ configuration may serve for sitting and standing. Spinal curvature does differ between standing and seated (Sato et al.), and the pelvis rotates by about 62% of a seat back change (Forman et al.).
- Breathing and posture overlap. In the DST data, upright subjects breathing near expiration had inferior organ landmarks 29 to 50 mm below those of supine expiration but within 16 mm of supine inspiration, so the breathing state of the supine CT sets how large the apparent posture shift is.
- People differ as much as posture does. Spleen volume ranged from 120 to 400 cm³ among nine subjects, and the standard deviation of the heart shift (7.9 mm) is close to its mean (9.7 mm).

The brain is the exception: intracranial volume did not differ significantly between supine and upright in 31 volunteers. An [ISMRM 2025 abstract](https://archive.ismrm.org/2025/3342.html) by Sobhan et al. describes a proof-of-concept study of torso organ position on an upright 0.5 T open MRI, supine and standing, by posture, breathing and body size; the page gives no sample size or results. The same group has a 2026 ISMRM abstract on posture-induced changes in torso organ boundaries on an open 0.5 T MRI; its full text is not yet public.

Studies of the face:

| Study | Participants, device and postures | Main differences | Data |
|---|---|---|---|
| [Bulut et al., 2017](https://researchonline.ljmu.ac.uk/id/eprint/7165/) | 44 volunteers aged 22 to 49 with normal BMI; laser 3D scanner (Fastscan Cobra); upright and supine | 82.4% to 86.7% of the facial surface was within ±2 mm between postures. Supine was more prominent over the cheek (about 3 to 7 mm, up to about 10 mm toward the masseter) and less prominent at the nasolabial region and jowl (about 3 to 5 mm) | No data statement seen |
| [Hoogeveen et al., 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3667521/) | 90 adults (46 male, 44 female); profile photographs; standing in natural head position and supine on a scanner table | 9 of 12 soft-tissue measures changed significantly. The lower face–throat angle was 5.35° smaller supine (SD 5.59), the largest change, and the other changes were judged clinically irrelevant. Age, sex and BMI had no relevant effect | No data statement seen |

Public CT with a chest radiograph of the same patient. TCIA lists 157 collections, 18 of which hold both CT and CR or DX. Counts for 13 of them are from series lists retrieved for this review; the MIDI-B sets and Pseudo-PHI-DICOM-Data were not counted, and six collections with three patients or fewer are omitted. Licences are those listed by TCIA:

| Collection | Patients with CT and chest radiograph | Radiograph labels | Licence |
|---|---|---|---|
| [LIDC-IDRI](https://www.cancerimagingarchive.net/collection/lidc-idri/) | 290, all within 7 days of the CT | 148 labelled PA and lateral or 2 view; 142 without a label | CC BY 3.0 |
| [COVID-19-NY-SBU](https://www.cancerimagingarchive.net/collection/covid-19-ny-sbu/) | 439, of whom 419 within 7 days | 13,595 of 13,648 radiograph series labelled AP, mostly portable; 44 PA | CC BY 4.0 |
| [COVID-19-AR](https://doi.org/10.7937/tcia.2020.py71-5978) | 22, of whom 19 within 7 days | 224 of 262 radiograph series from AP portable studies | CC BY 4.0 |
| ACRIN-NSCLC-FDG-PET | 10, of whom 9 within 7 days | PA and lateral, a few AP | CC BY 3.0 |
| TCGA-BLCA | 9, of whom 7 within 7 days | 2 view, PA and lateral | CC BY 3.0 |
| VAREPOP-APOLLO | 6, of whom 4 within 7 days | Mostly AP, a few PA | CC BY 4.0 |
| RIDER Pilot | 5, all within 7 days | PA and lateral | CC BY 4.0 |

Posture is not recorded in these files. In 28 LIDC-IDRI radiographs from 14 patients, the view position field is empty in every file, and all 14 CT scans have a supine patient position, head first or feet first. The source-to-detector distance is 1800 mm in 26 of the 28 radiographs, and the 11 with a study description say PA and lateral, which suggests erect films, but this is an inference. One series description in the sample names a posture: "W Chest Pa Sitting". The COVID-19 collections are mostly bedside AP films. The CT and the radiograph are taken at different times and may differ in arm position and breath-hold, so a comparison uses ratios such as diaphragm height over lung height, not millimetres. Acute abdominal series pair a supine and an upright film of one patient in a single study; TCIA has three such patients, two in COVID-19-AR and one in VAREPOP-APOLLO, and a search of an in-house archive is a route to more same-visit pairs.

Seven questions, each with the data available and a first test. Each first test needs no new scans, except the last, which needs volunteers.

| Question | Data | First test |
|---|---|---|
| Which tissues follow the skeleton, and which need a term of their own? | DST landmark tables for 23 men; Beillas (organs in the spinal frame); Kondaveeti (heart); Ke (brain) | Segment the organs on public supine CT with TotalSegmentator, take the DST landmarks relative to the sternal notch (inferior liver, spleen, lung base, cardiac border and kidney poles), repose to an upright pose, and compare the predicted shifts with the DST upright means. The residual per landmark ranks the tissues that need more than the skeleton |
| Do sitting and standing give the same organ positions? | Beillas (seated, standing, forward flexed); Sato (spine, standing and seated); Forman (pelvis) | Repose one CT to a standing pose and to a seated pose. Organ positions relative to the spine should differ little, as Beillas et al. report, while the spine and pelvis differ as Sato et al. and Forman et al. report |
| How much of the upright shift is breathing? | DST (supine inspiration, supine expiration, upright near expiration); Kondaveeti; Safavi | Repose the end-inspiration and end-expiration phases of a 4D CT to the same upright pose and compare both with the DST upright landmarks. The difference between the two results is the breathing contribution the model has to account for |
| Does tissue move the same distance for gravity in any direction? | Kondaveeti (10 adults, with subsets in the decubitus and prone postures); Sato and Forman (seat back angles 10° to 50°); Ke (rotatable MRI) | Ask the authors of Kondaveeti et al. for per-subject landmark coordinates. If the response is linear and the same in every direction, the 23 to 50 mm shift between left and right decubitus is two shifts of about 12 to 25 mm, close to the 13 to 23 mm head-to-foot shift upright. Dependence on angle needs a tilt series on a rotatable MRI |
| Do standing radiographs agree with a reposed CT? | LIDC-IDRI (290 patients with CT and a chest radiograph within 7 days); three TCIA patients with supine and upright abdominal radiographs | Project the supine CT and the reposed CT to a frontal radiograph and compare diaphragm height, lung height and heart width, as ratios, with the patient's own radiograph. The result also shows whether the radiographs behave as erect films |
| Does lung density change with posture, as well as lung shape? | Prisk et al. (6 subjects): lung density fell with height in both supine and prone MRI, about 0.03 to 0.04 g/cm³ per cm; public supine chest CT | Measure the front-to-back density gradient of the lungs on public supine CT, converting HU to density, and compare it with the MRI value. A model that moves voxels but not density keeps the supine gradient in the reposed image, and dose and proton range calculations depend on lung density |
| How much does the face and neck surface change, and can a camera see it? | Bulut (44 volunteers, 3D laser scan); Hoogeveen (90 adults, photographs) | Scan a small group of volunteers upright and supine with the lab's time-of-flight camera and compare the cheek, masseter, nasolabial and chin-throat regions with the published deviations (cheek 3 to 7 mm more prominent supine, lower face–throat angle 5.35° smaller supine) |

## Weight-bearing CT

Weight-bearing CT images the legs, pelvis and spine with the patient standing and is in orthopedic use. Paired comparisons with supine CT are published for the knee, the hip and the pelvis. No open standing CT volume paired with a supine CT was found. Open data are limited to ankle bone models with one sample scan and to hip datasets that pair CT with measured standing poses.

| System | Coverage | Positions | Status |
|---|---|---|---|
| CurveBeam pedCAT | Both feet and ankles | Standing | Introduced in 2012 ([Imaging Technology News, 2018](https://www.itnonline.com/node/83919)) |
| CurveBeam LineUP | Both legs from below the heel to above the knee; hand, wrist and elbow with accessories | Standing | FDA 510(k) clearance announced May 2018 ([Imaging Technology News](https://www.itnonline.com/node/83919)) |
| CurveBeam HiRise | Pelvis and extremities, from the feet to the pelvis by vertical gantry travel; large field of view 20 cm high by 40 cm across | Standing on a platform with handlebars; seated in a transporter chair for non-weight-bearing scans | FDA decision November 2020 on bench testing only ([FDA summary](https://fda.innolitics.com/device/K203187)); investigational installs at the University of Iowa and Tennessee Orthopaedic Clinics before clearance ([AuntMinnie](https://www.auntminnie.com/clinical-news/ct/article/15627275/fda-clears-curvebeams-weight-bearing-ct)) |
| Planmed XFI | FDA indications: spine, upper extremities and lower extremities including the hip; scan volumes 5 × 5 to 44 × 21 cm; 85 cm opening; described by the manufacturer as full-body | [Standing, seated and supine per the manufacturer](https://news.cision.com/planmeca-oy/r/fda-clearance-for-the-planmed-xfi--full-body-weight-bearing-ct-scanner,c4243925); vertical wall-mounted or horizontal floor-mounted | FDA decision 26 September 2025 ([FDA summary](https://fda.innolitics.com/device/K250318)); University of Kansas Medical Center since October 2023; ORA Orthopedics in Bettendorf, Iowa, announced as the first U.S. clinical provider in May 2026 ([Becker's Spine](https://www.beckersspine.com/uncategorized/ora-orthopedics-first-in-us-to-add-weight-bearing-ct-scanner/)) |

| Source | Imaging and posture | Same-subject data | Access stated |
|---|---|---|---|
| [Hirschmann et al., 2015](https://doc.rero.ch/record/332899/files/330_2015_Article_3756.pdf) | Knee; supine on a Philips Brilliance 64 CT and standing on a Planmed Verity extremity cone-beam CT, same day | 26 patients | Not stated |
| [Kaneda et al., 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC8925230/) | Entire leg; supine on a conventional CT and standing on a 320-row upright CT | 45 knees in 25 patients with knee osteoarthritis | From the corresponding author on reasonable request |
| [Rivas et al., 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC10985972) | Hip; standing on a CurveBeam HiRise weight-bearing CT, and clinical non-weight-bearing CT from medical records | 10 patients with hip dysplasia, 11 hips | Not stated |
| [Rivas et al., 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12318925/) | Hip; standing on a CurveBeam HiRise weight-bearing CT, in neutral stance and with the hip in maximal external rotation | Clinical non-weight-bearing CT for the 10 patients with hip dysplasia; the 10 controls have standing scans only | Raw data from the corresponding author on reasonable request |
| [Lim et al., preprint](https://www.researchsquare.com/article/rs-10583642/v1) | Pelvis and sacroiliac joints; standing weight-bearing CT and supine CT; scanners not stated | 50 patients | Not public; from the corresponding author on reasonable request with IRB permission |

In the knee study the tibial tuberosity to trochlear groove distance was about 13.8 mm supine and 10.5 mm standing, femorotibial rotation shifted from external to slight internal, and medial joint space width decreased. In the pelvis preprint, pelvic tilt was about 11.5° supine and 27.5° standing, and sacroiliac joint space width fell from 3.34 to 2.01 mm on the right and from 3.11 to 1.89 mm on the left.

The XFI indications cover the spine and extremities and the fields of view are limited, so none of these systems is indicated for organs of the chest or abdomen. The University of Kansas Medical Center, listed in the upright CT table, scans feet, ankles, knees and hips on its XFI and [names the brain, liver, lungs or gastrointestinal system as possible future uses](https://www.kumc.edu/about/news/news-archive/standing-ct-scanner.html).

Open data on standing posture cover the ankle and the hip, and none holds a standing volume paired with a supine volume.

| Dataset | Content | Posture data | Access |
|---|---|---|---|
| [Lenz et al., 2021](https://github.com/Lenz-Lab/TalocruralShapeModeling) | Tibia, fibula and talus surface meshes (.ply), joint-analysis code and one sample weight-bearing CT scan (.dicom); the paper reports 27 asymptomatic participants scanned on a Planmed Verity | Standing only; no supine scan | Open download from [Zenodo](https://zenodo.org/records/4274217) and GitHub; CC0 on the GitHub page |
| [University of Utah HIVE, 2026](https://hive.utah.edu/records/makj2-87f78) | 32 participants in three groups; hip and knee volumes (CT, sCT and VIBE MRI; .nii.gz), bone meshes of the proximal femur, hemipelvis and distal femur, landmarks, and femur and pelvis shape models; posture of the volumes not stated | Static standing transforms for each participant from biplane videoradiography; pelvic incidence and sacral slope from supine MRI | Open download, 5.0 GB; CC BY |
| [Atkins et al., 2025](https://hive.utah.edu/records/cftes-sc590) | 18 participants, patients with cam femoroacetabular impingement and controls; supine hip and knee CT and surface meshes of the proximal femur and hemipelvis | Dual fluoroscopy transforms for static standing and for walking, pivots and other hip tasks | Open download, 3.2 GB; the record page states CC BY 3.0 and the README states CC BY NC, so non-commercial use is the safe reading |
| [Anderson et al., 2026](https://hive.utah.edu/concern/datasets/bv73c051k) | Ankle and subtalar clinical CT (.nii) and surface meshes (.k, .stl) of the tibia, talus and calcaneus after tibiotalar arthrodesis; number of participants not stated | Rigid body transforms from dual fluoroscopy of the subtalar joint; postures and activities not stated | Open download, 8.7 GB; CC BY 3.0 |

Weight-bearing CT can test the skeleton part of the model alone. The open Utah datasets pair CT with measured standing poses of the pelvis and femur, which allows a check of the skeleton step for the pelvis and hip from open downloads; they hold no standing image volume and no soft tissue. Standing volumes paired with supine CT are held by the authors of the studies listed above and by orthopedic practices with both scans.

## Upright proton therapy

Upright proton treatment is delivered at several centers with a chair or a rotating platform and a fixed beam. Stanford treated the first patient with Leo Cancer Care's Marie on 4 June 2026. None of the sources states that patient images are shared for research, and the 2026 review names data sharing and the lack of upright patient data as significant obstacles.

| Center | System | Upright imaging | Patients and status | Data statement |
|---|---|---|---|---|
| [Stanford Medicine](https://leocancercare.com/news-and-events/press-release/leo-cancer-cares-marie-solution-enables-worlds-first-clinical-upright-proton-therapy-treatment-at-stanford-medicine/) | Leo Cancer Care Marie with a Mevion S250-FIT; the patient rotates relative to a fixed beam | Integrated upright CT | First treatment 4 June 2026, a child | Not stated |
| [P-Cure, Shilat, Israel](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2024.1417393/full) | Compact synchrotron with a six-axis robotic arm and a chair from nearly horizontal to almost vertical | Vertical CT on a Philips Brilliance Big Bore platform angled 20° from vertical, and orthogonal 2D X-ray | First patients March 2023; commissioning with phantoms | Raw data offered on request; patient data not specified |
| [A. Tsyb Medical Radiological Research Center, Obninsk, Russia](https://pmc.ncbi.nlm.nih.gov/articles/PMC11263508/) | Protom Prometheus synchrotron with a fixed scanning beam and a rotating chair | Cone-beam CT for positioning | 51 skull-base patients, 2016 to 2023 | Raw data offered by the authors; images not specified |
| [Shanghai Proton and Heavy Ion Center](https://discovery.ucl.ac.uk/id/eprint/10231246/7/Jolly_Enabling%20gantry-less%20radiotherapy%20through%20upright%20patient%20positioning_VoR.pdf) | In-house 6D chair with a fixed supine couch, protons and carbon ions | No upright imaging currently | 28 head and neck patients | Not stated |
| [Dana-Farber Cancer Institute](https://leocancercare.com/news-and-events/press-release/leo-cancer-care-raises-65m-series-d-to-scale-its-integrated-upright-cancer-care-platform/) | Leo Cancer Care system | Not stated | Adopting; installation status not stated | Not stated |

UW Health, McLaren and Centre Léon Bérard are in the upright CT table. The 2026 review proposes international multi-institutional registries for sharing data. The Proton Collaborative Group registry that holds the Northwestern pairs is a multi-institutional registry of this kind.

## Prior work

Prior work covers parts of reposing. None of the sources opened validates a model-reposed full CT against the same subject's real upright CT.

| Work | What it does | Limits for this study |
|---|---|---|
| [Liu et al., AAPM 2021 abstract](https://w4.aapm.org/meetings/2021AM/programInfo/programAbs.php?aid=58775) | Deforms supine volunteer lung MRI toward upright anatomy using deformable registration between supine and seated scans; lung-volume Dice 0.86 for generated upright images, 0.90 for a repeated upright scan, 0.76 for the supine images | Evaluated on lung volumes only; MRI; reported as an abstract |
| [Schreuder et al.](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10402665/)[, 2023](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10402665/) | Proposes synthetic MRI and synthetic CT steps that bring a supine MRI into the geometry of an upright CT | Leo Cancer Care authors; no quantitative validation |
| [Martire et al., 2024](https://arxiv.org/abs/2406.04883) | Plastimatch registration between upright and supine 4DCT in six patients; propagated lung contours reach Dice 0.95 | Region limited to rib cage and lungs; arm position, adipose sagging, organ shift and spine curvature named as key registration challenges; no landmark error |
| [Teske et al., 2017](https://link.springer.com/chapter/10.1007/978-3-662-54345-0_58) and [Bauer et al., 2023](https://publikationen.bibliothek.kit.edu/1000158461/150693987) | Articulated skeleton with chainmail soft tissue for head and neck posture; median target registration error 1.4 ± 0.3 mm in three patients (Bauer) | Fraction-to-fraction posture change, not upright |
| [Zhang, Zhao and Unberath, 2026](https://arxiv.org/abs/2607.02156) | Fits SMPL to a supine CT and moves skeleton and organs as coarse rigid segments | Three subjects; no comparison with a real scan in another pose; gravity and sliding not modeled |
| [OSSO](https://arxiv.org/abs/2204.10129), [BOSS](https://arxiv.org/abs/2303.04923), [Depth to Anatomy](https://arxiv.org/abs/2601.18260) | OSSO estimates the skeleton from the body surface; BOSS is a skin, organ and bone shape model learned from CT; Depth to Anatomy predicts 41 structures from one depth image, trained on 10,020 whole-body MRI scans | No comparison with upright CT found |
| Finite-element gravity models: [lung](https://pmc.ncbi.nlm.nih.gov/articles/PMC2755995), [breast](https://arxiv.org/abs/1811.10221) | Lung model compared with supine CT density and with published prone density trends; breast model compared with MRI in three positions, Hausdorff distance 2.17 mm prone, 1.72 mm supine, 5.90 mm supine tilted | Single organs; larger error at the tilted position |
| [TransVert](https://arxiv.org/abs/2007.06612) | Synthesizes an upright 3D spine from CT vertebral shape and upright curvature from radiographs | Spine only |

## Study plan

The study compares a supine CT reposed to the upright pose by the lab model with the same subject's real upright CT, region by region. Upright planning currently relies on a [dedicated upright CT](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10402665/), so a reposed supine CT could be a starting point for upright planning if it matches closely enough.

### Question

How closely does a reposed supine CT match the same subject's real upright CT, and which regions need more than skeleton motion to match?

### Proof of principle

Tiers 0 to 3 run on public data and published values while the data requests are pending, and Tier 4 uses volunteers at a partner site. Each tier tests one part of the method, and results are reported per case with no pass or fail threshold.

| Tier | Data | What it tests | What is reported |
|---|---|---|---|
| 0 | Public supine CT with a simulated pose change | The pipeline end to end: pose input, skeleton motion, soft-tissue response and resampling | Landmark error against the simulated target |
| 1 | TCIA CT Colonography supine and prone pairs | Soft-tissue response to reversed gravity; skeleton articulation is not tested | Landmark error, Dice and HD95 of organs |
| 2 | Published supine-to-upright group changes | Whether predicted changes in lung volume, organ position and pelvic angles fall within the published ranges | Predicted change beside the published range, per quantity |
| 3 | Open-access figure pairs and public video | A visual check at matched slices, and the pose step on a real upright person | Overlays for one patient; an illustration, not validation |
| 4 | Volunteers without radiation: supine and upright MRI, camera and surface scans | A real upright reference for the pelvis or lumbar spine | As in Tier 1 |

Published changes from supine to upright for Tier 2 differ in arm position, breathing state and population, so the values give a range, not one target. Open Utah datasets give a measured standing pose of the pelvis and femur for individual participants who have CT, which can serve as a per-subject reference for pelvic angles.

| Quantity | Published change | Source |
|---|---|---|
| Lung volume at deep inspiration | +10.9% in 32 volunteers, arms down in both positions | [Keio 32-volunteer lung study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7490509) |
| Lung volume at inspiration | +9.2% in 100 volunteers, arms raised supine and down standing | [Keio 100-volunteer lung study](https://pmc.ncbi.nlm.nih.gov/articles/PMC7530723) |
| Lung volume, 4DCT | Left lung +17% and right lung +9.9% in up to 18 patients | [Marano et al., 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10691637/) |
| Lung volume, 4DCT averages | Median +20.6%, range −8.9% to +42.8%, in 8 patients | [Summerfield et al., 2026](https://arxiv.org/abs/2609.36449) |
| Heart position | Distance from the top of the sternum to the bottom of the heart +2.6%, about 4 mm | [Marano et al., 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10691637/) |
| Pelvic organs | Inferior shift of prostate 2.8 mm, rectum 2.9 mm, bladder 3.7 mm and bowel 25.2 mm in 51 volunteers | [Oguma et al., 2025](https://pubmed.ncbi.nlm.nih.gov/40316211/), abstract text only |
| Pelvic tilt | 19.2° to 30.7° in 24 women, supine CT-derived radiographs against standing EOS | [Hasegawa et al., 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6284293/) |
| Pelvic tilt | 11.5° to 27.5° in 50 patients, supine CT against standing weight-bearing CT | [Lim et al., preprint](https://www.researchsquare.com/article/rs-10583642/v1) |
| Pelvic tilt | 14.0° to 20.6° in 110 patients, mostly scout CT against standing radiographs | [Standing versus supine pelvic incidence study](https://pmc.ncbi.nlm.nih.gov/articles/PMC12084752/) |
| L1–S1 lordosis | 33.1° to 21.8° in 24 women | [Hasegawa et al., 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6284293/) |

Tier 3 cannot rebuild one patient as a paired volume. A figure gives a few two-dimensional slices: Figure 2 of [Martire et al., 2026](https://pmc.ncbi.nlm.nih.gov/articles/PMC12957711) shows coronal, sagittal and axial slices of one patient in both postures. Video gives pose without anatomy. Together they support a visual check at matched slices and a test of the pose step on a real upright person. Each figure's license is checked before reuse: [Marano et al., 2023](https://pmc.ncbi.nlm.nih.gov/articles/PMC10691637/) is CC BY 4.0, and the PMC page of Martire et al., 2026 states no license.

Tier 4 needs a partner site and its approval. It gives a real upright reference for the pelvis or lumbar spine, as in the upright MRI studies above.

### Data

- Paired supine and upright CT of the same subjects: patient 4DCT through the registry or Northwestern, volunteer CT through Keio, or new pairs from Leo Cancer Care sites. The number of pairs is what the holder can release.
- Public prone and supine CT (CT Colonography) to build and test the pipeline before upright data arrive.
- Open CT with measured standing poses of the pelvis and femur from the University of Utah, as a per-subject check of the skeleton step for the pelvis and hip.
- Standing radiographs paired with CT of the same subjects, as an optional 2D upright reference: authors of published series state that data are available on reasonable request, and the public TCIA COVID-19-AR collection lists chest CT and X-ray with posture not stated.
- The upright skin surface and pose, taken from the upright CT first and from camera capture at the scan session if a partner allows it.

### Methods

- Segment skeleton, lungs, skin and organs on both CTs and review the upright segmentations by eye. TotalSegmentator lung contours agreed with manual contours on upright CT (Dice 0.96) in [one study](https://arxiv.org/abs/2406.04883), and a supine-trained cardiac model scored lower on upright CT in [another](https://arxiv.org/abs/2609.36449).
- Build the reference from landmark pairs between the real supine and real upright CT: bony landmarks, and lung vessel bifurcations generated as in [Criscuolo et al.](https://pubmed.ncbi.nlm.nih.gov/38478966/), with manual review of the matches. Registration between the real scans is kept as a comparator, because arm position, adipose sagging, organ shift and spine curvature are named as key registration challenges in the [six-patient study](https://arxiv.org/abs/2406.04883).
- Repose each supine CT to the upright pose with the lab's skeleton and soft-tissue model: the skeleton is articulated to the upright pose and soft tissue follows. The pose comes from the upright CT first and from the camera pipeline (time-of-flight camera and body-mesh fit) second, which separates model error from pose estimation error.
- Run the methods in the table on the same cases.

| Method | What it uses | Purpose |
|---|---|---|
| Spine-aligned rigid | Supine CT shifted to match the upright spine | Baseline |
| Skeleton-driven | Articulated skeleton with soft-tissue propagation | Lab model |
| Skeleton-driven with organ terms | Lab model plus lung expansion and abdominal organ shift terms | Tests whether skeleton motion is enough |
| Population field | Mean deformation from other subjects' real supine-to-upright registrations, leave one out | Comparator that needs no pose input |

### Evaluation

- Landmark error by region: skeleton, lung, diaphragm, abdominal organs and skin.
- Overlap and surface distance between reposed and real upright structures: lungs, heart, liver, kidneys, bones and skin.
- Lung volume change, predicted and observed.
- Per-case values with median and spread for each method and region. No pass or fail threshold is set in advance, and results are read against the setup margins in use.
- Optional: where a same-subject standing radiograph exists, compare it with a digitally reconstructed radiograph of the reposed CT for spine curvature and the outlines of the lungs and diaphragm.
- Optional: recalculate a clinical plan on the reposed and the real upright CT and compare dose.

### Differences between scans

Differences between paired scans other than posture can look like model error, so each is recorded per case.

- Arm position: raised supine and at the side upright in the cardiac study; down in both positions in the Keio 32-volunteer lung study and the Keio shoulder study, and raised supine and down standing in the Keio 100-volunteer lung study.
- Breathing state: deep inspiration breath-hold in the Keio 32-volunteer lung study and inspiration and expiration breath-holds in the Keio 100-volunteer lung study; 4DCT average or phase images at Northwestern.
- Scanner, slice spacing and posture: at Northwestern, different scanners, 2.5 mm supine and 3 mm upright slice spacing in the six-patient study, and a backrest 20° from vertical; at Keio, Canon scanners in both positions, standing posture and 0.5 mm slices in the 32-volunteer lung study.
- Lung volume change: [+10.9% in](https://pmc.ncbi.nlm.nih.gov/articles/PMC7490509)[32](https://pmc.ncbi.nlm.nih.gov/articles/PMC7490509)[Keio volunteers](https://pmc.ncbi.nlm.nih.gov/articles/PMC7490509) at deep inspiration, [+9.2% in 100 Keio volunteers](https://pmc.ncbi.nlm.nih.gov/articles/PMC7530723) at inspiration with arms raised supine, left lung +17% and right lung +9.9% in [up to 18 proton patients](https://pmc.ncbi.nlm.nih.gov/articles/PMC10691637/) with 4DCT, and a median +20.6% (range −8.9% to +42.8%) in [eight thoracic patients](https://arxiv.org/abs/2609.36449) with 4DCT averages. The organ-term method needs a subject-specific input such as breathing state.
- Standing radiograph comparison: projection geometry and magnification, the time between radiograph and CT, breathing state and arm position.

### Approvals

- Retrospective analysis of de-identified paired CT: IRB determination at Jefferson and a data use agreement with each holder.
- Prospective volunteer scanning at a partner runs under that partner's approval.

### Sequence

- Send data requests to the holders. This step sets the timeline.
- Build the pipeline and run proof of principle Tiers 0 to 3 on public data and published values while the requests are pending.
- Run the baseline and the lab model on the first upright pairs received, with a development and test split if enough pairs arrive and leave-one-out otherwise.
- Add the organ-term method and the camera input, then analyze by region.

## Open decisions

These choices set the scope and the data route.

- Anatomical site: thorax, where paired data exist at Northwestern and Keio; pelvis; or head and neck, where posture and neck flexion are already a lab interest and Northwestern lists certain head and neck cancers among its initial vertical CT candidates. No paired upright and supine head and neck CT was found in the sources opened; upright CBCT with supine CT is published for the airway, listed under Dental and head CBCT.
- Data holders: which of Northwestern, Keio, the Leo Cancer Care sites and the University of Kansas Medical Center to approach first, and whether Jefferson has access to any upright CT.
- Camera input: whether to capture time-of-flight camera data at the upright scan session, which needs the partner's approval, or to use the skin surface of the upright CT only.
- Endpoint scope: geometry only, or geometry plus a dose comparison.
- Prospective volunteers: whether to propose new paired scans at a partner site either as the volunteer tier of the proof of principle or if retrospective pairs are too few.
- Standing radiographs: whether to add the 2D comparison, using pairs from Jefferson records if they can be obtained or from the authors of a published series.
- Proof of principle: which tiers to run before data arrive.
- Upright MRI: whether to approach a research upright MRI site or a local commercial center for paired volunteer scans, and whether low-field MRI is acceptable in place of CT for the first test.
- Weight-bearing CT: whether to request supine and weight-bearing CT pairs of the legs and pelvis from an orthopedic practice to test the skeleton part of the model alone.
- Dental and head CBCT: whether to ask the authors of the paired airway studies for images, since none states that data are shared, and whether to run the segmentation check on open CBCT sets first.
- Multi-posture studies: whether to run the landmark test against the DST tables and the radiograph check on LIDC-IDRI before any data request is answered, and whether to ask the authors of the heart and organ studies for per-subject coordinates.
- Open standing-pose data: whether to download the Utah datasets as a per-subject check of pelvic and femoral pose, and whether to ask the authors of the hip and knee weight-bearing studies for paired volumes.

## Sources

### Upright CT data

- [Northwestern Medicine Proton Center, news](https://protoncenter.nm.org/whats-new)
- [Marano et al., 2023, Relative thoracic changes from supine to upright patient position: A proton collaborative group study](https://pmc.ncbi.nlm.nih.gov/articles/PMC10691637/)
- [Martire et al., 2024, Upright to supine image registration and contour propagation for thoracic patients](https://arxiv.org/abs/2406.04883)
- [Summerfield et al., 2026, Quantifying the Impact of Upright Patient Positioning on Cardiac Substructures Using Deep Learning](https://arxiv.org/abs/2609.36449)
- [Jinzaki et al., 2025, upright multidetector CT with 320-row gantry at Keio](https://pmc.ncbi.nlm.nih.gov/articles/PMC12659745/)
- [Keio, 2020, lung and lobe volumes supine and standing in 32 volunteers](https://pmc.ncbi.nlm.nih.gov/articles/PMC7490509)
- [Keio, 2020, shoulder girdle alignment in 100 volunteers](https://doi.org/10.1186/s13018-020-01934-w)
- [Keio, 2024, venous study](https://link.springer.com/article/10.1007/s00234-024-03357-4)
- [Leo Cancer Care, UW Health](https://leocancercare.com/news-and-events/press-release/first-of-its-kind-proton-therapy-upright-solution-moves-forward-at-uw-health/)
- [Yan et al., 2025, Characterizing the Reliability of a Novel Upright CT for Proton Therapy](https://arxiv.org/abs/2511.02090)
- [Slagowski et al., 2026, Technical assessment of a novel vertical CT system for upright radiotherapy simulation and treatment planning](https://pmc.ncbi.nlm.nih.gov/articles/PMC12904084/)
- [Leo Cancer Care, McLaren Proton Therapy Center](https://leocancercare.com/news-and-events/case-study/mclaren-proton-therapy-center-flint-michigan/)
- [Leo Cancer Care, Centre Léon Bérard](https://leocancercare.com/news-and-events/news/leo-cancer-care-and-centre-leon-berard-mark-europes-first-clinical-installation-of-the-marie-upright-radiotherapy-system/)
- [University of Kansas Medical Center, 2024, Rare full-body weight-bearing CT scanner to advance research](https://www.kumc.edu/about/news/news-archive/standing-ct-scanner.html)
- [Keio, 2020, Comparison of inspiratory and expiratory lung and lobe volumes among supine, standing, and sitting positions using conventional and upright CT](https://pmc.ncbi.nlm.nih.gov/articles/PMC7530723)
- [Canon Medical Systems Canada, 2026, Canon's Multi-position CT System debuts in Canada](https://www.newswire.ca/news-releases/canon-s-multi-position-ct-system-debuts-in-canada-853937264.html)

### Proxy data

- [TCIA, CT Colonography (ACRIN 6664)](https://wiki.cancerimagingarchive.net/x/cwBdC)
- [ACRIN 6664 trial report](https://pmc.ncbi.nlm.nih.gov/articles/PMC2654614)

### Other imaging

- [UK Biobank, 2015, Imaging modality DXA](https://biobank.ctsu.ox.ac.uk/ukb/ukb/docs/DXA_explan_doc.pdf)
- [OSSO project, dataset page](https://osso.is.tue.mpg.de/Dataset.html)
- [Aziz et al., 2025, Motion study on upright patient positioning in walk-through PET: evaluation in a clinical setting](https://orbi.uliege.be/handle/2268/341107)
- [Yu et al., 2026, Accurate automated 3D lumbar spine reconstruction from biplanar X-rays using multi-task deep learning and anatomy-aware optimization](https://pmc.ncbi.nlm.nih.gov/articles/PMC13389557/)
- [Sevin et al., 2025, Comparison of Radiography with Computed Tomography and Magnetic Resonance Imaging in the Measurement of Cervical Lordosis](https://www.mdpi.com/1648-9144/61/9/1654)
- [TCIA, Data from Chest Imaging with Clinical and Genomic Correlates Representing a Rural COVID-19 Positive Population (COVID-19-AR)](https://wiki.cancerimagingarchive.net/x/JZQvB)
- [Li et al., 2025, Equivalence assessment of weight bearing cone beam CT and multidetector CT through 3D Knee bone modelling](https://www.nature.com/articles/s41598-025-06626-1)
- [Melhem et al., 2016, EOS biplanar X-ray imaging: concept, developments, benefits, and limitations](https://pmc.ncbi.nlm.nih.gov/articles/PMC4763151)
- [Hasegawa et al., 2018, Difference in whole spinal alignment between supine and standing positions in patients with adult spinal deformity using a new comparison method with slot-scanning three-dimensional X-ray imager and computed tomography through digital reconstructed radiography](https://pmc.ncbi.nlm.nih.gov/articles/PMC6284293/)
- [NIAMS, Osteoarthritis Initiative](https://www.niams.nih.gov/grants-funding/funded-research/osteoarthritis-initiative)
- [AgingResearchBiobank, 2024, MOST Images Available](https://agingresearchbiobank.nia.nih.gov/news/23)
- [AgingResearchBiobank, MOST study details](https://agingresearchbiobank.nia.nih.gov/studies/most/details)
- [NDA, Osteoarthritis Initiative examination measures](https://nda.nih.gov/static/docs/ExamMeasures.pdf)
- [MOST, 2023, Knee and Full Limb Radiography manual of procedures](https://agingresearchbiobank.nia.nih.gov/studies/most/documents/download/Manual_of_Procedures/Cycle%203%20MOST%20Operations%20Manuals/3J_Knee&FullLimbRadiography_v1.0pMarch2023.pdf/)
- [Segal et al., 2015, Diagnostic Performance of 3D Standing CT Imaging For Detection of Knee Osteoarthritis Features](https://pmc.ncbi.nlm.nih.gov/articles/PMC4818011)

### Upright MRI, CBCT and surface imaging

- [Schreuder et al., 2023, Anatomical changes in the male pelvis between the supine and upright positions: A feasibility study for prostate treatments in the upright position](https://pmc.ncbi.nlm.nih.gov/articles/PMC10647982)
- [Weber et al., 2019, Effects of Standing on Lumbar Spine Alignment and Intervertebral Disc Geometry in Young, Healthy Individuals Determined by Positional Magnetic Resonance Imaging](https://pmc.ncbi.nlm.nih.gov/articles/PMC6613826)
- [Vegeas et al., 2026, Quantitative MRI-Based Characterization of Gravity-Induced Pelvic Soft-Tissue Deformation for Effective Upright Radiotherapy](https://online.flippingbook.com/view/700996046/553/)
- [UBC Shared Platform for Upright Open MRI Research, services](https://uprightopenmri.ubc.ca/our-services)
- [Trnkova et al., 2026, Enabling gantry-less radiotherapy through upright patient positioning: Current consensus and future direction](https://discovery.ucl.ac.uk/id/eprint/10231246/7/Jolly_Enabling%20gantry-less%20radiotherapy%20through%20upright%20patient%20positioning_VoR.pdf)
- [Hegarty et al., 2022, Please Place Your Seat in the Full Upright Position: A Technical Framework for Landing Upright Radiation Therapy in the 21st Century](https://pmc.ncbi.nlm.nih.gov/articles/PMC8929673)
- [Tong et al., 2020, Structured-light surface scanning system to evaluate breast morphology in standing and supine positions](https://pmc.ncbi.nlm.nih.gov/articles/PMC7445296)
- [Advanced Diagnostics Upright MRI, directory listing](https://expectedhealthcare.com/place/imaging-clinic/pa/philadelphia/advanced-diagnostics-upright-mri/)
- [Shaikh et al., 2021, Synchronous imaging of pelvic geometry and muscle morphometry: a pilot study of pelvic retroversion using upright MRI](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8505414/)
- [Ke et al., 2025, Assessing the impact of posture on brain volume in healthy subjects with a rotatable cryogen-free 1.5T superconducting MRI](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12436370/)
- [Leo Cancer Care, whitepaper announcement on anatomical variations between supine and upright positions](https://leocancercare.com/news-and-events/news/leo-cancer-care-releases-landmark-whitepaper-anatomical-variations-between-supine-and-upright-positions-across-multiple-body-regions/)

### Dental and head CBCT

- [Cone beam computed tomography in dentomaxillofacial radiology: a two-decade overview, Dentomaxillofacial Radiology, 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7719864)
- [ToothFairy3, CBCT dataset with 77 classes](https://ditto.ing.unimore.it/toothfairy3)
- [Bolelli et al., 2025, Segmenting Maxillofacial Structures in CBCT Volumes](https://openaccess.thecvf.com/content/CVPR2025/papers/Bolelli_Segmenting_Maxillofacial_Structures_in_CBCT_Volumes_CVPR_2025_paper.pdf)
- [STS-3D-Tooth, Hugging Face dataset card](https://huggingface.co/datasets/MedOtter/STS-3D-Tooth)
- [CTooth+, arXiv 2208.01643](https://ar5iv.labs.arxiv.org/html/2208.01643)
- [GEPAR3D dataset, Zenodo record 15739014](https://zenodo.org/records/15739014)
- [NewTom VGi evo technical specifications](https://cdn.shopify.com/s/files/1/0556/4393/0705/files/NEWTOM_VGIEvo_Technical_Specifications.pdf)
- [Abdullah, 2021, Effect of Supine and Upright Positions on Airway Dimensions in Patients with Obstructive Sleep Apnea](https://repository.mbru.ac.ae/mbru_server/api/core/bitstreams/e719c7f4-f432-46ed-b686-eaa8b85eeb30/content)
- [Change in upper airway geometry between upright and supine position during tidal nasal breathing, J Aerosol Med Pulm Drug Deliv, 2014](https://pesquisa.bvsalud.org/portal/resource/pt/mdl-23509935)
- [Clinical Study to Assess Change in Upper Airway Geometry Between Upright and Supine Position, NCT01594164](https://ctv.veeva.com/study/clinical-study-to-assess-change-in-upper-airway-geometry-between-upright-and-supine-position)
- [Camacho et al., 2014, Airway changes in obstructive sleep apnoea patients associated with a supine versus an upright position examined using cone beam computed tomography](https://www.cambridge.org/core/product/D958E5D9E76F630B9C96B9B6B7F771D4)
- [Ayoub et al., 2019, Three-dimensional evaluation of the posterior airway space: differences in computed tomography and cone beam computed tomography](https://link.springer.com/article/10.1007/s00784-018-2478-y)
- [Cephalometric Measurements of Upper Airway at Upright and Supine Posture in Adult OSAS Patients](https://pmc.ncbi.nlm.nih.gov/articles/PMC13160627/)
- [Coppelson et al., 2023, Does Head and Neck Posture Affect Cone-Beam Computed Tomography Assessment of the Upper Airway?](https://pubmed.ncbi.nlm.nih.gov/36841260/)
- [Diagnostic and prognostic value of (cone-beam) computed tomography in dental sleep medicine for obstructive sleep apnea: a systematic review](https://pmc.ncbi.nlm.nih.gov/articles/PMC13063646/)
- [Intra-individual variation of upper airway measurements based on computed tomography, PLOS ONE](https://pmc.ncbi.nlm.nih.gov/articles/PMC8570503)
- [Dot et al., 2024, DentalSegmentator: robust open source deep learning-based CT and CBCT image segmentation, Journal of Dentistry](https://research.vu.nl/en/publications/dentalsegmentator-robust-open-source-deep-learning-based-ct-and-c/)
- [SlicerDentalSegmentator, GitHub](https://github.com/gaudot/SlicerDentalSegmentator)
- [TotalSegmentator, GitHub](https://github.com/wasserth/TotalSegmentator)
- [Lo Giudice et al., 2022, Assessment of the accuracy of imaging software for 3D rendering of the upper airway, usable in orthodontic and craniofacial clinical settings](https://pmc.ncbi.nlm.nih.gov/articles/PMC9189077)
- [Scientific Reports 2022, deep learning segmentation of the pharyngeal airway in CBCT, doi 10.1038/s41598-022-15920-1](https://link.springer.com/10.1038/s41598-022-15920-1)

### Multi-posture studies

- [Beillas et al., 2009, The Effects of Posture and Subject-to-Subject Variations on the Position, Shape and Volume of Abdominal and Thoracic Organs, SAE 2009-22-0005](https://saemobilus.sae.org/content/2009-22-0005)
- [Hayes et al., 2013, Abdominal Organ Location, Morphology, and Rib Coverage for the](https://pmc.ncbi.nlm.nih.gov/articles/PMC3861817/)[5th, 50th, and 95th Percentile Males and Females in the](https://pmc.ncbi.nlm.nih.gov/articles/PMC3861817/)[Supine and Seated Posture using Multi-Modality Imaging, Annals of Advances in Automotive Medicine](https://pmc.ncbi.nlm.nih.gov/articles/PMC3861817/)
- [Hayes et al., 2013, Comparison of Organ Location, Morphology, and Rib Coverage of a Midsized Male in the Supine and Seated Positions, Computational and Mathematical Methods in Medicine](https://pmc.ncbi.nlm.nih.gov/articles/PMC3623390/)
- [Laing and Jaffrey, 2019, Thoraco-abdominal Organ Locations: Variations due to Breathing and Posture and Implications for Body Armour Coverage Assessments, DST-Group-TR-3636](https://www.dst.defence.gov.au/sites/default/files/publications/documents/DST-Group-TR-3636.pdf)
- [Kondaveeti et al., Quantifying Cardiothoracic Variation with Posture and Respiration to Inform Cardiac Device Design, Cardiovascular Engineering and Technology 14(1)](https://pmc.ncbi.nlm.nih.gov/articles/PMC9699900/)
- [Safavi et al., 2020, Assessing the impact of posture on diaphragm morphology and function using an open upright MRI system](https://nottingham-repository.worktribe.com/OutputFile/4794584)[– a pilot study](https://nottingham-repository.worktribe.com/OutputFile/4794584)[, European Journal of Radiology](https://nottingham-repository.worktribe.com/OutputFile/4794584)
- [Sato et al., 2021, The Effect of Seat Back Inclination on Spinal Alignment in Automotive Seating Postures, Frontiers in Bioengineering and Biotechnology](https://pmc.ncbi.nlm.nih.gov/articles/PMC8365515/)
- [Forman et al., 2024, Variability in Body Shape, Superficial Soft Tissue Geometry, and Seatbelt Fit Relative to the Pelvis in Automotive Postures](https://research.chalmers.se/publication/539882/file/539882_Fulltext.pdf)[—Methods for Volunteer Data Collection With Open Magnetic Resonance Imaging](https://research.chalmers.se/publication/539882/file/539882_Fulltext.pdf)[, Journal of Biomechanical Engineering](https://research.chalmers.se/publication/539882/file/539882_Fulltext.pdf)
- [Ke et al., 2025, Assessing the impact of posture on brain volume in healthy subjects with a rotatable cryogen-free 1.5T superconducting MRI](https://pmc.ncbi.nlm.nih.gov/articles/PMC12436370/)[, Frontiers in Neuroscience](https://pmc.ncbi.nlm.nih.gov/articles/PMC12436370/)
- [A Method to Quantify Supine to Prone Thoracoabdominal Deformation and Organ Migration in a Set of Healthy Young Adults, Biomedical Sciences Instrumentation, 2015](https://www.ncbi.nlm.nih.gov/pubmed/25996713)
- [Sobhan et al., 2025, Understanding morphological and positional changes of torso organs due to posture, breathing, and body size variation using Upright 0.5T Open MR, ISMRM abstract 3342](https://archive.ismrm.org/2025/3342.html)
- [Sobhan et al., 2026, Investigating posture-induced changes in torso organ boundaries using Open 0.5T MRI: study towards optimising PPE coverage, ISMRM 2026 abstract](https://echo.ismrm.org/abstracts/view/d1d21553-5e85-47a4-9b29-16ea4a596718)
- [Bulut et al., 2017, Comparison of three-dimensional facial morphology between upright and supine positions employing three-dimensional scanner from live subjects, Legal Medicine](https://researchonline.ljmu.ac.uk/id/eprint/7165/)
- [Hoogeveen et al., 2013, Effect of head position on cephalometric evaluation of the soft-tissue facial profile, Dentomaxillofacial Radiology](https://pmc.ncbi.nlm.nih.gov/articles/PMC3667521/)
- [Prisk et al., 2007, Pulmonary perfusion in the prone and supine postures in the normal human lung, Journal of Applied Physiology](https://pmc.ncbi.nlm.nih.gov/articles/PMC2399900/)
- [LIDC-IDRI, The Cancer Imaging Archive](https://www.cancerimagingarchive.net/collection/lidc-idri/)
- [COVID-19-NY-SBU, The Cancer Imaging Archive](https://www.cancerimagingarchive.net/collection/covid-19-ny-sbu/)
- [COVID-19-AR, The Cancer Imaging Archive, doi 10.7937/tcia.2020.py71-5978](https://doi.org/10.7937/tcia.2020.py71-5978)

### Weight-bearing CT

- [Imaging Technology News, 2018, FDA Clears CurveBeam LineUp Weight-Bearing Multi-Extremity CT System](https://www.itnonline.com/node/83919)
- [AuntMinnie, 2020, FDA clears CurveBeam's weight-bearing CT](https://www.auntminnie.com/clinical-news/ct/article/15627275/fda-clears-curvebeams-weight-bearing-ct)
- [FDA, 2020, 510(k) K203187, CurveBeam HiRise](https://fda.innolitics.com/device/K203187)
- [FDA, 2025, 510(k) K250318, Planmed XFI](https://fda.innolitics.com/device/K250318)
- [Planmed, 2025, FDA clearance for the Planmed XFI full-body weight-bearing CT scanner](https://news.cision.com/planmeca-oy/r/fda-clearance-for-the-planmed-xfi--full-body-weight-bearing-ct-scanner,c4243925)
- [Becker's Spine, 2026, ORA Orthopedics first in US to add weight-bearing CT scanner](https://www.beckersspine.com/uncategorized/ora-orthopedics-first-in-us-to-add-weight-bearing-ct-scanner/)
- [Hirschmann et al., 2015, Upright CT of the knee: the effect of weight-bearing on joint alignment](https://doc.rero.ch/record/332899/files/330_2015_Article_3756.pdf)
- [Lim et al., preprint, Load-Associated Sacroiliac Joint Space Narrowing Is Associated with Positional Pelvic Incidence Discordance: A Three-Dimensional Weight-Bearing CT Study](https://www.researchsquare.com/article/rs-10583642/v1)
- [Kaneda et al., 2022, Increase in tibial internal rotation due to weight-bearing is a key feature to diagnose early-stage knee osteoarthritis: a study with upright computed tomography](https://pmc.ncbi.nlm.nih.gov/articles/PMC8925230/)
- [Rivas et al., 2024, Incorporating patient-specific hip orientation from weightbearing computed tomography affects discrete element analysis-computed regional joint contact mechanics in individuals treated with periacetabular osteotomy for hip dysplasia](https://pmc.ncbi.nlm.nih.gov/articles/PMC10985972)
- [Rivas et al., 2025, Weight-bearing CT as an approach to assess femoral–acetabular displacement during external rotation stress in the hip](https://pmc.ncbi.nlm.nih.gov/articles/PMC12318925/)
- [Lenz et al., 2021, Statistical shape modeling of the talocrural joint using a hybrid multi-articulation joint approach](https://pmc.ncbi.nlm.nih.gov/articles/PMC8016855)
- [Lenz et al., 2020, Lenz-Lab/TalocruralShapeModeling: Source Data for Talocrural Morphology Manuscript](https://zenodo.org/records/4274217)
- [Lenz Lab, GitHub, TalocruralShapeModeling](https://github.com/Lenz-Lab/TalocruralShapeModeling)
- [University of Utah HIVE, 2026, Standing Anterior Pelvic Tilt is Correlated with the Proximal Femur Shape of Individuals with Cam Morphology](https://hive.utah.edu/records/makj2-87f78)
- [Atkins et al., 2025, Dual Fluoroscopy In Vivo Pelvic and Hip Joint Kinematics in Patients With Cam Femoroacetabular Impingement Syndrome](https://hive.utah.edu/records/cftes-sc590)
- [Anderson et al., 2026, Dual Fluoroscopy of In Vivo Subtalar Joint Kinematics Following Tibiotalar Arthrodesis](https://hive.utah.edu/concern/datasets/bv73c051k)

### Upright proton therapy

- [Leo Cancer Care, 2026, Leo Cancer Care's Marie solution enables world's first clinical upright proton therapy treatment at Stanford Medicine](https://leocancercare.com/news-and-events/press-release/leo-cancer-cares-marie-solution-enables-worlds-first-clinical-upright-proton-therapy-treatment-at-stanford-medicine/)
- [Feldman et al., 2024, Commissioning of a novel gantry-less proton therapy system](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2024.1417393/full)
- [Lemaeva et al., 2024, A single-center experience of the upright proton therapy for skull-base chordomas and chondrosarcomas: Updated results](https://pmc.ncbi.nlm.nih.gov/articles/PMC11263508/)
- [Leo Cancer Care, Series D release, Leo Cancer Care raises](https://leocancercare.com/news-and-events/press-release/leo-cancer-care-raises-65m-series-d-to-scale-its-integrated-upright-cancer-care-platform/)[$65M](https://leocancercare.com/news-and-events/press-release/leo-cancer-care-raises-65m-series-d-to-scale-its-integrated-upright-cancer-care-platform/)[Series D to scale its integrated upright cancer care platform](https://leocancercare.com/news-and-events/press-release/leo-cancer-care-raises-65m-series-d-to-scale-its-integrated-upright-cancer-care-platform/)

### Proof of principle

- [Quantitative Imaging in Medicine and Surgery, 2025, Standing versus supine pelvic incidence in adult lumbar spondylolisthesis](https://pmc.ncbi.nlm.nih.gov/articles/PMC12084752/)
- [Oguma et al., 2025, Simulation Study of Upright Prostate Radiation Therapy: Comparison of Upright and Supine Anatomy and Dose-Volumetric Factors](https://pubmed.ncbi.nlm.nih.gov/40316211/)
- [Martire et al., 2026, Upright and supine particle therapy of lung cancer: A 4D dosimetric comparison](https://pmc.ncbi.nlm.nih.gov/articles/PMC12957711)

### Prior work and methods

- [Liu et al., 2021, Enabling Upright Radiotherapy Through the Deformation of Horizontally Acquired Images](https://w4.aapm.org/meetings/2021AM/programInfo/programAbs.php?aid=58775)
- [Schreuder et al., 2023, The use of image synthesis techniques in target and ROI delineation in the upright position](https://pmc.ncbi.nlm.nih.gov/articles/PMC10402665/)
- [Teske et al., 2017, Articulated Head and Neck Patient Model for Adaptive Radiotherapy](https://link.springer.com/chapter/10.1007/978-3-662-54345-0_58)
- [Bauer et al., 2023, Biofidelic image registration for head and neck region utilizing an in-silico articulated skeleton as a transformation model](https://publikationen.bibliothek.kit.edu/1000158461/150693987)
- [Zhang, Zhao and Unberath, 2026, Patient-Specific Articulated Digital Twins from a Single Full-Body CT Scan](https://arxiv.org/abs/2607.02156)
- [Keller et al., 2022, OSSO: Obtaining Skeletal Shape from Outside](https://arxiv.org/abs/2204.10129)
- [Shetty et al., 2023, BOSS: Bones, Organs and Skin Shape Model](https://arxiv.org/abs/2303.04923)
- [Depth to Anatomy: Organ Localization from Depth Images for Automated Patient Table Positioning in Radiology Workflow](https://arxiv.org/abs/2601.18260)
- [Tawhai et al., 2009, Supine and prone differences in regional lung density and pleural pressure gradients in the human lung with constant shape](https://pmc.ncbi.nlm.nih.gov/articles/PMC2755995)
- [Mîra et al., 2018, A biomechanical breast model evaluated with respect to MRI data collected in three different positions](https://arxiv.org/abs/1811.10221)
- [Bayat et al., 2020, Inferring the 3D Standing Spine Posture from 2D Radiographs](https://arxiv.org/abs/2007.06612)
- [Criscuolo et al., 2024, A comprehensive lung CT landmark pair dataset for evaluating deformable image registration algorithms](https://pubmed.ncbi.nlm.nih.gov/38478966/)
