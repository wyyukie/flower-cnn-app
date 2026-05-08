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


def _resize_heatmap(heatmap, target_h, target_w):
    """用纯numpy实现热图缩放"""
    h, w = heatmap.shape
    if h == 0 or w == 0:
        return np.zeros((target_h, target_w), dtype=np.float32)
    
    # 简单的最近邻插值
    result = np.zeros((target_h, target_w), dtype=np.float32)
    y_ratio = h / target_h
    x_ratio = w / target_w
    
    for y in range(target_h):
        for x in range(target_w):
            src_y = int(y * y_ratio)
            src_x = int(x * x_ratio)
            src_y = min(max(src_y, 0), h - 1)
            src_x = min(max(src_x, 0), w - 1)
            result[y, x] = heatmap[src_y, src_x]
    
    return result


def overlay_heatmap(heatmap, image, alpha=0.4):
    import matplotlib.pyplot as plt
    from matplotlib import cm

    img = np.transpose(image, (1, 2, 0)).astype(np.float32)
    img = (img - img.min()) / (img.max() - img.min() + 1e-8)

    # 调整热力图大小
    h, w = img.shape[:2]
    heatmap_resized = _resize_heatmap(heatmap, h, w)
    
    # 使用matplotlib的colormap着色
    colormap = cm.get_cmap('jet')
    heatmap_colored = colormap(heatmap_resized)[:, :, :3]  # 取RGB通道

    # 叠加
    overlayed = (1 - alpha) * img + alpha * heatmap_colored
    overlayed = np.clip(overlayed, 0, 1).astype(np.float32)

    return overlayed

