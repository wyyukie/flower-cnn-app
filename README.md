# Flower CNN Learning App

一个面向学习卷积神经网络的本地教学工具，用于区分两种花。

## 1. 安装依赖

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. 准备数据集目录

```text
sample_data/
  train/
    rose/
    tulip/
  val/
    rose/
    tulip/
  test/
    rose/
    tulip/
```

你也可以使用任意两类花，只要保持 `train/val/test` 三层和两类子目录。

## 3. 启动应用

```bash
streamlit run app.py
```

或使用统一入口（和打包版一致）：

```bash
python launcher.py
```

## 4. 功能

- 自定义训练参数：Epoch / Batch Size / Learning Rate / 图片尺寸
- 训练过程可视化：Loss 与 Accuracy 曲线
- 测试集可视化：混淆矩阵、分类指标表、样本预测与错误样本展示
- 自动保存模型到 `runs/flower_cnn_latest.pt`

## 5. 打包为“免配置可执行程序”

说明：不能做到“一份文件在所有系统都通用”。常见做法是**每个系统分别打包**：
- macOS 生成一个可执行文件
- Windows 生成一个 `.exe`
- Linux 生成一个 Linux 可执行文件（如需要可再加）

### macOS 打包

```bash
chmod +x build_macos.sh
./build_macos.sh
```

输出：`dist/FlowerCNNLab`

### Windows 打包（在 Windows 机器上执行）

```powershell
powershell -ExecutionPolicy Bypass -File .\build_windows.ps1
```

输出：`dist\FlowerCNNLab.exe`

### 分发给学生

- 把可执行文件和 `sample_data` 一起打包给学生即可
- 学生无需安装 Python、pip、torch、streamlit
