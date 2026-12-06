"""Dataset preparation, class-alignment checks, EDA plotting, and PyTorch Datasets."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from PIL import Image
import torch
from torch.utils.data import Dataset
from torchvision import transforms

IMAGE_SIZE = 224
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def get_eval_transform(image_size: int = IMAGE_SIZE) -> transforms.Compose:
    """Return deterministic preprocessing transform for validation, test, and inference."""
    return transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.ToTensor(),
        transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
    ])


def get_tta_transforms(image_size: int = IMAGE_SIZE) -> List[transforms.Compose]:
    """Return 3 lightweight test-time augmentation views (original, h-flip, center-zoom)."""
    zoom_size = int(image_size * 1.12)
    return [
        get_eval_transform(image_size),
        transforms.Compose([
            transforms.Resize((image_size, image_size)),
            transforms.RandomHorizontalFlip(p=1.0),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]),
        transforms.Compose([
            transforms.Resize((zoom_size, zoom_size)),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        ]),
    ]


def get_train_transform(image_size: int = IMAGE_SIZE) -> transforms.Compose:
    """Return strongly regularized data-augmented transform for training."""
    return transforms.Compose([
        transforms.RandomResizedCrop(image_size, scale=(0.68, 1.0), ratio=(0.82, 1.18)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.2),
        transforms.RandomRotation(degrees=25),
        transforms.TrivialAugmentWide(num_magnitude_bins=15),
        transforms.ToTensor(),
        transforms.Normalize(mean=IMAGENET_MEAN, std=IMAGENET_STD),
        transforms.RandomErasing(p=0.15, scale=(0.02, 0.12)),
    ])


def scan_split_counts(split_dir: Path) -> Dict[str, List[Path]]:
    """Return mapping of class_name -> sorted list of valid image Paths inside split_dir."""
    class_files: Dict[str, List[Path]] = {}
    if not split_dir.exists():
        raise FileNotFoundError(f"Split directory not found: {split_dir}")
    for entry in sorted(split_dir.iterdir(), key=lambda p: p.name.lower()):
        if not entry.is_dir():
            continue
        files = sorted(
            f for f in entry.iterdir()
            if f.is_file() and f.suffix.lower() in VALID_EXTENSIONS
        )
        class_files[entry.name] = files
    return class_files


def prepare_plantdoc_splits(
    data_dir: Path,
    outputs_dir: Path,
    val_ratio: float = 0.15,
    seed: int = 42,
) -> Tuple[List[str], List[Tuple[Path, int]], List[Tuple[Path, int]], List[Tuple[Path, int]], Dict]:
    """Align train/test classes, create stratified train/val split, and generate EDA outputs."""
    from sklearn.model_selection import StratifiedShuffleSplit

    train_raw = scan_split_counts(data_dir / "train")
    test_raw = scan_split_counts(data_dir / "test")

    train_only = sorted(set(train_raw.keys()) - set(test_raw.keys()))
    test_only = sorted(set(test_raw.keys()) - set(train_raw.keys()))
    canonical_classes = sorted(set(train_raw.keys()) & set(test_raw.keys()))
    class_to_idx = {cls_name: idx for idx, cls_name in enumerate(canonical_classes)}

    all_train_paths: List[Path] = []
    all_train_labels: List[int] = []
    for cls_name in canonical_classes:
        idx = class_to_idx[cls_name]
        for fpath in train_raw[cls_name]:
            all_train_paths.append(fpath)
            all_train_labels.append(idx)

    splitter = StratifiedShuffleSplit(n_splits=1, test_size=val_ratio, random_state=seed)
    train_indices, val_indices = next(splitter.split(all_train_paths, all_train_labels))

    train_samples = [(all_train_paths[i], all_train_labels[i]) for i in train_indices]
    val_samples = [(all_train_paths[i], all_train_labels[i]) for i in val_indices]

    test_samples: List[Tuple[Path, int]] = []
    for cls_name in canonical_classes:
        idx = class_to_idx[cls_name]
        for fpath in test_raw[cls_name]:
            test_samples.append((fpath, idx))

    per_class_counts = {
        cls_name: {
            "train_total": len(train_raw[cls_name]),
            "test": len(test_raw[cls_name]),
        }
        for cls_name in canonical_classes
    }
    excluded_classes = {
        cls_name: {"train": len(train_raw.get(cls_name, [])), "test": len(test_raw.get(cls_name, []))}
        for cls_name in (train_only + test_only)
    }

    eda_summary = {
        "dataset_name": "PlantDoc (Cropped Leaf Classification)",
        "num_classes": len(canonical_classes),
        "classes": canonical_classes,
        "train_split_count": len(train_samples),
        "val_split_count": len(val_samples),
        "test_split_count": len(test_samples),
        "total_used_images": len(train_samples) + len(val_samples) + len(test_samples),
        "excluded_unmatched_classes": excluded_classes,
        "per_class_counts": per_class_counts,
    }

    outputs_dir.mkdir(parents=True, exist_ok=True)
    with open(outputs_dir / "eda_summary.json", "w", encoding="utf-8") as f:
        json.dump(eda_summary, f, indent=2)

    _save_eda_plot(canonical_classes, per_class_counts, outputs_dir / "eda_class_distribution.png")
    return canonical_classes, train_samples, val_samples, test_samples, eda_summary


def _save_eda_plot(
    classes: Sequence[str],
    per_class_counts: Dict[str, Dict[str, int]],
    save_path: Path,
) -> None:
    """Save horizontal bar chart of PlantDoc train vs test image counts."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    train_counts = [per_class_counts[c]["train_total"] for c in classes]
    test_counts = [per_class_counts[c]["test"] for c in classes]
    y = np.arange(len(classes))

    fig, ax = plt.subplots(figsize=(11, 9))
    ax.barh(y - 0.18, train_counts, height=0.36, label="Train (+Val)", color="#2e7d32")
    ax.barh(y + 0.18, test_counts, height=0.36, label="Held-Out Test", color="#f9a825")
    ax.set_yticks(y)
    ax.set_yticklabels(classes, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("Number of Images")
    ax.set_title("PlantDoc Dataset — Class Distribution Across 27 Canonical Classes")
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(save_path, dpi=160)
    plt.close(fig)


class InMemoryPlantDataset(Dataset):
    """Pre-resized in-memory RGB dataset for fast CPU training and deterministic evaluation."""

    def __init__(
        self,
        samples: Sequence[Tuple[Path, int]],
        transform: Optional[transforms.Compose] = None,
        preload_size: int = 256,
    ) -> None:
        self.samples = list(samples)
        self.transform = transform
        self.preload_size = preload_size
        self.images: List[Image.Image] = []
        for path, _ in self.samples:
            with Image.open(path) as img:
                rgb = img.convert("RGB")
                rgb = rgb.resize((preload_size, preload_size), Image.Resampling.BILINEAR)
                self.images.append(rgb)

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int) -> Tuple[torch.Tensor, int]:
        img = self.images[idx]
        _, label = self.samples[idx]
        if self.transform is not None:
            tensor = self.transform(img)
        else:
            tensor = get_eval_transform()(img)
        return tensor, label
