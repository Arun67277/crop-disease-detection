"""Training and evaluation pipeline for AgroSense (Custom CNN, MobileNetV2, EfficientNet-B0, ConvNeXt-Tiny, Ensemble)."""

from __future__ import annotations

import argparse
import copy
import json
import random
import time
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

from src.dataset import (
    IMAGE_SIZE,
    InMemoryPlantDataset,
    get_eval_transform,
    get_train_transform,
    get_tta_transforms,
    prepare_plantdoc_splits,
)
from src.models import (
    CustomCNN,
    build_convnext_tiny,
    build_efficientnet_b0,
    build_mobilenet_v2,
    build_model,
)

CNN_IMAGE_SIZE = 128


def set_seed(seed: int = 42) -> None:
    """Set deterministic random seeds for reproducibility."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def compute_smoothed_class_weights(
    samples: Sequence[Tuple[Path, int]],
    num_classes: int,
) -> torch.Tensor:
    """Compute inverse square-root class weights normalized to mean 1.0."""
    counts = np.zeros(num_classes, dtype=np.float64)
    for _, label in samples:
        counts[label] += 1.0
    counts = np.maximum(counts, 1.0)
    weights = 1.0 / np.sqrt(counts)
    weights = weights / weights.mean()
    return torch.tensor(weights, dtype=torch.float32)


def run_epoch(
    model: nn.Module,
    loader: DataLoader,
    criterion: nn.Module,
    device: torch.device,
    optimizer: torch.optim.Optimizer | None = None,
) -> Tuple[float, float]:
    """Run one training or evaluation epoch and return (avg_loss, accuracy)."""
    is_train = optimizer is not None
    model.train(is_train)

    total_loss = 0.0
    correct = 0
    total = 0

    with torch.set_grad_enabled(is_train):
        for images, labels in loader:
            images = images.to(device)
            labels = labels.to(device)

            if is_train:
                optimizer.zero_grad()

            logits = model(images)
            loss = criterion(logits, labels)

            if is_train:
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=2.0)
                optimizer.step()

            batch_size = labels.size(0)
            total_loss += loss.item() * batch_size
            preds = logits.argmax(dim=1)
            correct += (preds == labels).sum().item()
            total += batch_size

    return total_loss / max(total, 1), correct / max(total, 1)


def predict_probs_tta(
    model: nn.Module,
    eval_ds: InMemoryPlantDataset,
    image_size: int,
    device: torch.device,
) -> Tuple[torch.Tensor, torch.Tensor]:
    """Return (N x C softmax probs, N labels) using 3-view TTA."""
    model.eval()
    tta_transforms = get_tta_transforms(image_size)
    probs_list: List[torch.Tensor] = []
    labels_list: List[int] = []
    with torch.no_grad():
        for idx, img in enumerate(eval_ds.images):
            _, label = eval_ds.samples[idx]
            batch = torch.stack([t(img) for t in tta_transforms], dim=0).to(device)
            logits = model(batch)
            probs = torch.softmax(logits, dim=1).mean(dim=0).cpu()
            probs_list.append(probs)
            labels_list.append(label)
    return torch.stack(probs_list, dim=0), torch.tensor(labels_list, dtype=torch.long)


def metrics_from_probs(
    probs: torch.Tensor,
    labels: torch.Tensor,
    classes: Sequence[str],
) -> Tuple[Dict, np.ndarray]:
    """Compute full classification metrics and confusion matrix from probability matrix."""
    all_preds = probs.argmax(dim=1).tolist()
    all_labels = labels.tolist()

    acc = float(accuracy_score(all_labels, all_preds))
    p_macro, r_macro, f1_macro, _ = precision_recall_fscore_support(
        all_labels, all_preds, average="macro", zero_division=0
    )
    p_weighted, r_weighted, f1_weighted, _ = precision_recall_fscore_support(
        all_labels, all_preds, average="weighted", zero_division=0
    )
    report = classification_report(
        all_labels,
        all_preds,
        target_names=list(classes),
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(all_labels, all_preds, labels=list(range(len(classes))))

    metrics = {
        "accuracy": round(acc, 4),
        "macro_precision": round(float(p_macro), 4),
        "macro_recall": round(float(r_macro), 4),
        "macro_f1": round(float(f1_macro), 4),
        "weighted_precision": round(float(p_weighted), 4),
        "weighted_recall": round(float(r_weighted), 4),
        "weighted_f1": round(float(f1_weighted), 4),
        "num_test_samples": len(all_labels),
        "per_class_report": report,
    }
    return metrics, cm


def evaluate_with_tta(
    model: nn.Module,
    test_samples: Sequence[Tuple[Path, int]],
    classes: Sequence[str],
    image_size: int,
    device: torch.device,
) -> Tuple[Dict, np.ndarray, torch.Tensor, torch.Tensor]:
    """Evaluate a model on test_samples using 3-view TTA and return metrics, cm, probs, labels."""
    eval_ds = InMemoryPlantDataset(test_samples, transform=None, preload_size=max(256, image_size + 32))
    probs, labels = predict_probs_tta(model, eval_ds, image_size, device)
    metrics, cm = metrics_from_probs(probs, labels, classes)
    return metrics, cm, probs, labels


def train_custom_cnn(
    train_loader: DataLoader,
    val_loader: DataLoader,
    num_classes: int,
    class_weights: torch.Tensor,
    device: torch.device,
    epochs: int = 8,
) -> Tuple[nn.Module, Dict[str, List[float]], float]:
    """Train the baseline CustomCNN model from scratch."""
    model = CustomCNN(num_classes=num_classes).to(device)
    criterion = nn.CrossEntropyLoss(weight=class_weights.to(device), label_smoothing=0.05)
    optimizer = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(epochs, 1))

    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}
    best_val_acc = -1.0
    best_state = copy.deepcopy(model.state_dict())

    for epoch in range(1, epochs + 1):
        t0 = time.perf_counter()
        tr_loss, tr_acc = run_epoch(model, train_loader, criterion, device, optimizer)
        val_loss, val_acc = run_epoch(model, val_loader, criterion, device, optimizer=None)
        scheduler.step()

        history["train_loss"].append(round(tr_loss, 4))
        history["val_loss"].append(round(val_loss, 4))
        history["train_acc"].append(round(tr_acc, 4))
        history["val_acc"].append(round(val_acc, 4))

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_state = copy.deepcopy(model.state_dict())

        print(
            f"[CustomCNN] Epoch {epoch:02d}/{epochs:02d} ({time.perf_counter() - t0:.1f}s) | "
            f"train_loss={tr_loss:.4f} train_acc={tr_acc:.3f} | "
            f"val_loss={val_loss:.4f} val_acc={val_acc:.3f}",
            flush=True,
        )

    model.load_state_dict(best_state)
    return model, history, best_val_acc


def _extract_backbone_embeddings(
    model: nn.Module,
    loader: DataLoader,
    device: torch.device,
    passes: int = 1,
    keep_spatial_singleton: bool = False,
) -> Tuple[torch.Tensor, torch.Tensor]:
    """Extract pooled backbone embeddings without tracking gradients."""
    model.eval()
    feats_list: List[torch.Tensor] = []
    labels_list: List[torch.Tensor] = []
    with torch.no_grad():
        for _ in range(passes):
            for images, labels in loader:
                images = images.to(device)
                x = model.features(images)
                x = nn.functional.adaptive_avg_pool2d(x, (1, 1))
                if not keep_spatial_singleton:
                    x = x.flatten(1)
                feats_list.append(x.cpu())
                labels_list.append(labels)
    return torch.cat(feats_list, dim=0), torch.cat(labels_list, dim=0)


def _train_transfer_model(
    arch_label: str,
    model: nn.Module,
    unfreeze_from_idx: int,
    train_loader: DataLoader,
    val_loader: DataLoader,
    class_weights: torch.Tensor,
    device: torch.device,
    embed_passes: int,
    head_epochs: int,
    finetune_epochs: int,
    keep_spatial_singleton: bool = False,
) -> Tuple[nn.Module, Dict[str, List[float]], float]:
    """Two-stage transfer learning: multi-pass cached-embedding head warmup + upper-block fine-tuning."""
    criterion = nn.CrossEntropyLoss(weight=class_weights.to(device), label_smoothing=0.05)
    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": []}
    best_val_acc = -1.0
    best_state = copy.deepcopy(model.state_dict())

    t_ext = time.perf_counter()
    print(f"[{arch_label}] Extracting {embed_passes}x augmented ImageNet embeddings...", flush=True)
    tr_feats, tr_labels = _extract_backbone_embeddings(
        model, train_loader, device, passes=embed_passes, keep_spatial_singleton=keep_spatial_singleton
    )
    val_feats, val_labels = _extract_backbone_embeddings(
        model, val_loader, device, passes=1, keep_spatial_singleton=keep_spatial_singleton
    )
    print(
        f"[{arch_label}] Extracted {len(tr_feats)} train & {len(val_feats)} val embeddings "
        f"in {time.perf_counter() - t_ext:.1f}s",
        flush=True,
    )

    feat_train_loader = DataLoader(TensorDataset(tr_feats, tr_labels), batch_size=64, shuffle=True)
    feat_val_loader = DataLoader(TensorDataset(val_feats, val_labels), batch_size=64, shuffle=False)

    head_optimizer = torch.optim.AdamW(model.classifier.parameters(), lr=1.5e-3, weight_decay=2e-4)
    head_scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(head_optimizer, T_max=max(head_epochs, 1))

    for _ in range(head_epochs):
        model.classifier.train(True)
        tr_loss, tr_correct, tr_total = 0.0, 0, 0
        for bx, by in feat_train_loader:
            bx, by = bx.to(device), by.to(device)
            head_optimizer.zero_grad()
            logits = model.classifier(bx)
            loss = criterion(logits, by)
            loss.backward()
            head_optimizer.step()
            tr_loss += loss.item() * by.size(0)
            tr_correct += (logits.argmax(1) == by).sum().item()
            tr_total += by.size(0)
        head_scheduler.step()

        model.classifier.eval()
        val_loss, val_correct, val_total = 0.0, 0, 0
        with torch.no_grad():
            for bx, by in feat_val_loader:
                bx, by = bx.to(device), by.to(device)
                logits = model.classifier(bx)
                loss = criterion(logits, by)
                val_loss += loss.item() * by.size(0)
                val_correct += (logits.argmax(1) == by).sum().item()
                val_total += by.size(0)

        val_acc = val_correct / max(val_total, 1)
        history["train_loss"].append(round(tr_loss / max(tr_total, 1), 4))
        history["val_loss"].append(round(val_loss / max(val_total, 1), 4))
        history["train_acc"].append(round(tr_correct / max(tr_total, 1), 4))
        history["val_acc"].append(round(val_acc, 4))

        if val_acc > best_val_acc:
            best_val_acc = val_acc
            best_state = copy.deepcopy(model.state_dict())

    print(f"[{arch_label}-Head] Completed {head_epochs} epochs | best_val_acc={best_val_acc:.3f}", flush=True)
    model.load_state_dict(best_state)

    if finetune_epochs > 0:
        for param in model.features.parameters():
            param.requires_grad = False
        backbone_params = []
        for idx, block in enumerate(model.features):
            if idx >= unfreeze_from_idx:
                for param in block.parameters():
                    param.requires_grad = True
                    backbone_params.append(param)
        for param in model.classifier.parameters():
            param.requires_grad = True

        ft_optimizer = torch.optim.AdamW(
            [
                {"params": backbone_params, "lr": 1.5e-4},
                {"params": list(model.classifier.parameters()), "lr": 4e-4},
            ],
            weight_decay=1e-4,
        )
        ft_scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
            ft_optimizer, T_max=max(finetune_epochs, 1)
        )

        for step in range(1, finetune_epochs + 1):
            t0 = time.perf_counter()
            tr_loss, tr_acc = run_epoch(model, train_loader, criterion, device, ft_optimizer)
            val_loss, val_acc = run_epoch(model, val_loader, criterion, device, optimizer=None)
            ft_scheduler.step()

            history["train_loss"].append(round(tr_loss, 4))
            history["val_loss"].append(round(val_loss, 4))
            history["train_acc"].append(round(tr_acc, 4))
            history["val_acc"].append(round(val_acc, 4))

            if val_acc >= best_val_acc:
                best_val_acc = val_acc
                best_state = copy.deepcopy(model.state_dict())

            print(
                f"[{arch_label}-FT] Step {step:02d}/{finetune_epochs:02d} ({time.perf_counter() - t0:.1f}s) | "
                f"train_loss={tr_loss:.4f} train_acc={tr_acc:.3f} | "
                f"val_loss={val_loss:.4f} val_acc={val_acc:.3f}",
                flush=True,
            )

    model.load_state_dict(best_state)
    return model, history, best_val_acc


def save_training_curves(
    histories: Dict[str, Dict[str, List[float]]],
    save_path: Path,
) -> None:
    """Plot training/validation accuracy and loss curves for all trained models."""
    colors = {
        "custom_cnn": ("#78909c", "#455a64", "Custom CNN"),
        "mobilenet_v2": ("#42a5f5", "#1565c0", "MobileNetV2"),
        "efficientnet_b0": ("#66bb6a", "#1b5e20", "EfficientNet-B0"),
        "convnext_tiny": ("#ffa726", "#e65100", "ConvNeXt-Tiny"),
    }
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    for key, hist in histories.items():
        if not hist or not hist.get("val_acc"):
            continue
        c_tr, c_val, label = colors.get(key, ("#999999", "#333333", key))
        axes[0].plot(hist["train_acc"], "--", label=f"{label} Train", color=c_tr, alpha=0.8)
        axes[0].plot(hist["val_acc"], "-", label=f"{label} Val", color=c_val, linewidth=2)
        axes[1].plot(hist["train_loss"], "--", label=f"{label} Train", color=c_tr, alpha=0.8)
        axes[1].plot(hist["val_loss"], "-", label=f"{label} Val", color=c_val, linewidth=2)

    axes[0].set_title("Validation & Training Accuracy")
    axes[0].set_xlabel("Step / Epoch")
    axes[0].set_ylabel("Accuracy")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    axes[1].set_title("Validation & Training Loss")
    axes[1].set_xlabel("Step / Epoch")
    axes[1].set_ylabel("Cross-Entropy Loss")
    axes[1].legend(fontsize=8)
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(save_path, dpi=160)
    plt.close(fig)


def save_model_comparison_chart(
    model_metrics: Dict[str, Dict],
    save_path: Path,
) -> None:
    """Plot side-by-side held-out test metrics across all evaluated models."""
    metric_keys = ["accuracy", "macro_precision", "macro_recall", "macro_f1", "weighted_f1"]
    labels = ["Accuracy", "Macro Precision", "Macro Recall", "Macro F1", "Weighted F1"]
    palette = {
        "custom_cnn": "#546e7a",
        "mobilenet_v2": "#1976d2",
        "efficientnet_b0": "#43a047",
        "convnext_tiny": "#fb8c00",
        "ensemble": "#1b5e20",
    }
    names = {
        "custom_cnn": "Custom CNN",
        "mobilenet_v2": "MobileNetV2",
        "efficientnet_b0": "EfficientNet-B0",
        "convnext_tiny": "ConvNeXt-Tiny",
        "ensemble": "Ensemble (TTA)",
    }

    x = np.arange(len(labels))
    n = len(model_metrics)
    width = 0.82 / max(n, 1)

    fig, ax = plt.subplots(figsize=(12, 5.4))
    for i, (key, metrics) in enumerate(model_metrics.items()):
        offset = (i - (n - 1) / 2.0) * width
        vals = [metrics[k] * 100 for k in metric_keys]
        bars = ax.bar(x + offset, vals, width, label=names.get(key, key), color=palette.get(key, "#2e7d32"))
        for bar in bars:
            h = bar.get_height()
            ax.annotate(
                f"{h:.1f}",
                xy=(bar.get_x() + bar.get_width() / 2, h),
                xytext=(0, 3),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=7,
            )

    ax.set_ylabel("Score (%)")
    ax.set_title("PlantDoc Held-Out Test Evaluation (3-View TTA)")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 100)
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(save_path, dpi=160)
    plt.close(fig)


def save_confusion_matrix(
    cm: np.ndarray,
    classes: Sequence[str],
    title: str,
    save_path: Path,
) -> None:
    """Save confusion matrix heatmap for the winning model."""
    fig, ax = plt.subplots(figsize=(14, 12))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Greens",
        xticklabels=classes,
        yticklabels=classes,
        cbar=True,
        ax=ax,
        annot_kws={"size": 7},
    )
    ax.set_xlabel("Predicted Class")
    ax.set_ylabel("True Class")
    ax.set_title(title)
    plt.xticks(rotation=65, ha="right", fontsize=8)
    plt.yticks(rotation=0, fontsize=8)
    fig.tight_layout()
    fig.savefig(save_path, dpi=160)
    plt.close(fig)


def save_checkpoint(
    path: Path,
    arch: str,
    model: nn.Module,
    classes: Sequence[str],
    image_size: int,
    metrics: Dict,
) -> None:
    """Persist single-model weights and metadata to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "arch": arch,
            "classes": list(classes),
            "image_size": image_size,
            "state_dict": model.state_dict(),
            "test_metrics": {k: v for k, v in metrics.items() if k != "per_class_report"},
        },
        path,
    )


