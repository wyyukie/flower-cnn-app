import numpy as np
import torch
from sklearn.metrics import classification_report, confusion_matrix


@torch.no_grad()
def evaluate_on_test(model, test_loader, device):
    model.eval()
    all_labels = []
    all_preds = []
    all_probs = []
    all_images = []

    for images, labels in test_loader:
        images = images.to(device)
        logits = model(images)
        probs = torch.softmax(logits, dim=1)
        preds = probs.argmax(dim=1).cpu().numpy()

        all_labels.extend(labels.numpy().tolist())
        all_preds.extend(preds.tolist())
        all_probs.extend(probs.cpu().numpy().tolist())
        all_images.extend(images.cpu().numpy().tolist())

    y_true = np.array(all_labels, dtype=np.int64)
    y_pred = np.array(all_preds, dtype=np.int64)
    y_prob = np.array(all_probs, dtype=np.float32)
    x_img = np.array(all_images, dtype=np.float32)

    cm = confusion_matrix(y_true, y_pred)
    report = classification_report(y_true, y_pred, output_dict=True, zero_division=0)
    accuracy = float((y_true == y_pred).mean())

    return {
        "y_true": y_true,
        "y_pred": y_pred,
        "y_prob": y_prob,
        "images": x_img,
        "confusion_matrix": cm,
        "report": report,
        "accuracy": accuracy,
    }