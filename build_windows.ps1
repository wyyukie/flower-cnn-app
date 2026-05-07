$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPython = Join-Path $ProjectDir ".venv\Scripts\python.exe"

Write-Host "Project Directory: $ProjectDir" -ForegroundColor Cyan

if (-not (Test-Path $VenvPython)) {
    Write-Error "Missing virtual environment: $ProjectDir\.venv"
    Write-Host "Please run: python -m venv .venv" -ForegroundColor Yellow
    exit 1
}

Write-Host "Installing requirements..." -ForegroundColor Green
& $VenvPython -m pip install -r (Join-Path $ProjectDir "requirements.txt") --extra-index-url https://download.pytorch.org/whl/cpu
& $VenvPython -m pip install -r (Join-Path $ProjectDir "requirements-build.txt")

Write-Host ""
Write-Host "Starting PyInstaller build..." -ForegroundColor Green

$ProjectDirPath = [System.IO.Path]::GetFullPath($ProjectDir)

$pyInstallerArgs = @(
    "--noconfirm",
    "--clean",
    "--name", "FlowerCNNLab",
    "--console",
    "--add-data", "$ProjectDirPath\app.py;.",
    "--add-data", "$ProjectDirPath\model.py;.",
    "--add-data", "$ProjectDirPath\train.py;.",
    "--add-data", "$ProjectDirPath\evaluate.py;.",
    "--add-data", "$ProjectDirPath\data_loader.py;.",
    "--add-data", "$ProjectDirPath\utils\__init__.py;utils",
    "--add-data", "$ProjectDirPath\utils\gradcam.py;utils",
    "--add-data", "$ProjectDirPath\utils\plots.py;utils",
    "--collect-all", "streamlit",
    "--collect-all", "torch",
    "--collect-all", "torchvision",
    "--collect-all", "matplotlib",
    "--collect-all", "seaborn",
    "--collect-all", "scikit-learn",
    "--collect-all", "pandas",
    "--collect-all", "numpy",
    "--collect-all", "opencv-python",
    "--hidden-import", "streamlit",
    "--hidden-import", "torch",
    "--hidden-import", "torchvision",
    "--hidden-import", "pandas",
    "--hidden-import", "numpy",
    "--hidden-import", "cv2",
    "--hidden-import", "webbrowser",
    "--hidden-import", "socket",
    (Join-Path $ProjectDir "launcher.py")
)

& $VenvPython -m PyInstaller @pyInstallerArgs

Write-Host ""
Write-Host "=" * 60 -ForegroundColor Cyan
if (Test-Path (Join-Path $ProjectDir "dist\FlowerCNNLab.exe")) {
    Write-Host "Build SUCCESS!" -ForegroundColor Green
    Write-Host "Executable: $ProjectDir\dist\FlowerCNNLab.exe" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Create a 'data' folder in the same directory as the exe"
    Write-Host "2. Place your dataset inside 'data' with train/val/test subfolders"
    Write-Host "3. Run FlowerCNNLab.exe"
} else {
    Write-Host "Build may have failed - checking build directory..." -ForegroundColor Yellow
    if (Test-Path (Join-Path $ProjectDir "dist")) {
        Write-Host "Contents of dist/:" -ForegroundColor Cyan
        Get-ChildItem (Join-Path $ProjectDir "dist")
    }
    if (Test-Path (Join-Path $ProjectDir "build")) {
        Write-Host ""
        Write-Host "Contents of build/:" -ForegroundColor Cyan
        Get-ChildItem (Join-Path $ProjectDir "build")
    }
}
Write-Host "=" * 60 -ForegroundColor Cyan
