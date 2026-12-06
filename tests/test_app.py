"""Automated tests for AgroSense model inference and FastAPI endpoints."""

from __future__ import annotations

import io
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from backend.main import app, load_predictor

BASE_DIR = Path(__file__).resolve().parent.parent
SAMPLE_IMG = BASE_DIR / "frontend" / "samples" / "tomato_early_blight.jpg"


def _make_dummy_leaf_bytes(fmt: str = "PNG") -> bytes:
    img = Image.new("RGB", (224, 224), color=(54, 140, 62))
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


class AgroSenseAPITest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        load_predictor()
        cls.client_cm = TestClient(app)
        cls.client = cls.client_cm.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_cm.__exit__(None, None, None)

    def test_health_endpoint(self) -> None:
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "ok")
        self.assertTrue(body["model_loaded"])
        self.assertEqual(body["num_classes"], 27)

    def test_classes_endpoint(self) -> None:
        res = self.client.get("/api/classes")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["num_classes"], 27)
        self.assertIn("Tomato", body["crops"])
        self.assertEqual(len(body["classes"]), 27)

    def test_metrics_endpoint(self) -> None:
        res = self.client.get("/api/metrics")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertIn("selected_model", body)
        self.assertIn("custom_cnn", body["models"])
        self.assertIn("mobilenet_v2", body["models"])
        self.assertIn("confusion_matrix", body["plots"])

    def test_samples_endpoint(self) -> None:
        res = self.client.get("/api/samples")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertGreaterEqual(len(body["samples"]), 1)

    def test_predict_valid_image(self) -> None:
        img_bytes = SAMPLE_IMG.read_bytes() if SAMPLE_IMG.exists() else _make_dummy_leaf_bytes("JPEG")
        res = self.client.post(
            "/api/predict",
            files={"file": ("leaf.jpg", img_bytes, "image/jpeg")},
            data={"crop_stage": "flowering", "humidity_level": "high"},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(len(body["top_k"]), 3)
        self.assertGreaterEqual(body["prediction"]["confidence"], 0.0)
        self.assertLessEqual(body["prediction"]["confidence"], 1.0)
        self.assertTrue(body["advisory"]["immediate_actions"])
        self.assertEqual(body["context"]["crop_stage"], "flowering")

    def test_predict_rejects_corrupt_file(self) -> None:
        res = self.client.post(
            "/api/predict",
            files={"file": ("bad.jpg", b"not-an-image", "image/jpeg")},
        )
        self.assertEqual(res.status_code, 400)

    def test_predict_rejects_empty_file(self) -> None:
        res = self.client.post(
            "/api/predict",
            files={"file": ("empty.jpg", b"", "image/jpeg")},
        )
        self.assertEqual(res.status_code, 400)

    def test_frontend_served_at_root(self) -> None:
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("AgroSense", res.text)


if __name__ == "__main__":
    unittest.main()
