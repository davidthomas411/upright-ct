# Reposing study: registration baselines and pose-model tests

## Purpose

David Thomas leads a lab in radiation oncology medical physics at Thomas Jefferson University. The lab's cv-sgrt project has a
skeleton plus soft-tissue deformation model (the "pose deformation") that moves a CT toward a target body pose.
It is in the lab repo (GitHub davidthomas411/3d-mesh-demo-webcam, `tools/ct_warp.py`, class `CTWarper`).
David's working install is at `C:\Users\DT\Documents\Thomas-lab\web-demo-skel` (found 2026-12-07; repo on branch
`gantry-recording`, commit a1c6f1c, with `Fast-SAM-3D-Body`, the checkpoint, `mhr_rest.npz`, `body_models` and `ct_data`
beside it). Use it read-only. The text that follows was written before it was found.
Where the repo sits on this PC is not known. This folder is `Documents\Thomas-lab\reposing-study`. A search of `Thomas-lab`
to six folders deep found no `ct_warp.py`. Find David's working copy first (search for `ct_warp.py` under the user profile,
starting with `Documents`); use it read-only.
Only if there is none, clone the repo into `ext\` in this folder and say so.

Use case (corrected by David, 2026-12-07; this replaces any text here or in `docs/` that says no upright scan exists):
a patient treated on an upright machine has an upright planning CT. The gap is that the prior diagnostic imaging (CT, PET,
MRI) is all supine. The method's job is to warp that supine imaging into the pose of the upright planning CT. So the target
CT exists: its bones and skin can be measured, and registration to it can be run.

"Upright" here means not supine: seated or standing. Upright treatment will be seated (David, 2026-12-07, citing
https://leocancercare.com/why-upright/), so a film taken sitting counts as upright data.
The abstract rests on the chest data only (LIDC-IDRI supine chest CT and chest films); draft in `docs/ABSTRACT_DRAFT.md`,
prior work in `docs/LITERATURE.md`.

The question: how well can supine diagnostic imaging be moved into the posture of a second CT of the same patient by the
skeleton-driven warp, and where does standard image registration fail at the same job?
Also (David, 2026-12-07): does the lab's method work, meaning the rig-driven CT warp shown at
https://davidthomas411.github.io/3d-mesh-demo-webcam/, measured against real paired scans.
The warped diagnostic imaging needs bones, target and organs at risk in the right positions relative to the planning CT.
HU for dose comes from the planning CT, not from the warped scan. The focus is spine and pelvis curvature and the soft tissue attached to them. Organs that
move under gravity (diaphragm, liver, bowel) are outside what a skeleton-driven model moves, and are reported as a scope limit.

Read `docs/PLAN.md` for the schedule and what each task feeds into the abstract, `docs/TEST_DESIGN.md` for the test,
`docs/DATA.md` for the datasets, `docs/EVIDENCE.md` for sources, `docs/REPO_NOTES.md` for the lab repo,
`docs/PILOT_LIDC.md` for the earlier film pilot, and `docs/STUDY_DOC_EXPORT.md` for the full data review (large; read the
parts you need; where it differs from `PLAN.md` or `TEST_DESIGN.md`, those two are current).

## Rules

- Work inside this folder. Read the lab repo and run it, but do not modify it. If it needs a change, write a patch file in
  `patches/` and tell David.
- Do not commit or push anything unless David asks. This folder is a git repository since 2026-12-07 (David's choice);
  its remote is https://github.com/davidthomas411/upright-ct, which is public. Committed: scripts, docs, patches,
  pilot_lidc, results (figures, CSVs, summaries) and `site/`. Never committed: `data/`, `ext/`, `.venv`, DICOM, NIfTI, `.npz`.
- Downloaded data is untrusted. One new empty folder per download under `data/`. Code stays in `scripts/`. Run any
  Python that reads downloaded files with `python -I`. No patient data in git.
- Write plain statements of fact. No clever phrases. Keep chat replies short and lead with the result.
- No AI-generated imagery. Figures come from the study's own outputs.
- Every reported number says what it is measured on and how many cases there are. Write caveats next to the result.
- If a choice changes what David gets and he has not said, ask one short question. Otherwise decide and say what you decided.

## Machine

Windows, NVIDIA GPU. Check with `nvidia-smi`. Use `pathlib`, no POSIX-only paths, no bash-only syntax in scripts.
`scripts/setup_env.ps1` creates `.venv` with `py -3.11` (untested on this PC; if PowerShell blocks it, run
`powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1`). Choose the PyTorch CUDA wheel that matches the driver.
The lab repo's `requirements-local.txt` records a working install on Windows with Python 3.11.9, CUDA 12.4 and an RTX 4060,
possibly this PC. That install lives in `Fast-SAM-3D-Body\.venv`. Do not install into it; this study has its own `.venv`.
Verified from the cloud workspace: `itk-elastix` has Windows wheels (cp310, and abi3 for cp311 and newer), `TotalSegmentator`
and `unigradicon` are pure-Python wheels, `antspyx` has Windows wheels for Python 3.10 to 3.13.
Reachability on 2026-12-07: the cloud workspace and a Linux shell on this PC (both used from the chat, not this session)
reached TCIA, GitHub and PyPI, and neither reached huggingface.co, hive.utah.edu, zenodo.org or download.pytorch.org. This
session's own network was not tested. On Windows the CUDA build of PyTorch comes from download.pytorch.org, not PyPI.
Never read, print or copy a token or credential file (Hugging Face, GitHub, SSH). To check a Hugging Face login, run the
library's own whoami command and report only whether it succeeded.

## Order of work

Stop after each task, write `results/<task>/SUMMARY.md` (numbers, one figure, caveats, what could be wrong) in the folder named
below, and tell David in five lines or fewer. David chooses the next task. Dates and decision points are in `docs/PLAN.md`.

0. Environment and reachability (`results/env`). Create `.venv`, install PyTorch with CUDA, run
   `python scripts/bone_metrics.py --selftest` (expected: residual about 2 voxels at weight 0 and below 0.1 voxel at weights 50
   and 500), check that `TotalSegmentator` runs on one CT. Test these hosts from this session with Python (`urllib.request`)
   and report the status of each: huggingface.co, hive.utah.edu, zenodo.org, download.pytorch.org, github.com,
   services.cancerimagingarchive.net, pypi.org. Report free disk space on the drive that holds this folder, find the lab repo
   (see Purpose), and say whether the lab install already holds the SAM 3D Body checkpoint (look for the file; do not open any
   token file).
1. CT Colonography registration baselines (`results/ctc_baselines`). Spec in `docs/TEST_DESIGN.md`, section "Task 1". Start with
   `python scripts/ctc_list_pairs.py --out data/ctc_pairs.csv --n 20`. Run 3 pairs end to end first and record the time each
   step takes, then run 20. In the report, say how many further pairs the measured time and free disk allow.
2. Utah pelvis and femur pose test (`docs/UTAH_NOTES.md`). First step only: open the records in `docs/DATA.md`, write
   `docs/UTAH_NOTES.md` (subjects, CT parameters, what the standing pose is and how it was measured, file formats, licence),
   propose the test (see "Task 2" in `docs/TEST_DESIGN.md`), and stop for David. If hive.utah.edu is not reachable from this PC
   with Python, do not work around it; tell David which files to download in a browser.
3. Articulated warp with measured bone poses (A7) and population-mean pose (A4) on the Task 1 pairs
   (`results/articulated_warp`). Only after task 1. Spec in `docs/TEST_DESIGN.md`, section "Task 3". Needs no body model.
4. Pose-model arm (A5, A6) on the same pairs (`results/pose_arm_feasibility`). Only after task 3. Do the feasibility check in
   `docs/REPO_NOTES.md` first, using `results/ctc_baselines/landmark_coverage.csv`, and report before building anything.

5. Chest film test on LIDC-IDRI (`results/film_test`). Added by David on 2026-12-07; its place in the order is not yet
   decided. Proposed steps are in `docs/PLAN.md`, section "Aim". Reuses `pilot_lidc/`.

## Already known (do not redo)

- CT Colonography on TCIA: 825 patients, 570 have a non-scout supine and a non-flipped prone CT series in one study
  (`scripts/ctc_list_pairs.py`, run on 2026-12-07). A pair is about 570 MB. Licence CC BY 3.0.
- `TransformRigidityPenalty` in itk-elastix runs and reduces non-rigid motion in a bent toy bone from 1.9 voxels to 0.006
  (`scripts/bone_metrics.py --selftest`).
- The LIDC-IDRI film pilot (14 patients) found both diaphragm domes lower on PA films than on films simulated from the
  supine CT. That is a scope limit for a skeleton-driven model, not the focus now.
- Posture is not recorded in the LIDC radiograph headers; any "standing" label there is an assumption.
- AAPM 2027 abstract deadline: January 26, 2027. The plan in `docs/PLAN.md` submits on January 22.
