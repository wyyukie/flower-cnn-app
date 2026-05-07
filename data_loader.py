from pathlib import Path
from typing import Tuple

import numpy as np
import torch
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, transforms


def _build_transform(img_size: int, train: bool):
    if train:
        return transforms.Compose(
            [
                transforms.Resize((img_size, img_size)),
                transforms.RandomHorizontalFlip(),
                transforms.RandomRotation(12),
                transforms.ToTensor(),
            ]
        )
    return transforms.Compose([transforms.Resize((img_size, img_size)), transforms.ToTensor()])


def create_train_only_loader(
    data_root: str,
    img_size: int,
    batch_size: int,
    num_workers: int = 0,
) -> Tuple[DataLoader, list]:
    root = Path(data_root)
    class_dirs = sorted([p for p in root.iterdir() if p.is_dir()])

    if len(class_dirs) != 2:
        raise ValueError(f"需要恰好2个类别文件夹，找到 {len(class_dirs)} 个: {[d.name for d in class_dirs]}")

    class_names = [d.name for d in class_dirs]

    train_ds = datasets.ImageFolder(root, transform=_build_transform(img_size, train=True))

    train_loader = DataLoader(
        train_ds, batch_size=batch_size, shuffle=True, num_workers=num_workers
    )

    return train_loader, class_names


def create_test_only_loader(
    data_root: str,
    img_size: int,
    batch_size: int,
    num_workers: int = 0,
) -> Tuple[DataLoader, list]:
    root = Path(data_root)
    class_dirs = sorted([p for p in root.iterdir() if p.is_dir()])

    if len(class_dirs) != 2:
        raise ValueError(f"需要恰好2个类别文件夹，找到 {len(class_dirs)} 个: {[d.name for d in class_dirs]}")

    class_names = [d.name for d in class_dirs]

    test_ds = datasets.ImageFolder(root, transform=_build_transform(img_size, train=False))

    test_loader = DataLoader(
        test_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers
    )

    return test_loader, class_names


def create_data_loaders_from_folder(
    data_root: str,
    img_size: int,
    batch_size: int,
    val_ratio: float = 0.2,
    test_ratio: float = 0.2,
    num_workers: int = 0,
    random_seed: int = 42,
) -> Tuple[DataLoader, DataLoader, DataLoader, list]:
    root = Path(data_root)
    class_dirs = sorted([p for p in root.iterdir() if p.is_dir()])

    if len(class_dirs) != 2:
        raise ValueError(f"需要恰好2个类别文件夹，找到 {len(class_dirs)} 个: {[d.name for d in class_dirs]}")

    class_names = [d.name for d in class_dirs]

    full_dataset = datasets.ImageFolder(root, transform=_build_transform(img_size, train=False))

    targets = full_dataset.targets
    indices = list(range(len(full_dataset)))

    train_indices, temp_indices = train_test_split(
        indices, test_size=(val_ratio + test_ratio), stratify=targets, random_state=random_seed
    )
    val_ratio_adjusted = val_ratio / (val_ratio + test_ratio)
    val_indices, test_indices = train_test_split(
        temp_indices,
        test_size=(1 - val_ratio_adjusted),
        stratify=[targets[i] for i in temp_indices],
        random_state=random_seed,
    )

    train_dataset = Subset(full_dataset, train_indices)
    val_dataset = Subset(full_dataset, val_indices)
    test_dataset = Subset(full_dataset, test_indices)

    train_dataset.dataset = datasets.ImageFolder(root, transform=_build_transform(img_size, train=True))

    train_loader = DataLoader(
        train_dataset, batch_size=batch_size, shuffle=True, num_workers=num_workers
    )
    val_loader = DataLoader(
        val_dataset, batch_size=batch_size, shuffle=False, num_workers=num_workers
    )
    test_loader = DataLoader(
        test_dataset, batch_size=batch_size, shuffle=False, num_workers=num_workers
    )

    return train_loader, val_loader, test_loader, class_names


def create_data_loaders(
    data_root: str,
    img_size: int,
    batch_size: int,
    num_workers: int = 0,
) -> Tuple[DataLoader, DataLoader, DataLoader, list]:
    root = Path(data_root)
    train_dir = root / "train"
    val_dir = root / "val"
    test_dir = root / "test"

    if train_dir.exists() and val_dir.exists() and test_dir.exists():
        train_ds = datasets.ImageFolder(train_dir, transform=_build_transform(img_size, train=True))
        val_ds = datasets.ImageFolder(val_dir, transform=_build_transform(img_size, train=False))
        test_ds = datasets.ImageFolder(test_dir, transform=_build_transform(img_size, train=False))
        class_names = train_ds.classes

        if len(class_names) != 2:
            raise ValueError(f"需要恰好2个类别，找到 {len(class_names)} 个: {class_names}")

        train_loader = DataLoader(
            train_ds, batch_size=batch_size, shuffle=True, num_workers=num_workers
        )
        val_loader = DataLoader(
            val_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers
        )
        test_loader = DataLoader(
            test_ds, batch_size=batch_size, shuffle=False, num_workers=num_workers
        )
        return train_loader, val_loader, test_loader, class_names
    else:
        return create_data_loaders_from_folder(data_root, img_size, batch_size, num_workers=num_workers)