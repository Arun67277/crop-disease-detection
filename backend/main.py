"""FastAPI application serving AgroSense leaf disease predictions, metrics, and static UI."""

from __future__ import annotations

import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from src.disease_kb import DISEASE_KB, get_disease_info
from src.inference import PlantDiseasePredictor

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = BASE_DIR / "models" / "best_model.pt"
OUTPUTS_DIR = BASE_DIR / "outputs"
FRONTEND_DIR = BASE_DIR / "frontend"
SAMPLES_DIR = FRONTEND_DIR / "samples"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB


class AppState:
    predictor: Optional[PlantDiseasePredictor] = None
    load_error: Optional[str] = None


state = AppState()


def load_predictor() -> None:
    """Load the trained model checkpoint into application state."""
    raw_path = os.getenv("AGROSENSE_MODEL_PATH")
    if raw_path:
        model_path = Path(raw_path)
        if not model_path.is_absolute():
            model_path = BASE_DIR / model_path
    else:
        model_path = DEFAULT_MODEL_PATH
    try:
        state.predictor = PlantDiseasePredictor(model_path)
        state.load_error = None
    except Exception as exc:  # pragma: no cover - surfaced via /api/health
        state.predictor = None
        state.load_error = str(exc)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    load_predictor()
    yield


app = FastAPI(
    title="AgroSense Crop Disease & Pest Detection API",
    description="Early detection and IPM advisory API powered by PyTorch MobileNetV2 & FastAPI.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> Dict[str, Any]:
    """Return service and model readiness status."""
    if state.predictor is None:
        return {
            "status": "degraded",
            "model_loaded": False,
            "error": state.load_error or "Model checkpoint not loaded.",
        }
    return {
        "status": "ok",
        "model_loaded": True,
        "model_arch": state.predictor.arch,
        "device": str(state.predictor.device),
        "num_classes": len(state.predictor.classes),
        "test_metrics": state.predictor.test_metrics,
    }


@app.get("/api/classes")
def list_classes() -> Dict[str, Any]:
    """Return all supported crop/disease classes and their agronomic metadata."""
    class_names = (
        state.predictor.classes
        if state.predictor is not None
        else sorted(DISEASE_KB.keys())
    )
    items = [get_disease_info(name) for name in class_names]
    crops = sorted({item["crop"] for item in items})
    return {
        "num_classes": len(items),
        "crops": crops,
        "classes": items,
    }


@app.get("/api/metrics")
def get_metrics() -> Dict[str, Any]:
    """Return model evaluation summary and URLs to generated plots."""
    summary_path = OUTPUTS_DIR / "evaluation_summary.json"
    if not summary_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Evaluation summary not found. Run training first (`python -m src.train`).",
        )
    with open(summary_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    plots = {}
    for key, filename in [
        ("eda_class_distribution", "eda_class_distribution.png"),
        ("training_curves", "training_curves.png"),
        ("model_comparison", "model_comparison.png"),
        ("confusion_matrix", "confusion_matrix.png"),
    ]:
        if (OUTPUTS_DIR / filename).exists():
            plots[key] = f"/outputs/{filename}"
    data["plots"] = plots
    return data


@app.get("/api/samples")
def list_samples() -> Dict[str, List[Dict[str, str]]]:
    """Return bundled sample leaf images for instant one-click demo testing."""
    samples: List[Dict[str, str]] = []
    if SAMPLES_DIR.exists():
        for fpath in sorted(SAMPLES_DIR.iterdir()):
            if fpath.is_file() and fpath.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                label = fpath.stem.replace("_", " ").title()
                samples.append({
                    "name": label,
                    "filename": fpath.name,
                    "url": f"/samples/{fpath.name}",
                })
    return {"samples": samples}


@app.post("/api/predict")
async def predict_leaf(
    file: UploadFile = File(...),
    crop_stage: str = Form("vegetative"),
    humidity_level: str = Form("moderate"),
) -> Dict[str, Any]:
    """Classify an uploaded leaf image and return confidence + IPM recommendations."""
    if state.predictor is None:
        raise HTTPException(
            status_code=503,
            detail=f"Model not ready: {state.load_error or 'Run training first.'}",
        )

    contents = await file.read()
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds the 10 MB upload limit.",
        )

    try:
        result = state.predictor.predict_bytes(
            contents,
            top_k=3,
            crop_stage=crop_stage,
            humidity_level=humidity_level,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    result["filename"] = file.filename
    result["context"] = {
        "crop_stage": crop_stage,
        "humidity_level": humidity_level,
    }
    return result


if OUTPUTS_DIR.exists():
    app.mount("/outputs", StaticFiles(directory=str(OUTPUTS_DIR)), name="outputs")
else:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    app.mount("/outputs", StaticFiles(directory=str(OUTPUTS_DIR)), name="outputs")

if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
