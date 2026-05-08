@echo off
chcp 65001 >nul
title 下载依赖包（离线使用）

echo ======================================
echo   下载依赖包到本地 packages/ 文件夹
echo ======================================
echo.

if not exist "packages" (
    mkdir packages
)

echo [INFO] 正在下载依赖包...
pip download -r requirements.txt -d packages --extra-index-url https://download.pytorch.org/whl/cpu

echo.
echo ======================================
echo   下载完成！
echo ======================================
echo.
echo 所有包已保存到 packages/ 文件夹
echo.
echo 以后在新电脑上可以：
echo   1. 拷贝整个项目（包含 packages/）
echo   2. 运行 run.bat 安装
echo.

pause

