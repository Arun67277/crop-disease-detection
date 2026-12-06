"""Single-file launcher to run AgroSense (Web App + API Server OR direct CLI image prediction).

Usage:
  1. Launch Web App & API (opens browser automatically):
       python run_agrosense.py

  2. Predict directly on a leaf image from the terminal:
       python run_agrosense.py --image "path/to/leaf.jpg"
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from src.inference import PlantDiseasePredictor, resolve_model_path  # noqa: E402


def predict_cli(
    image_path: Path,
    model_path: Path,
    crop_stage: str,
    humidity_level: str,
    as_json: bool = False,
) -> None:
    """Run direct inference on a single leaf image file and print results."""
    if not image_path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")

    predictor = PlantDiseasePredictor(model_path)
    result = predictor.predict_bytes(
        image_path.read_bytes(),
        top_k=3,
        crop_stage=crop_stage,
        humidity_level=humidity_level,
    )

    if as_json:
        print(json.dumps(result, indent=2))
        return

    pred = result["prediction"]
    adv = result["advisory"]
    print("\n" + "=" * 62)
    print(f"AgroSense Diagnosis ({result['model_arch']})")
    print("=" * 62)
    print(f"Image       : {image_path}")
    print(f"Crop        : {pred['crop']}")
    print(f"Condition   : {pred['condition']} ({pred['class_name']})")
    print(f"Category    : {pred['category'].upper()} | Severity: {pred['severity']}")
    print(f"Confidence  : {pred['confidence'] * 100:.2f}%")
    print("\nTop-3 Predictions:")
    for rank, item in enumerate(result["top_k"], start=1):
        print(f"  {rank}. {item['crop']} - {item['condition']} ({item['confidence'] * 100:.2f}%)")
    print(f"\nSymptoms    : {adv['symptoms']}")
    print("Immediate Actions:")
    for action in adv["immediate_actions"]:
        print(f"  - {action}")
    print("Preventive Measures:")
    for prev in adv["preventive_measures"]:
        print(f"  - {prev}")
    print(f"Safe Input  : {adv['safe_input_guidance']}")
    print(f"Risk Alert  : {adv['contextual_risk_alert']}")
    print("=" * 62 + "\n")


def serve_app(host: str, port: int, open_browser: bool = True) -> None:
    """Start the FastAPI + Web Frontend server using Uvicorn."""
    import uvicorn

    url = f"http://{host}:{port}"
    if open_browser:
        def _open() -> None:
            time.sleep(1.5)
            webbrowser.open(url)
        threading.Thread(target=_open, daemon=True).start()

    print(f"Starting AgroSense Web App & API at {url}")
    print(f"Swagger API Docs available at {url}/docs")
    uvicorn.run("backend.main:app", host=host, port=port, reload=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run AgroSense Web App or CLI Leaf Diagnosis.")
    parser.add_argument("--image", type=Path, default=None, help="Path to a leaf image for direct CLI prediction.")
    parser.add_argument("--model", type=Path, default=None, help="Path to model checkpoint.")
    parser.add_argument("--crop-stage", default="vegetative", choices=["seedling", "vegetative", "flowering", "fruiting"])
    parser.add_argument("--humidity", default="moderate", choices=["low", "moderate", "high"])
    parser.add_argument("--json", action="store_true", help="Output CLI prediction as JSON.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open the web browser.")
    args = parser.parse_args()

    if args.image is not None:
        model_path = resolve_model_path(BASE_DIR, explicit_path=args.model)
        predict_cli(args.image, model_path, args.crop_stage, args.humidity, as_json=args.json)
    else:
        serve_app(args.host, args.port, open_browser=not args.no_browser)


if __name__ == "__main__":
    main()