def save_ensemble_checkpoint(
    path: Path,
    members: List[Tuple[str, nn.Module, float, int]],
    classes: Sequence[str],
    metrics: Dict,
) -> None:
    """Persist multi-backbone ensemble weights into a single self-contained checkpoint."""
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(
        {
            "arch": "ensemble",
            "classes": list(classes),
            "image_size": IMAGE_SIZE,
            "members": [
                {
                    "arch": m_arch,
                    "weight": weight,
                    "image_size": size,
                    "state_dict": model.state_dict(),
                }
                for m_arch, model, weight, size in members
            ],
            "test_metrics": {k: v for k, v in metrics.items() if k != "per_class_report"},
        },
        path,
    )


def _load_or_train(
    arch: str,
    ckpt_path: Path,
    reuse: bool,
    classes: Sequence[str],
    image_size: int,
    test_samples: Sequence[Tuple[Path, int]],
    device: torch.device,
    existing_summary: Dict,
) -> Tuple[nn.Module | None, Dict | None, np.ndarray | None, torch.Tensor | None, Dict]:
    """Load an existing checkpoint if --reuse-existing is enabled and evaluate on test_samples."""
    if not (reuse and ckpt_path.exists()):
        return None, None, None, None, {}
    print(f"\n--- Reusing existing {arch} checkpoint (evaluating with TTA) ---", flush=True)
    payload = torch.load(ckpt_path, map_location=device, weights_only=False)
    model = build_model(arch, len(classes)).to(device)
    model.load_state_dict(payload["state_dict"])
    metrics, cm, probs, _ = evaluate_with_tta(model, test_samples, classes, image_size, device)
    metrics["best_val_acc"] = payload.get("test_metrics", {}).get("best_val_acc", 0.0)
    hist = existing_summary.get("histories", {}).get(arch, {})
    return model, metrics, cm, probs, hist


