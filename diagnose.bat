@echo off
echo ========================================
echo FlowerCNNLab 诊断工具
echo ========================================
echo.

echo [1/5] 检查 Python 环境...
python --version
if errorlevel 1 (
    echo [错误] Python 未安装或未添加到 PATH
    pause
    exit /b 1
)
echo [OK] Python 环境正常
echo.

echo [2/5] 检查必要模块...
python -c "import streamlit; print('[OK] Streamlit 版本:', streamlit.__version__)"
python -c "import torch; print('[OK] PyTorch 版本:', torch.__version__)"
python -c "import cv2; print('[OK] OpenCV 版本:', cv2.__version__)"
if errorlevel 1 (
    echo [错误] 缺少必要的模块，请运行: pip install -r requirements.txt
    pause
    exit /b 1
)
echo.

echo [3/5] 检查 dist 目录...
if not exist "dist\FlowerCNNLab.exe" (
    echo [错误] dist\FlowerCNNLab.exe 不存在
    echo 请先运行 build_windows.ps1 进行打包
    pause
    exit /b 1
)
echo [OK] exe 文件存在
echo.

echo [4/5] 检查 dist 目录内容...
dir dist
echo.

echo [5/5] 测试运行 exe...
echo 即将运行 exe，错误信息将显示在下方...
timeout /t 2
echo.
dist\FlowerCNNLab.exe
echo.
echo 程序已退出，退出代码: %errorlevel%

if %errorlevel% neq 0 (
    echo.
    echo [错误] 程序启动失败！
    echo 请将上述错误信息发送给开发者
)

echo.
pause
