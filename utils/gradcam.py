import numpy as np
import torch
import torch.nn.functional as F


def compute_heatmap(model, input_tensor, device):
    model.eval()

    features = None
    gradients = None

    def save_features(module, input, output):
        nonlocal features
        features = output.detach()

    def save_gradients(module, grad_input, grad_output):
        nonlocal gradients
        gradients = grad_output[0].detach()

    target_layer = None
    for name, module in model.named_modules():
        if isinstance(module, torch.nn.Conv2d):
            target_layer = module

    if target_layer is None:
        return np.zeros((8, 8), dtype=np.float32)

    target_layer.register_forward_hook(save_features)
    target_layer.register_full_backward_hook(save_gradients)

    output = model(input_tensor)
    pred_class = output.argmax(dim=1).item()

    model.zero_grad()
    one_hot = torch.zeros_like(output)
    one_hot[0, pred_class] = 1.0
    output.backward(gradient=one_hot)

    if features is None or gradients is None:
        return np.zeros((8, 8), dtype=np.float32)

    weights = gradients.mean(dim=(2, 3), keepdim=True)
    cam = (weights * features).sum(dim=1, keepdim=True)
    cam = F.relu(cam)

    cam = cam.squeeze().cpu().numpy().astype(np.float32)
    if cam.max() > 0:
        cam = cam / cam.max()

    return cam


def overlay_heatmap(heatmap, image, alpha=0.4):
    import cv2

    img = np.transpose(image, (1, 2, 0)).astype(np.float32)
    img = (img - img.min()) / (img.max() - img.min() + 1e-8)

    heatmap_resized = cv2.resize(heatmap.astype(np.float32), (img.shape[1], img.shape[0]))

    heatmap_colored = cv2.applyColorMap(
        np.uint8(255 * np.clip(heatmap_resized, 0, 1)), cv2.COLORMAP_JET
    )
    heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0

    overlayed = (1 - alpha) * img + alpha * heatmap_colored
    overlayed = np.clip(overlayed, 0, 1).astype(np.float32)

    return overlayed