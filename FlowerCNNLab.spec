# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all

datas = [('D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\app.py', '.'), ('D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\model.py', '.'), ('D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\train.py', '.'), ('D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\evaluate.py', '.'), ('D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\data_loader.py', '.'), ('D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\utils\\__init__.py', 'utils'), ('D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\utils\\gradcam.py', 'utils'), ('D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\utils\\plots.py', 'utils')]
binaries = []
hiddenimports = ['streamlit', 'torch', 'torchvision', 'pandas', 'numpy', 'cv2', 'webbrowser', 'socket']
tmp_ret = collect_all('streamlit')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('torch')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('torchvision')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('matplotlib')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('seaborn')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('scikit-learn')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('pandas')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('numpy')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]
tmp_ret = collect_all('opencv-python')
datas += tmp_ret[0]; binaries += tmp_ret[1]; hiddenimports += tmp_ret[2]


block_cipher = None


a = Analysis(
    ['D:\\CsaveQAQ\\Desktop\\flower_CNN\\flower_-cnn\\launcher.py'],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='FlowerCNNLab',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='FlowerCNNLab',
)
