# Flower CNN Learning App

一个面向学习卷积神经网络的本地教学工具，用于区分两种花（水仙花和郁金香）。

## 1. 环境要求

- Python 3.10+
- 推荐使用虚拟环境

## 2. 安装依赖

### CPU 版本（推荐，体积更小）

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
```

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt --extra-index-url https://download.pytorch.org/whl/cpu
```

### GPU 版本（如果有 NVIDIA GPU）

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 3. 准备数据集目录

```text
data/
  train/
    daffodil/
    tulip/
  val/
    daffodil/
    tulip/
  test/
    daffodil/
    tulip/
```

你也可以使用任意两类花，只要保持 `train/val/test` 三层目录结构和两类子目录。

## 4. 启动应用

### 开发模式

```bash
streamlit run app.py
```

### Windows 一键启动

如果在 Windows 上，直接运行 `run.bat` 即可。

## 5. 功能特性

- **自定义训练参数**：Epoch / Batch Size / Learning Rate / 图片尺寸
- **训练过程可视化**：Loss 与 Accuracy 曲线实时展示
- **测试集可视化**：混淆矩阵、分类指标表、样本预测与错误样本展示
- **模型保存**：自动保存模型到 `runs/` 目录

## 6. 项目结构

```
flower_cnn_app/
├── app.py              # Streamlit 主应用
├── launcher.py         # 统一入口
├── model.py            # CNN 模型定义
├── train.py            # 训练逻辑
├── evaluate.py         # 评估逻辑
├── data_loader.py      # 数据加载器
├── utils/
│   ├── __init__.py
│   ├── gradcam.py      # Grad-CAM 可视化
│   └── plots.py        # 绘图工具
├── requirements.txt    # 运行依赖
├── run.bat             # Windows 一键启动
└── data/               # 数据集目录（git 忽略）
```

