# Flower CNN Learning App

一个面向学习卷积神经网络的本地教学工具，用于区分两种花（水仙花和郁金香）。

## 1. 环境要求

- Python 3.10+
- 推荐使用虚拟环境

## 2. 安装依赖

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Windows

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

### 统一入口（与打包版一致）

```bash
python launcher.py
```

## 5. 功能特性

- **自定义训练参数**：Epoch / Batch Size / Learning Rate / 图片尺寸
- **训练过程可视化**：Loss 与 Accuracy 曲线实时展示
- **测试集可视化**：混淆矩阵、分类指标表、样本预测与错误样本展示
- **模型保存**：自动保存模型到 `runs/flower_cnn_latest.pt`

## 6. 打包为可执行程序

### 打包说明

由于 Python 应用的特性，**每个操作系统需要单独打包**：
- macOS 生成可执行文件
- Windows 生成 `.exe` 文件

### macOS 打包

在 macOS 机器上执行：

```bash
chmod +x build_macos.sh
./build_macos.sh
```

输出：`dist/FlowerCNNLab`

### Windows 打包

在 Windows 机器上执行：

**步骤 1：安装 Python**
- 下载并安装 Python 3.10+（[python.org](https://www.python.org/)）
- 安装时勾选 "Add Python to PATH"

**步骤 2：打开 PowerShell**
- 按 `Win + R`，输入 `powershell`，回车

**步骤 3：进入项目目录**
```powershell
cd C:\path\to\flower_cnn_app
```

**步骤 4：创建虚拟环境**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**步骤 5：运行打包脚本**
```powershell
powershell -ExecutionPolicy Bypass -File .\build_windows.ps1
```

**输出**：`dist\FlowerCNNLab.exe`

### 分发说明

打包后的可执行文件不包含数据集，分发时需要：
1. 将 `dist/FlowerCNNLab`（macOS）或 `dist/FlowerCNNLab.exe`（Windows）复制出来
2. 创建 `data/` 目录，放入训练/验证/测试数据集
3. 将可执行文件和 `data/` 目录一起打包分发给用户

## 7. 项目结构

```
flower_cnn_app/
├── app.py              # Streamlit 主应用
├── launcher.py         # 统一入口（打包时使用）
├── model.py            # CNN 模型定义
├── train.py            # 训练逻辑
├── evaluate.py         # 评估逻辑
├── data_loader.py      # 数据加载器
├── utils/
│   ├── __init__.py
│   ├── gradcam.py      # Grad-CAM 可视化
│   └── plots.py        # 绘图工具
├── requirements.txt    # 运行依赖
├── requirements-build.txt  # 打包依赖
├── build_macos.sh      # macOS 打包脚本
├── build_windows.ps1   # Windows 打包脚本
└── data/               # 数据集目录（git 忽略）
```

## 8. 故障排除

### Windows 打包常见问题

**问题 1：执行脚本提示权限不足**
```powershell
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser
```

**问题 2：缺少 VC++ 运行时**
- 安装 [Visual C++ Redistributable](https://learn.microsoft.com/zh-CN/cpp/windows/latest-supported-vc-redist)

**问题 3：打包过程很慢**
- 首次打包需要下载大量依赖，耐心等待

### 运行时问题

**问题：提示找不到数据目录**
- 确保可执行文件所在目录下有 `data/` 文件夹
- `data/` 内必须包含 `train/`、`val/`、`test/` 三个子目录