def main() -> None:
    parser = argparse.ArgumentParser(description="Train & fine-tune AgroSense models on PlantDoc.")
    parser.add_argument("--data-dir", type=Path, default=Path("data/PlantDoc"))
    parser.add_argument("--models-dir", type=Path, default=Path("models"))
    parser.add_argument("--outputs-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--val-ratio", type=float, default=0.10)
    parser.add_argument("--cnn-epochs", type=int, default=8)
    parser.add_argument("--convnext-head-epochs", type=int, default=20)
    parser.add_argument("--convnext-finetune-epochs", type=int, default=3)
    parser.add_argument("--reuse-existing", action="store_true", help="Reuse existing custom_cnn, mobilenet_v2 & efficientnet_b0 checkpoints.")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    set_seed(args.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}", flush=True)

    classes, train_samples, val_samples, test_samples, eda_summary = prepare_plantdoc_splits(
        args.data_dir, args.outputs_dir, val_ratio=args.val_ratio, seed=args.seed
    )
    print(
        f"Prepared {len(classes)} canonical classes | "
        f"train={len(train_samples)} val={len(val_samples)} test={len(test_samples)}",
        flush=True,
    )

    class_weights = compute_smoothed_class_weights(train_samples, len(classes))
    existing_summary = {}
    summary_path = args.outputs_dir / "evaluation_summary.json"
    if args.reuse_existing and summary_path.exists():
        existing_summary = json.loads(summary_path.read_text(encoding="utf-8"))

    all_models: Dict[str, nn.Module] = {}
    all_metrics: Dict[str, Dict] = {}
    all_cms: Dict[str, np.ndarray] = {}
    all_probs: Dict[str, torch.Tensor] = {}
    all_histories: Dict[str, Dict[str, List[float]]] = {}
    arch_sizes: Dict[str, int] = {}

    # 1. CustomCNN
    cnn_ckpt = args.models_dir / "custom_cnn.pt"
    cnn_model, cnn_metrics, cnn_cm, cnn_probs, cnn_hist = _load_or_train(
        "custom_cnn", cnn_ckpt, args.reuse_existing, classes, CNN_IMAGE_SIZE, test_samples, device, existing_summary
    )
    if cnn_model is None:
        print("\n--- Training Model 1: Custom CNN (Baseline, 128x128) ---", flush=True)
        cnn_train_ds = InMemoryPlantDataset(train_samples, transform=get_train_transform(CNN_IMAGE_SIZE), preload_size=160)
        cnn_val_ds = InMemoryPlantDataset(val_samples, transform=get_eval_transform(CNN_IMAGE_SIZE), preload_size=160)
        cnn_model, cnn_hist, cnn_best_val = train_custom_cnn(
            DataLoader(cnn_train_ds, batch_size=args.batch_size, shuffle=True),
            DataLoader(cnn_val_ds, batch_size=args.batch_size, shuffle=False),
            len(classes),
            class_weights,
            device,
            epochs=args.cnn_epochs,
        )
        cnn_metrics, cnn_cm, cnn_probs, _ = evaluate_with_tta(cnn_model, test_samples, classes, CNN_IMAGE_SIZE, device)
        cnn_metrics["best_val_acc"] = round(cnn_best_val, 4)
        save_checkpoint(cnn_ckpt, "custom_cnn", cnn_model, classes, CNN_IMAGE_SIZE, cnn_metrics)

    assert cnn_metrics is not None and cnn_cm is not None and cnn_probs is not None
    all_models["custom_cnn"] = cnn_model
    all_metrics["custom_cnn"] = cnn_metrics
    all_cms["custom_cnn"] = cnn_cm
    all_probs["custom_cnn"] = cnn_probs
    all_histories["custom_cnn"] = cnn_hist
    arch_sizes["custom_cnn"] = CNN_IMAGE_SIZE
    print(f"CustomCNN TTA Test Results: acc={cnn_metrics['accuracy']:.4f}, macro_f1={cnn_metrics['macro_f1']:.4f}", flush=True)

    # Cache 224x224 dataset once for transfer models if any transfer model needs training
    tr_loader = val_loader = None

    def ensure_224_loaders():
        nonlocal tr_loader, val_loader
        if tr_loader is None:
            print("\nCaching 224x224 RGB images into RAM...", flush=True)
            ds_tr = InMemoryPlantDataset(train_samples, transform=get_train_transform(IMAGE_SIZE), preload_size=256)
            ds_va = InMemoryPlantDataset(val_samples, transform=get_eval_transform(IMAGE_SIZE), preload_size=256)
            tr_loader = DataLoader(ds_tr, batch_size=args.batch_size, shuffle=True, num_workers=0)
            val_loader = DataLoader(ds_va, batch_size=args.batch_size, shuffle=False, num_workers=0)
        return tr_loader, val_loader

    # 2. MobileNetV2
    mob_ckpt = args.models_dir / "mobilenet_v2.pt"
    mob_model, mob_metrics, mob_cm, mob_probs, mob_hist = _load_or_train(
        "mobilenet_v2", mob_ckpt, args.reuse_existing, classes, IMAGE_SIZE, test_samples, device, existing_summary
    )
    if mob_model is None:
        tl, vl = ensure_224_loaders()
        print("\n--- Training Model 2: MobileNetV2 (Transfer Learning, 224x224) ---", flush=True)
        mob_model = build_mobilenet_v2(
            num_classes=len(classes),
            pretrained=True,
            pretrained_weights_path=args.models_dir / "pretrained" / "mobilenet_v2-7ebf99e0.pth",
        ).to(device)
        mob_model, mob_hist, mob_best_val = _train_transfer_model(
            "MobileNetV2", mob_model, 14, tl, vl, class_weights, device,
            embed_passes=3, head_epochs=14, finetune_epochs=4,
        )
        mob_metrics, mob_cm, mob_probs, _ = evaluate_with_tta(mob_model, test_samples, classes, IMAGE_SIZE, device)
        mob_metrics["best_val_acc"] = round(mob_best_val, 4)
        save_checkpoint(mob_ckpt, "mobilenet_v2", mob_model, classes, IMAGE_SIZE, mob_metrics)

    assert mob_metrics is not None and mob_cm is not None and mob_probs is not None
    all_models["mobilenet_v2"] = mob_model
    all_metrics["mobilenet_v2"] = mob_metrics
    all_cms["mobilenet_v2"] = mob_cm
    all_probs["mobilenet_v2"] = mob_probs
    all_histories["mobilenet_v2"] = mob_hist
    arch_sizes["mobilenet_v2"] = IMAGE_SIZE
    print(f"MobileNetV2 TTA Test Results: acc={mob_metrics['accuracy']:.4f}, macro_f1={mob_metrics['macro_f1']:.4f}", flush=True)

    # 3. EfficientNet-B0
    eff_ckpt = args.models_dir / "efficientnet_b0.pt"
    eff_model, eff_metrics, eff_cm, eff_probs, eff_hist = _load_or_train(
        "efficientnet_b0", eff_ckpt, args.reuse_existing, classes, IMAGE_SIZE, test_samples, device, existing_summary
    )
    if eff_model is None:
        tl, vl = ensure_224_loaders()
        print("\n--- Training Model 3: EfficientNet-B0 (Fine-Tuned, 224x224) ---", flush=True)
        eff_model = build_efficientnet_b0(
            num_classes=len(classes),
            pretrained=True,
            pretrained_weights_path=args.models_dir / "pretrained" / "efficientnet_b0_rwightman-7f5810bc.pth",
        ).to(device)
        eff_model, eff_hist, eff_best_val = _train_transfer_model(
            "EfficientNet-B0", eff_model, 5, tl, vl, class_weights, device,
            embed_passes=4, head_epochs=16, finetune_epochs=6,
        )
        eff_metrics, eff_cm, eff_probs, _ = evaluate_with_tta(eff_model, test_samples, classes, IMAGE_SIZE, device)
        eff_metrics["best_val_acc"] = round(eff_best_val, 4)
        save_checkpoint(eff_ckpt, "efficientnet_b0", eff_model, classes, IMAGE_SIZE, eff_metrics)

    assert eff_metrics is not None and eff_cm is not None and eff_probs is not None
    all_models["efficientnet_b0"] = eff_model
    all_metrics["efficientnet_b0"] = eff_metrics
    all_cms["efficientnet_b0"] = eff_cm
    all_probs["efficientnet_b0"] = eff_probs
    all_histories["efficientnet_b0"] = eff_hist
    arch_sizes["efficientnet_b0"] = IMAGE_SIZE
    print(f"EfficientNet-B0 TTA Test Results: acc={eff_metrics['accuracy']:.4f}, macro_f1={eff_metrics['macro_f1']:.4f}", flush=True)

    # 4. ConvNeXt-Tiny (high-capacity modern backbone, 3-pass embedding + Stage-2 features[7:] fine-tuning)
    tl, vl = ensure_224_loaders()
    print("\n--- Training Model 4: ConvNeXt-Tiny (Fine-Tuned, 224x224) ---", flush=True)
    cnx_model = build_convnext_tiny(
        num_classes=len(classes),
        pretrained=True,
        pretrained_weights_path=args.models_dir / "pretrained" / "convnext_tiny-983f1562.pth",
        dropout=0.35,
    ).to(device)
    cnx_model, cnx_hist, cnx_best_val = _train_transfer_model(
        "ConvNeXt-Tiny",
        cnx_model,
        unfreeze_from_idx=7,
        train_loader=tl,
        val_loader=vl,
        class_weights=class_weights,
        device=device,
        embed_passes=3,
        head_epochs=args.convnext_head_epochs,
        finetune_epochs=args.convnext_finetune_epochs,
        keep_spatial_singleton=True,
    )
    cnx_metrics, cnx_cm, cnx_probs, test_labels = evaluate_with_tta(cnx_model, test_samples, classes, IMAGE_SIZE, device)
    cnx_metrics["best_val_acc"] = round(cnx_best_val, 4)
    save_checkpoint(args.models_dir / "convnext_tiny.pt", "convnext_tiny", cnx_model, classes, IMAGE_SIZE, cnx_metrics)

    all_models["convnext_tiny"] = cnx_model
    all_metrics["convnext_tiny"] = cnx_metrics
    all_cms["convnext_tiny"] = cnx_cm
    all_probs["convnext_tiny"] = cnx_probs
    all_histories["convnext_tiny"] = cnx_hist
    arch_sizes["convnext_tiny"] = IMAGE_SIZE
    print(f"ConvNeXt-Tiny TTA Test Results: acc={cnx_metrics['accuracy']:.4f}, macro_f1={cnx_metrics['macro_f1']:.4f}", flush=True)

    # 5. Evaluate Multi-Backbone Ensemble (ConvNeXt-Tiny + EfficientNet-B0 + MobileNetV2)
    ens_probs = 0.50 * cnx_probs + 0.30 * eff_probs + 0.20 * mob_probs
    ens_metrics, ens_cm = metrics_from_probs(ens_probs, test_labels, classes)
    ens_metrics["best_val_acc"] = max(
        cnx_metrics["best_val_acc"], eff_metrics["best_val_acc"], mob_metrics["best_val_acc"]
    )
    all_metrics["ensemble"] = ens_metrics
    all_cms["ensemble"] = ens_cm
    print(f"Ensemble (TTA) Test Results: acc={ens_metrics['accuracy']:.4f}, macro_f1={ens_metrics['macro_f1']:.4f}", flush=True)

    best_arch = max(
        all_metrics.keys(),
        key=lambda k: (all_metrics[k]["accuracy"], all_metrics[k]["macro_f1"]),
    )
    best_metrics = all_metrics[best_arch]
    if best_arch == "ensemble":
        save_ensemble_checkpoint(
            args.models_dir / "best_model.pt",
            [
                ("convnext_tiny", cnx_model, 0.50, IMAGE_SIZE),
                ("efficientnet_b0", eff_model, 0.30, IMAGE_SIZE),
                ("mobilenet_v2", mob_model, 0.20, IMAGE_SIZE),
            ],
            classes,
            best_metrics,
        )
    else:
        save_checkpoint(
            args.models_dir / "best_model.pt",
            best_arch,
            all_models[best_arch],
            classes,
            arch_sizes[best_arch],
            best_metrics,
        )

    save_training_curves(all_histories, args.outputs_dir / "training_curves.png")
    save_model_comparison_chart(
        {k: {m: v for m, v in met.items() if m != "per_class_report"} for k, met in all_metrics.items()},
        args.outputs_dir / "model_comparison.png",
    )
    save_confusion_matrix(
        all_cms[best_arch],
        classes,
        f"Confusion Matrix — Selected Model ({best_arch})",
        args.outputs_dir / "confusion_matrix.png",
    )

    summary = {
        "selected_model": best_arch,
        "dataset": eda_summary,
        "models": {
            k: {m: v for m, v in met.items() if m != "per_class_report"}
            for k, met in all_metrics.items()
        },
        "histories": all_histories,
        "best_per_class_report": best_metrics["per_class_report"],
    }
    with open(args.outputs_dir / "evaluation_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(
        f"\nTraining complete! Selected model: {best_arch} "
        f"(test accuracy={best_metrics['accuracy']:.4f}, macro_f1={best_metrics['macro_f1']:.4f})",
        flush=True,
    )


if __name__ == "__main__":
    main()
