$ErrorActionPreference = "Stop"

$ProjectDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPython = Join-Path $ProjectDir ".venv\Scripts\python.exe"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "FlowerCNNLab 打包工具（简化版）" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "项目目录: $ProjectDir" -ForegroundColor Cyan
Write-Host ""

if (-not (Test-Path $VenvPython)) {
    Write-Host "创建虚拟环境..." -ForegroundColor Yellow
    python -m venv .venv
    Write-Host "安装依赖..." -ForegroundColor Yellow
    & $VenvPython -m pip install --upgrade pip
    & $VenvPython -m pip install -r (Join-Path $ProjectDir "requirements.txt")
    & $VenvPython -m pip install -r (Join-Path $ProjectDir "requirements-build.txt")
}

Write-Host ""
Write-Host "开始打包..." -ForegroundColor Green
Write-Host "（这可能需要几分钟到十几分钟）" -ForegroundColor Yellow
Write-Host ""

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
    "--add-data", "$ProjectDirPath\launcher.py;.",
    "--add-data", "$ProjectDirPath\utils;utils",
    (Join-Path $ProjectDir "launcher.py")
)

& $VenvPython -m PyInstaller @pyInstallerArgs

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

$distPath = Join-Path $ProjectDir "dist\FlowerCNNLab\FlowerCNNLab.exe"

if (Test-Path $distPath) {
    $exePath = $distPath
    $fileCount = (Get-ChildItem -Path (Join-Path $ProjectDir "dist\FlowerCNNLab") -Recurse).Count
    $sizeMB = [math]::Round((Get-Item $exePath).Length / 1MB, 2)
    
    Write-Host "打包成功！" -ForegroundColor Green
    Write-Host "exe 路径: $exePath" -ForegroundColor Green
    Write-Host "文件大小: $sizeMB MB" -ForegroundColor Green
    Write-Host "总文件数: $fileCount" -ForegroundColor Green
    Write-Host ""
    Write-Host "使用说明:" -ForegroundColor Yellow
    Write-Host "1. 将 dist\FlowerCNNLab 文件夹复制到任何地方" -ForegroundColor White
    Write-Host "2. 双击 FlowerCNNLab.exe 运行" -ForegroundColor White
    Write-Host "3. 浏览器会自动打开" -ForegroundColor White
}
else {
    Write-Host "打包失败" -ForegroundColor Red
    Write-Host "请检查错误信息" -ForegroundColor Yellow
}

Write-Host "========================================" -ForegroundColor Cyan
