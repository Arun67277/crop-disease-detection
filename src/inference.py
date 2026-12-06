"""Inference engine for loading trained AgroSense checkpoints (single or ensemble) and predicting leaves."""

from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, UnidentifiedImageError
import torch
import torch.nn as nn

from src.dataset import IMAGE_SIZE, get_tta_transforms
from src.disease_kb import get_disease_info
from src.models import build_model


def resolve_model_path(base_dir: Path, explicit_path: Optional[Path] = None) -> Path:
    """Resolve the active checkpoint path with fallback to available lighter models."""
    if explicit_path is not None:
        return explicit_path
    env_raw = os.getenv("AGROSENSE_MODEL_PATH")
    candidates: List[Path] = []
    if env_raw:
        p = Path(env_raw)
        candidates.append(p if p.is_absolute() else base_dir / p)
    candidates.extend([
        base_dir / "models" / "best_model.pt",
        base_dir / "models" / "efficientnet_b0.pt",
        base_dir / "models" / "mobilenet_v2.pt",
    ])
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return base_dir / "models" / "best_model.pt"


class PlantDiseasePredictor:
    """Thread-safe inference wrapper around a saved AgroSense model or ensemble checkpoint."""

    def __init__(self, checkpoint_path: Path, device: Optional[str] = None) -> None:
        if not checkpoint_path.exists():
            raise FileNotFoundError(f"Model checkpoint not found: {checkpoint_path}")

        self.checkpoint_path = checkpoint_path
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))

        payload = torch.load(checkpoint_path, map_location=self.device, weights_only=False)
        self.arch: str = payload["arch"]
        self.classes: List[str] = list(payload["classes"])
        self.image_size: int = int(payload.get("image_size", IMAGE_SIZE))
        self.test_metrics: Dict = payload.get("test_metrics", {})

        self.members: List[Tuple[nn.Module, float, int]] = []
        if self.arch == "ensemble":
            for member in payload["members"]:
                m_arch = member["arch"]
                m_weight = float(member["weight"])
                m_size = int(member.get("image_size", self.image_size))
                model = build_model(m_arch, num_classes=len(self.classes), pretrained=False)
                model.load_state_dict(member["state_dict"])
                model.to(self.device)
                model.eval()
                self.members.append((model, m_weight, m_size))
        else:
            model = build_model(self.arch, num_classes=len(self.classes), pretrained=False)
            model.load_state_dict(payload["state_dict"])
            model.to(self.device)
            model.eval()
            self.members.append((model, 1.0, self.image_size))

        self._tta_cache = {
            size: get_tta_transforms(size)
            for size in sorted({m_size for _, _, m_size in self.members})
        }

    def predict_bytes(
        self,
        image_bytes: bytes,
        top_k: int = 3,
        crop_stage: str = "vegetative",
        humidity_level: str = "moderate",
    ) -> Dict:
        """Run leaf classification with 3-view TTA on raw image bytes and enrich with IPM guidance."""
        if not image_bytes:
            raise ValueError("Uploaded image file is empty.")

        try:
            with Image.open(io.BytesIO(image_bytes)) as img:
                rgb = img.convert("RGB")
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("Invalid or corrupted image file. Please upload a JPG or PNG image.") from exc

        batches = {
            size: torch.stack([t(rgb) for t in tfs], dim=0).to(self.device)
            for size, tfs in self._tta_cache.items()
        }

        weighted_probs: Optional[torch.Tensor] = None
        total_weight = 0.0
        with torch.no_grad():
            for model, weight, size in self.members:
                logits = model(batches[size])
                probs = torch.softmax(logits, dim=1).mean(dim=0)
                weighted_probs = probs * weight if weighted_probs is None else weighted_probs + probs * weight
                total_weight += weight

        assert weighted_probs is not None
        probs = weighted_probs / max(total_weight, 1e-8)

        k = min(max(top_k, 1), len(self.classes))
        top_probs, top_indices = torch.topk(probs, k=k)

        predictions = []
        for prob, idx in zip(top_probs.tolist(), top_indices.tolist()):
            cls_name = self.classes[idx]
            info = get_disease_info(cls_name)
            predictions.append({
                "class_name": cls_name,
                "crop": info["crop"],
                "condition": info["condition"],
                "category": info["category"],
                "confidence": round(float(prob), 4),
            })

        top1 = predictions[0]
        kb = get_disease_info(top1["class_name"])
        risk_alert = _compute_context_risk_alert(
            category=kb["category"],
            confidence=top1["confidence"],
            crop_stage=crop_stage,
            humidity_level=humidity_level,
        )

        return {
            "model_arch": self.arch,
            "prediction": {
                "class_name": top1["class_name"],
                "crop": kb["crop"],
                "condition": kb["condition"],
                "category": kb["category"],
                "severity": kb["severity"],
                "confidence": top1["confidence"],
                "is_healthy": kb["category"] == "healthy",
            },
            "top_k": predictions,
            "advisory": {
                "symptoms": kb["symptoms"],
                "immediate_actions": kb["immediate_actions"],
                "preventive_measures": kb["preventive_measures"],
                "safe_input_guidance": kb["safe_input_guidance"],
                "contextual_risk_alert": risk_alert,
            },
        }


def _compute_context_risk_alert(
    category: str,
    confidence: float,
    crop_stage: str,
    humidity_level: str,
) -> str:
    """Combine visual diagnosis confidence with optional field conditions into a practical alert."""
    notes: List[str] = []
    if confidence < 0.45:
        notes.append(
            "Low visual confidence (<45%): retake a closer, well-lit leaf photo against a plain background or consult an extension officer."
        )
    if category in {"fungal", "bacterial"} and humidity_level.lower() == "high":
        notes.append(
            "High humidity amplifies fungal/bacterial sporulation - prioritize morning scouting and avoid overhead watering."
        )
    if category != "healthy" and crop_stage.lower() in {"flowering", "fruiting"}:
        notes.append(
            "Crop is in reproductive stage - verify pre-harvest intervals and pollinator safety before applying any spray."
        )
    if not notes:
        if category == "healthy":
            notes.append("No disease risk triggered; continue routine weekly monitoring.")
        else:
            notes.append("Moderate spread risk; inspect adjacent plants within 5 meters for early symptoms.")
    return " ".join(notes)
