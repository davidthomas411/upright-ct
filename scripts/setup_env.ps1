# Creates the Python environment for the reposing study. Windows with an NVIDIA GPU.
# Not tested on this machine. Run from the reposing-study folder:
#   powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1
$ErrorActionPreference = "Stop"

Write-Host "GPU:"
nvidia-smi

if (-not (Test-Path ".venv")) {
    # Python 3.11 or 3.12 is a safe choice for itk-elastix, TotalSegmentator and PyTorch.
    py -3.11 -m venv .venv
}
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install --upgrade pip

Write-Host ""
Write-Host "Install PyTorch with CUDA first. Pick the wheel index that matches the driver shown by nvidia-smi"
Write-Host "(see https://pytorch.org/get-started/locally/), for example:"
Write-Host "  .\.venv\Scripts\python.exe -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu126"
Write-Host "Then run this script again, or continue with:"
Write-Host "  .\.venv\Scripts\python.exe -m pip install -r requirements.txt"

$hasTorch = & $py -c "import importlib.util; print(importlib.util.find_spec('torch') is not None)"
if ($hasTorch.Trim() -eq "True") {
    & $py -m pip install -r requirements.txt
    & $py -c "import torch; print('torch', torch.__version__, 'cuda', torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else '')"
    & $py -c "import itk; print('itk', itk.Version.GetITKVersion())"
    & $py scripts\bone_metrics.py --selftest
} else {
    Write-Host "PyTorch is not installed yet, so the remaining packages were not installed."
}
