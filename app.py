from pathlib import Path
from typing import Dict, List, Optional

import numpy as np
import streamlit as st
import torch

from data_loader import create_test_only_loader, create_train_only_loader
from model import FlowerCNN
from train import train_model


def _infer_class_names_from_data_root(data_root: str) -> List[str]:
    root = Path(data_root).expanduser()
    class_dirs = sorted([p.name for p in root.iterdir() if p.is_dir()])
    if len(class_dirs) == 2:
        return class_dirs
    return ["类别0", "类别1"]


def _get_all_models(models_dir: str = "runs") -> dict:
    models_path = Path(models_dir)
    if not models_path.exists():
        return {}
    return {p.name: str(p) for p in models_path.glob("*.pt")}


def _load_model(model_path: str, data_root: str, device: str):
    ckpt = torch.load(model_path, map_location=device)

    if isinstance(ckpt, dict) and "state_dict" in ckpt:
        state_dict = ckpt["state_dict"]
        class_names = ckpt.get("class_names") or _infer_class_names_from_data_root(data_root)
        img_size = int(ckpt.get("img_size", 128))
    else:
        state_dict = ckpt
        class_names = _infer_class_names_from_data_root(data_root)
        img_size = 128

    model = FlowerCNN(num_classes=2).to(device)
    model.load_state_dict(state_dict)
    model.eval()
    return model, class_names, img_size


def _list_data_folders(base_path: str) -> list:
    p = Path(base_path)
    if not p.exists():
        return []
    folders = [str(d) for d in p.iterdir() if d.is_dir()]
    return folders


st.set_page_config(page_title="花朵CNN", page_icon="🌸", layout="wide")

tab_train, tab_test = st.tabs(["📊 训练", "🔍 测试"])

with tab_train:
    st.header("模型训练")

    col_config, col_data = st.columns([1, 2])

    with col_config:
        st.subheader("配置参数")

        train_data_root = st.text_input(
            "训练数据集路径",
            value="./data/dataset_1",
            help="包含两个类别文件夹的目录路径"
        )

        if Path(train_data_root).expanduser().exists():
            available_folders = _list_data_folders(train_data_root)
            if available_folders:
                st.success(f"✅ 检测到 {len(available_folders)} 个类别: {[Path(f).name for f in available_folders]}")
            else:
                st.warning("⚠️ 未检测到类别文件夹，请确认路径下有两个类别文件夹")

        model_save_name = st.text_input("模型保存名称", value="model_1")
        epochs = st.slider("训练轮次 Epoch", min_value=1, max_value=60, value=15)
        batch_size = st.selectbox("批次大小", options=[8, 16, 32, 64], index=1)
        lr = st.selectbox("学习率", options=[1e-4, 3e-4, 1e-3, 3e-3], index=2)
        img_size = st.selectbox("图片尺寸", options=[64, 96, 128, 160, 224], index=2)
        use_cpu_only = st.checkbox("强制使用CPU", value=True)
        start_train_btn = st.button("🚀 开始训练")

    with col_data:
        if start_train_btn:
            try:
                root = Path(train_data_root).expanduser()
                device = "cpu" if use_cpu_only or not torch.cuda.is_available() else "cuda"

                train_loader, class_names = create_train_only_loader(
                    data_root=str(root), img_size=img_size, batch_size=batch_size
                )

                st.info(f"检测到类别：`{class_names[0]}` 与 `{class_names[1]}`，设备：`{device}`")

                model = FlowerCNN(num_classes=2).to(device)
                pbar = st.progress(0)
                status_box = st.empty()

                def _progress_cb(epoch, metrics):
                    pbar.progress(int(epoch / epochs * 100))
                    status_box.text(
                        f"第 {epoch}/{epochs} 轮 | 训练准确率: {metrics['train_acc']:.3f}"
                    )

                history = train_model(
                    model=model,
                    train_loader=train_loader,
                    val_loader=None,
                    epochs=epochs,
                    lr=lr,
                    device=device,
                    progress_callback=_progress_cb,
                )
                pbar.progress(100)
                st.success("训练完成！")

                metric_col1, metric_col2 = st.columns(2)
                metric_col1.metric("最终训练准确率", f"{history['train_acc'][-1] * 100:.2f}%")
                metric_col2.metric("最终训练 Loss", f"{history['train_loss'][-1]:.4f}")

                import matplotlib.pyplot as plt
                import matplotlib.font_manager as fm

                def _get_available_font():
                    available_fonts = [f.name for f in fm.fontManager.ttflist]
                    preferred_fonts = ['Microsoft YaHei', 'PingFang SC', 'Hiragino Sans GB', 'SimHei', 'DejaVu Sans']
                    for font in preferred_fonts:
                        if font in available_fonts:
                            return font
                    return 'DejaVu Sans'

                plt.rcParams['font.sans-serif'] = [_get_available_font()]
                plt.rcParams['axes.unicode_minus'] = False

                fig, axes = plt.subplots(1, 2, figsize=(12, 4))
                axes[0].plot(history["train_loss"], label="训练损失", color="blue")
                axes[0].set_title("损失曲线")
                axes[0].set_xlabel("轮次 (Epoch)")
                axes[0].legend()

                axes[1].plot(history["train_acc"], label="训练准确率", color="green")
                axes[1].set_title("准确率曲线")
                axes[1].set_xlabel("轮次 (Epoch)")
                axes[1].legend()

                fig.tight_layout()
                st.subheader("训练过程可视化")
                st.pyplot(fig)
                plt.close(fig)

                save_path = Path("runs")
                save_path.mkdir(exist_ok=True)
                model_file = save_path / f"{model_save_name}.pt"
                torch.save(
                    {
                        "state_dict": model.state_dict(),
                        "class_names": class_names,
                        "img_size": img_size,
                    },
                    model_file,
                )
                st.success(f"模型已保存到：`{model_file}`")

            except Exception as e:
                st.error(f"训练失败：{e}")
        else:
            st.info("👈 请配置训练参数，然后点击「开始训练」")
            st.markdown(
                """
                **数据集目录结构：**
                ```
                你的数据目录/
                  类别A/
                    图片1.jpg
                    图片2.jpg
                  类别B/
                    图片1.jpg
                    图片2.jpg
                ```
                """
            )

