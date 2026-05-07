import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def plot_training_curves(history: dict):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))

    epochs = list(range(1, len(history["train_loss"]) + 1))
    axes[0].plot(epochs, history["train_loss"], label="Train Loss")
    axes[0].plot(epochs, history["val_loss"], label="Val Loss")
    axes[0].set_title("Loss Curve")
    axes[0].set_xlabel("Epoch")
    axes[0].legend()

    axes[1].plot(epochs, history["train_acc"], label="Train Acc")
    axes[1].plot(epochs, history["val_acc"], label="Val Acc")
    axes[1].set_title("Accuracy Curve")
    axes[1].set_xlabel("Epoch")
    axes[1].legend()

    fig.tight_layout()
    return fig


def plot_confusion_matrix(cm, class_names):
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=class_names,
        yticklabels=class_names,
        ax=ax,
    )
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_title("Confusion Matrix")
    fig.tight_layout()
    return fig


def classification_table(report_dict, class_names):
    rows = []
    for cls in class_names:
        if cls in report_dict:
            rows.append(
                {
                    "class": cls,
                    "precision": report_dict[cls]["precision"],
                    "recall": report_dict[cls]["recall"],
                    "f1-score": report_dict[cls]["f1-score"],
                }
            )
    return pd.DataFrame(rows)
