# Task 0: environment and reachability

Run on 2026-12-07 from Claude Code on the Windows PC. One CT scan was used (n = 1) for the TotalSegmentator check.

## Result

The environment works. PyTorch sees the GPU, the `bone_metrics.py` self-test gives the expected values, TotalSegmentator
runs on one CT Colonography scan, and all seven hosts answered. Two things need a decision: free disk is 18.5 GB, which is
less than a 20-pair Task 1 run needs if every intermediate file is kept, and the SAM 3D Body checkpoint is not on this PC.

## Machine

| Item | Value |
|---|---|
| OS | Windows 11 Home 10.0.26200 |
| GPU | NVIDIA GeForce RTX 4060, 8188 MiB, about 2.3 to 2.5 GB already used by desktop programs |
| Driver | 617.42, CUDA runtime 13.4 |
| Python | 3.11 (`py -3.11`), the only version installed |
| Drives | C: only |

## Environment (`.venv` in this folder, 6.0 GB)

| Package | Version |
|---|---|
| torch | 2.14.1+cu126, `torch.cuda.is_available()` True |
| torchvision | 0.29.2+cpu (pulled in from PyPI by a dependency; CPU build) |
| TotalSegmentator | 2.18.0 (nnunetv2 2.8.1) |
| itk-elastix | 0.25.4 (ITK 5.4.8) |
| SimpleITK | 2.5.8 |
| numpy | 2.4.6 |

Choices made: the cu126 wheel index (the driver supports it; cu124 is what the lab install recorded). `setup_env.ps1` was
not run as a script; its steps were run one at a time. Optional packages (`unigradicon`, `antspyx`) are not installed.

## Self-test (`python scripts/bone_metrics.py --selftest`, toy bent bone)

| Rigidity weight | RMS residual (voxels) | Max residual (voxels) | Expected |
|---|---|---|---|
| 0 | 2.048 | 4.478 | about 2 |
| 50 | 0.006 | 0.013 | below 0.1 |
| 500 | 0.001 | 0.001 | below 0.1 |

## Host reachability (Python `urllib.request`, HTTPS GET of `/`, this session)

| Host | Status |
|---|---|
| huggingface.co | HTTP 200 |
| hive.utah.edu | HTTP 200 |
| zenodo.org | HTTP 200 |
| download.pytorch.org | HTTP 403 on `/` (server answered); the torch wheel then downloaded from it |
| github.com | HTTP 200 |
| services.cancerimagingarchive.net | HTTP 404 on `/` (server answered); the series list and one series then downloaded from it |
| pypi.org | HTTP 200 |

All seven are reachable from this PC. This differs from the cloud workspace and the Linux shell, which did not reach
huggingface.co, hive.utah.edu, zenodo.org or download.pytorch.org. Only the root page was tested for huggingface.co,
hive.utah.edu and zenodo.org; no file was downloaded from them.

## TotalSegmentator on one CT (n = 1)

Scan: CT Colonography patient 1.3.6.1.4.1.9328.50.4.0661, supine series ("Colo_supine 1.0 B30f"), the first row of
`data/ctc_pairs.csv` (20 pairs, seed 0, 11.3 GB listed). 519 slices, 512 x 512, 0.781 x 0.781 x 0.8 mm,
`PatientPosition` HFS, `ImageOrientationPatient` [1,0,0,0,1,0].

| Step | Time |
|---|---|
| Download of the series (162.9 MB zip, 260 MB on disk) | 44 s |
| TotalSegmentator `total` task, 1.5 mm, GPU: prediction | 121 s |
| TotalSegmentator whole call, first run, with the weight download (1.2 GB in `C:\Users\david\.totalsegmentator`) | 320 s |

68 of 117 labels are present. 10 vertebrae are labelled: T9 to L5 and S1. Femur left and right, sacrum, hip left and right
and T12 to L5 are present. Humerus left and right and C7 are absent. Volumes are in `seg_labels.csv`.

![Bone labels on the test scan](seg_check.png)

Figure: mid-coronal and mid-sagittal slices through the vertebrae with the bone labels overlaid. Looked at by eye in this
one figure only: the labels sit on the vertebrae, sacrum, hips and femur.

## Disk

| Item | Size |
|---|---|
| Free on C: at the start | 29.2 GB |
| Free on C: now | 18.5 GB (17.3 GiB) |
| `.venv` | 6.0 GB |
| pip download cache (`AppData\Local\pip\cache`) | 3.1 GB, can be removed with `pip cache purge` |
| TotalSegmentator weights | 1.2 GB |
| One scan: DICOM 260 MB, NIfTI 154 MB, label map 3 MB | 0.42 GB |

Estimate, not measured: a pair needs about 0.5 GB of DICOM, 0.3 GB of full-resolution NIfTI, and roughly 0.5 to 1 GB for
2 mm volumes and the displacement fields of four to six registration runs. That is 1.3 to 1.8 GB per pair, or 26 to 36 GB
for 20 pairs, against 18.5 GB free. Deleting the DICOM after conversion and storing fields compressed should bring 20 pairs
under about 15 GB. The 3-pair run in Task 1 will measure this.

## Lab repo

- No working copy with `tools/ct_warp.py` was found (searched the user profile and the top-level folders of C: outside
  Windows, Program Files and other users' profiles).
- An older checkout exists at `C:\Users\david\Documents\Codex\2026-09-24\https-github-com-davidthomas411-3d-mesh\work\3d-mesh-demo-webcam`:
  commit 75792c6 (2026-09-18), with uncommitted changes, no `tools/` folder. It was not touched.
- The repo was therefore cloned to `ext\3d-mesh-demo-webcam` (100 MB): `main` at 488c11d (2026-11-21), the commit
  `docs/REPO_NOTES.md` describes. `origin/local-anatomy` exists and points at the same commit. `tools/ct_warp.py`,
  `experiments/motion_between_scans.py` and `requirements-local.txt` are present, and the `CTWarper` signature matches the notes.
- `ext/` is not in `.gitignore`.

## SAM 3D Body checkpoint

Not on this PC. `Fast-SAM-3D-Body` exists beside the old checkout (upstream yangtiming/Fast-SAM-3D-Body, commit 808b53c)
with no `.venv`. Its `checkpoints\sam-3d-body-dinov3` holds only `model_config.yaml`. The Hugging Face cache has folders
`models--facebook--sam-3d-body-dinov3` and `models--embedl--sam-3d-body` with 0 MB of files. There is no `body_models` or
`ct_data` folder beside the repo. So the install recorded in `requirements-local.txt` is not this PC as it stands, and
Task 4 would need the checkpoint download (Hugging Face login and terms) and the body-model files. No token file was opened
and the Hugging Face login was not tested.

## New files

`scripts/dicom_to_nifti.py` (DICOM series to NIfTI, prints position and orientation), `scripts/env_seg_check.py`
(label table and figure), `data/ctc_pairs.csv`, `results/env/seg_check.png`, `results/env/seg_labels.csv`.

## What could be wrong

- One scan. Segmentation was checked in one figure, not slice by slice, and not on a prone scan.
- The time per scan is from a first run. The GPU shares 8 GB with desktop programs; a larger scan or more desktop use could
  push TotalSegmentator onto less memory and make it slower.
- The disk estimate per pair is a calculation, not a measurement.
- torchvision is the CPU build. Nothing used so far needs it on the GPU; if a later package does, it has to be reinstalled
  from the cu126 index.
- Reachability was one request per host at one time of day.
- The search for the lab repo could miss a copy inside another user's profile (`alist`, `DT`, `kathe`) or under a different
  file name.
