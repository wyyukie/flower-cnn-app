@echo off
chcp 65001 >nul
title 花朵CNN学习工具

echo ======================================
echo   花朵CNN学习工具
echo ======================================
echo.

if not exist ".venv" (
    echo [INFO] 正在创建虚拟环境...
    python -m venv .venv
)

echo [INFO] 激活虚拟环境...
call .venv\Scripts\activate.bat

echo [INFO] 检查依赖...
pip show streamlit >nul 2>&1
if errorlevel 1 (
    echo [INFO] 正在安装依赖（CPU版本）...
    pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
)

echo.
echo ======================================
echo   启动应用...
echo ======================================
echo.
echo 访问 http://localhost:8501 打开浏览器
echo 按 Ctrl+C 停止服务
echo.

streamlit run app.py --server.headless=false --server.port=8501

pause

