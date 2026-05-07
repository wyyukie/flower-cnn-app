$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPython = Join-Path $ProjectDir ".venv\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Error "Missing virtual environment: $ProjectDir\.venv"
}

& $VenvPython -m pip install -r (Join-Path $ProjectDir "requirements.txt")
& $VenvPython -m pip install -r (Join-Path $ProjectDir "requirements-build.txt")

& $VenvPython -m PyInstaller `
  --noconfirm `
  --clean `
  --name "FlowerCNNLab" `
  --windowed `
  --add-data "$ProjectDir\data;data" `
  --add-data "$ProjectDir\app.py;." `
  --add-data "$ProjectDir\model.py;." `
  --add-data "$ProjectDir\train.py;." `
  --add-data "$ProjectDir\evaluate.py;." `
  --add-data "$ProjectDir\data_loader.py;." `
  --add-data "$ProjectDir\utils\gradcam.py;utils" `
  --add-data "$ProjectDir\utils\__init__.py;utils" `
  --collect-all streamlit `
  --collect-all torch `
  --collect-all torchvision `
  --collect-all matplotlib `
  --collect-all seaborn `
  --collect-all scikit-learn `
  --collect-all pandas `
  --collect-all numpy `
  (Join-Path $ProjectDir "launcher.py")

Write-Host ""
Write-Host "Build complete:"
Write-Host "Executable: $ProjectDir\dist\FlowerCNNLab.exe"
