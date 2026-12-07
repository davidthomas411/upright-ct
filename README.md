# upright-ct

Research code from the Thomas lab (radiation oncology medical physics, Thomas Jefferson University).

Question: a patient treated on an upright machine has an upright planning CT, but their earlier diagnostic imaging is
supine. How well can a skeleton-driven warp (the lab's rig, from
[3d-mesh-demo-webcam](https://github.com/davidthomas411/3d-mesh-demo-webcam)) move a supine CT into the posture of the
same patient's non-supine imaging, measured on real paired data?

Status (2026-12-07): work in progress. Research output, not for clinical use.

## What is here

- `site/index.html`: a page with one animation per patient (supine CT, turned upright, posed by the rig), with the
  segmented vertebrae and organs drawn on the CT and on the patient's real side film.
- `scripts/`: the pipeline. Download (TCIA), CT segmentation (TotalSegmentator), film simulation (DiffDRR), rig build
  and chest registration, pose fit to the films, film segmentation (FleXray) and per-structure scoring.
- `results/`: figures, tables and a `SUMMARY.md` per task, each with its caveats.
- `docs/`: plan, test design, data notes, literature and the abstract draft.
- `patches/`: proposed changes to the lab repo (not applied).
- `CLAUDE.md`: the working rules for this study.

## Current findings (small numbers; see the summaries)

- Known-pose test, 1 CT: the search recovers a pose applied by the same rig to 0.28 mm median vertebra error.
- Real films, 6 patients so far: fitting spinal curvature alone changes little. On 1 patient scored against film
  segmentation, the heart, shoulder girdle, arms and ribs remain 1 to 2.5 cm off on the detector
  (`results/film_seg/SUMMARY.md`). Breathing, arm position and breast position are not yet modelled.

## Data and credits

No patient files are stored here. Images in `site/` and `results/` are derived from LIDC-IDRI (The Cancer Imaging
Archive, CC BY 3.0), which is public and de-identified. CT structures: TotalSegmentator. Film structures: FleXray
(weights CC BY-NC 4.0). Body model: MHR. Film simulation: DiffDRR. Camera fitting code adapted from PolyPose.

No licence has been chosen for this repository yet.
