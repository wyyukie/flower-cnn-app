#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PY="$PROJECT_DIR/.venv/bin/python"

if [ ! -x "$VENV_PY" ]; then
  echo "Missing virtual environment: $PROJECT_DIR/.venv"
  echo "Please run: python3 -m venv .venv"
  exit 1
fi

"$VENV_PY" -m pip install -r "$PROJECT_DIR/requirements.txt"
"$VENV_PY" -m pip install -r "$PROJECT_DIR/requirements-build.txt"

"$VENV_PY" -m PyInstaller \
  --noconfirm \
  --clean \
  --name "FlowerCNNLab" \
  --windowed \
  --add-data "$PROJECT_DIR/data:data" \
  --add-data "$PROJECT_DIR/app.py:." \
  --add-data "$PROJECT_DIR/model.py:." \
  --add-data "$PROJECT_DIR/train.py:." \
  --add-data "$PROJECT_DIR/evaluate.py:." \
  --add-data "$PROJECT_DIR/data_loader.py:." \
  --add-data "$PROJECT_DIR/utils/gradcam.py:utils" \
  --add-data "$PROJECT_DIR/utils/__init__.py:utils" \
  --collect-all streamlit \
  --collect-all torch \
  --collect-all torchvision \
  --collect-all matplotlib \
  --collect-all seaborn \
  --collect-all scikit-learn \
  --collect-all pandas \
  --collect-all numpy \
  "$PROJECT_DIR/launcher.py"

echo ""
echo "Build complete:"
echo "Executable: $PROJECT_DIR/dist/FlowerCNNLab"
