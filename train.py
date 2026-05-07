from typing import Callable, Dict, Optional

import torch
import torch.nn as nn


def _run_one_epoch(model, loader, criterion, optimizer, device):
    model.train()
    total_loss, total_correct, total_count = 0.0, 0, 0

    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        optimizer.zero_grad()
        logits = model(images)
        loss = criterion(logits, labels)
        loss.backward()
        optimizer.step()

        total_loss += loss.item() * images.size(0)
        total_correct += (logits.argmax(dim=1) == labels).sum().item()
        total_count += images.size(0)

    return total_loss / total_count, total_correct / total_count


@torch.no_grad()
def _evaluate(model, loader, criterion, device):
    model.eval()
    total_loss, total_correct, total_count = 0.0, 0, 0

    for images, labels in loader:
        images, labels = images.to(device), labels.to(device)
        logits = model(images)
        loss = criterion(logits, labels)

        total_loss += loss.item() * images.size(0)
        total_correct += (logits.argmax(dim=1) == labels).sum().item()
        total_count += images.size(0)

    return total_loss / total_count, total_correct / total_count


def train_model(
    model,
    train_loader,
    val_loader,
    epochs: int,
    lr: float,
    device: str,
    progress_callback: Optional[Callable[[int, Dict], None]] = None,
):
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    history = {
        "train_loss": [],
        "train_acc": [],
        "val_loss": [],
        "val_acc": [],
    }

    for epoch in range(1, epochs + 1):
        train_loss, train_acc = _run_one_epoch(
            model, train_loader, criterion, optimizer, device
        )
        history["train_loss"].append(train_loss)
        history["train_acc"].append(train_acc)

        if val_loader is not None:
            val_loss, val_acc = _evaluate(model, val_loader, criterion, device)
            history["val_loss"].append(val_loss)
            history["val_acc"].append(val_acc)
        else:
            history["val_loss"].append(None)
            history["val_acc"].append(None)

        if progress_callback:
            metrics = {"train_loss": train_loss, "train_acc": train_acc}
            if val_loader is not None:
                metrics["val_loss"] = val_loss
                metrics["val_acc"] = val_acc
            progress_callback(epoch, metrics)

    return history