with tab_test:
    st.header("模型测试")

    col_model, col_test = st.columns([1, 2])

    with col_model:
        st.subheader("选择模型与测试集")

        models = _get_all_models("runs")
        if models:
            selected_model_name = st.selectbox("选择模型", options=list(models.keys()))
            model_path = models[selected_model_name]
        else:
            st.warning("未找到已保存的模型，请先训练模型")
            model_path = None

        uploaded_model_file = st.file_uploader(
            "或上传模型文件(.pt)",
            type=["pt"],
            help="上传已训练的模型文件"
        )
        if uploaded_model_file:
            import tempfile
            temp_dir = tempfile.mkdtemp()
            temp_model_path = Path(temp_dir) / uploaded_model_file.name
            with open(temp_model_path, "wb") as f:
                f.write(uploaded_model_file.getbuffer())
            model_path = str(temp_model_path)

        test_data_root = st.text_input(
            "测试数据集路径",
            value="./data/dataset_test",
            help="包含两个类别文件夹的目录路径"
        )

        if Path(test_data_root).expanduser().exists():
            available_folders = _list_data_folders(test_data_root)
            if available_folders:
                st.success(f"✅ 检测到 {len(available_folders)} 个类别: {[Path(f).name for f in available_folders]}")

        use_cpu_only_test = st.checkbox("强制使用CPU（测试）", value=True)
        start_test_btn = st.button("🔍 开始测试")

    with col_test:
        if start_test_btn:
            if model_path is None:
                st.error("请先选择或上传一个模型")
            else:
                try:
                    import matplotlib.pyplot as plt
                    from evaluate import evaluate_on_test
                    from utils import (
                        classification_table,
                        compute_heatmap,
                        overlay_heatmap,
                        plot_confusion_matrix,
                    )

                    device = "cpu" if use_cpu_only_test or not torch.cuda.is_available() else "cuda"

                    test_root = Path(test_data_root).expanduser()
                    class_dirs = [p for p in test_root.iterdir() if p.is_dir()]

                    if not class_dirs:
                        st.error(f"测试目录不存在或没有类别文件夹：{test_root}")
                    else:
                        class_names = _infer_class_names_from_data_root(str(test_root))

                        model, _, img_size = _load_model(model_path, str(test_root), device)

                        test_loader, _ = create_test_only_loader(
                            data_root=str(test_root),
                            img_size=img_size,
                            batch_size=32,
                        )

                        st.info(f"使用模型：`{model_path}` | 设备：`{device}` | 测试集图片数：{len(test_loader.dataset)}")

                        results = evaluate_on_test(model, test_loader, device=device)

                        metric_col1, metric_col2, metric_col3 = st.columns(3)
                        metric_col1.metric("测试集准确率", f"{results['accuracy'] * 100:.2f}%")
                        metric_col2.metric("正确预测数", f"{int(results['accuracy'] * len(results['y_true']))}/{len(results['y_true'])}")
                        metric_col3.metric("类别数", str(len(class_names)))

                        cm_fig = plot_confusion_matrix(results["confusion_matrix"], class_names)
                        st.pyplot(cm_fig)
                        plt.close(cm_fig)

                        report_df = classification_table(results["report"], class_names)
                        if not report_df.empty:
                            st.table(report_df)

                        st.markdown("---")
                        st.subheader("分类结果详情")

                        y_true = results["y_true"]
                        y_pred = results["y_pred"]
                        y_prob = results["y_prob"]
                        images = results["images"]

                        correct_mask = y_true == y_pred
                        wrong_mask = ~correct_mask

                        for class_idx, class_name in enumerate(class_names):
                            st.markdown(f"### 📷 {class_name}")

                            all_correct_idx = np.where(
                                (y_true == class_idx) & correct_mask
                            )[0]
                            all_wrong_idx = np.where(
                                (y_true == class_idx) & wrong_mask
                            )[0]

                            class_correct_idx = all_correct_idx[:5]
                            class_wrong_idx = all_wrong_idx[:5]

                            if len(class_correct_idx) > 0:
                                st.markdown(f"**✅ 正确分类**（显示前5张）")
                                num_cols = min(5, len(class_correct_idx))
                                cols = st.columns(num_cols)
                                for i, idx in enumerate(class_correct_idx):
                                    img = images[idx]
                                    img_display = np.transpose(img, (1, 2, 0))
                                    img_display = (img_display - img_display.min()) / (img_display.max() - img_display.min() + 1e-8)

                                    input_tensor = torch.from_numpy(img).unsqueeze(0).to(device)
                                    heatmap = compute_heatmap(model, input_tensor, device)
                                    heatmap_overlay = overlay_heatmap(heatmap, img)

                                    cols[i].image(img_display, caption=f"真实: {class_names[y_true[idx]]}")
                                    cols[i].image(heatmap_overlay, caption="注意力热力图")
                                    cols[i].caption(f"置信度: {y_prob[idx].max():.2%}")

                                if len(all_correct_idx) > 5:
                                    remaining_correct = all_correct_idx[5:]
                                    with st.expander(f"展开更多正确分类（还有 {len(remaining_correct)} 张）", expanded=False):
                                        for i in range(0, len(remaining_correct), 5):
                                            batch = remaining_correct[i:i+5]
                                            num_cols = len(batch)
                                            cols = st.columns(num_cols)
                                            for j, idx in enumerate(batch):
                                                img = images[idx]
                                                img_display = np.transpose(img, (1, 2, 0))
                                                img_display = (img_display - img_display.min()) / (img_display.max() - img_display.min() + 1e-8)

                                                input_tensor = torch.from_numpy(img).unsqueeze(0).to(device)
                                                heatmap = compute_heatmap(model, input_tensor, device)
                                                heatmap_overlay = overlay_heatmap(heatmap, img)

                                                cols[j].image(img_display, caption=f"真实: {class_names[y_true[idx]]}")
                                                cols[j].image(heatmap_overlay, caption="注意力热力图")
                                                cols[j].caption(f"置信度: {y_prob[idx].max():.2%}")

                            if len(class_wrong_idx) > 0:
                                st.markdown(f"**❌ 错误分类**（显示前5张）")
                                num_cols = min(5, len(class_wrong_idx))
                                cols = st.columns(num_cols)
                                for i, idx in enumerate(class_wrong_idx):
                                    img = images[idx]
                                    img_display = np.transpose(img, (1, 2, 0))
                                    img_display = (img_display - img_display.min()) / (img_display.max() - img_display.min() + 1e-8)

                                    input_tensor = torch.from_numpy(img).unsqueeze(0).to(device)
                                    heatmap = compute_heatmap(model, input_tensor, device)
                                    heatmap_overlay = overlay_heatmap(heatmap, img)

                                    cols[i].image(img_display, caption=f"真实: {class_names[y_true[idx]]}")
                                    cols[i].image(heatmap_overlay, caption=f"预测: {class_names[y_pred[idx]]}")
                                    cols[i].caption(f"置信度: {y_prob[idx].max():.2%}")

                                if len(all_wrong_idx) > 5:
                                    remaining_wrong = all_wrong_idx[5:]
                                    with st.expander(f"展开更多错误分类（还有 {len(remaining_wrong)} 张）", expanded=False):
                                        for i in range(0, len(remaining_wrong), 5):
                                            batch = remaining_wrong[i:i+5]
                                            num_cols = len(batch)
                                            cols = st.columns(num_cols)
                                            for j, idx in enumerate(batch):
                                                img = images[idx]
                                                img_display = np.transpose(img, (1, 2, 0))
                                                img_display = (img_display - img_display.min()) / (img_display.max() - img_display.min() + 1e-8)

                                                input_tensor = torch.from_numpy(img).unsqueeze(0).to(device)
                                                heatmap = compute_heatmap(model, input_tensor, device)
                                                heatmap_overlay = overlay_heatmap(heatmap, img)

                                                cols[j].image(img_display, caption=f"真实: {class_names[y_true[idx]]}")
                                                cols[j].image(heatmap_overlay, caption=f"预测: {class_names[y_pred[idx]]}")
                                                cols[j].caption(f"置信度: {y_prob[idx].max():.2%}")

                            if len(all_correct_idx) == 0 and len(all_wrong_idx) == 0:
                                st.info(f"✅ {class_name} 没有分类错误的样本")

                except Exception as e:
                    st.error(f"测试失败：{e}")
        else:
            st.info("👈 请选择模型和测试集，然后点击「开始测试」")