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
& $VenvPython -m pip install -r (Join-Path $ProjectDir "requirements.txt")
& $VenvPython -m pip install -r (Join-Path $ProjectDir "requirements-build.txt")

Write-Host ""
Write-Host "Starting PyInstaller build..." -ForegroundColor Green

# Build arguments
$pyInstallerArgs = @(
    "--noconfirm",
    "--clean",
    "--name", "FlowerCNNLab",
    "--console",  # Use console instead of windowed to see errors
    "--add-data", "$ProjectDir\app.py;.",
    "--add-data", "$ProjectDir\model.py;.",
    "--add-data", "$ProjectDir\train.py;.",
    "--add-data", "$ProjectDir\evaluate.py;.",
    "--add-data", "$ProjectDir\data_loader.py;.",
    "--add-data", "$ProjectDir\utils\__init__.py;utils",
    "--add-data", "$ProjectDir\utils\gradcam.py;utils",
    "--add-data", "$ProjectDir\utils\plots.py;utils",
    "--collect-all", "streamlit",
    "--collect-all", "torch",
    "--collect-all", "torchvision",
    "--collect-all", "matplotlib",
    "--collect-all", "seaborn",
    "--collect-all", "scikit-learn",
    "--collect-all", "pandas",
    "--collect-all", "numpy",
    "--hidden-import", "streamlit",
    "--hidden-import", "torch",
    "--hidden-import", "torchvision",
    "--hidden-import", "pandas",
    "--hidden-import", "numpy",
    (Join-Path $ProjectDir "launcher.py")
)

# Run PyInstaller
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
