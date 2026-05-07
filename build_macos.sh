#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PY="$PROJECT_DIR/.venv/bin/python"

echo "Project Directory: $PROJECT_DIR"

if [ ! -x "$VENV_PY" ]; then
  echo "Missing virtual environment: $PROJECT_DIR/.venv"
  echo "Please run: python3 -m venv .venv"
  exit 1
fi

echo "Installing requirements..."
"$VENV_PY" -m pip install -r "$PROJECT_DIR/requirements.txt" --extra-index-url https://download.pytorch.org/whl/cpu
"$VENV_PY" -m pip install -r "$PROJECT_DIR/requirements-build.txt"

echo ""
echo "Starting PyInstaller build..."

"$VENV_PY" -m PyInstaller \
  --noconfirm \
  --clean \
  --name "FlowerCNNLab" \
  --console \
  --add-data "$PROJECT_DIR/app.py:." \
  --add-data "$PROJECT_DIR/model.py:." \
  --add-data "$PROJECT_DIR/train.py:." \
  --add-data "$PROJECT_DIR/evaluate.py:." \
  --add-data "$PROJECT_DIR/data_loader.py:." \
  --add-data "$PROJECT_DIR/utils/__init__.py:utils" \
  --add-data "$PROJECT_DIR/utils/gradcam.py:utils" \
  --add-data "$PROJECT_DIR/utils/plots.py:utils" \
  --collect-all streamlit \
  --collect-all torch \
  --collect-all torchvision \
  --collect-all matplotlib \
  --collect-all seaborn \
  --collect-all scikit-learn \
  --collect-all pandas \
  --collect-all numpy \
  --hidden-import streamlit \
  --hidden-import torch \
  --hidden-import torchvision \
  --hidden-import pandas \
  --hidden-import numpy \
  "$PROJECT_DIR/launcher.py"

echo ""
echo "============================================================"
if [ -f "$PROJECT_DIR/dist/FlowerCNNLab" ]; then
  echo "Build SUCCESS!"
  echo "Executable: $PROJECT_DIR/dist/FlowerCNNLab"
  echo ""
  echo "Next steps:"
  echo "1. Create a 'data' folder in the same directory as the executable"
  echo "2. Place your dataset inside 'data' with train/val/test subfolders"
  echo "3. Run FlowerCNNLab"
else
  echo "Build may have failed - checking directories..."
  if [ -d "$PROJECT_DIR/dist" ]; then
    echo "Contents of dist/:"
    ls -la "$PROJECT_DIR/dist"
  fi
  if [ -d "$PROJECT_DIR/build" ]; then
    echo ""
    echo "Contents of build/:"
    ls -la "$PROJECT_DIR/build"
  fi
fi
echo "============================================================"
