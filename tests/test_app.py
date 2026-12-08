"""Automated tests for AgroSense authentication, crop advisory endpoints, and frontend."""

from __future__ import annotations

import io
import os
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from PIL import Image

from backend.main import app, load_services

BASE_DIR = Path(__file__).resolve().parent.parent
SAMPLE_IMG = BASE_DIR / "frontend" / "samples" / "grape_black_rot.jpg"


def _make_dummy_leaf_bytes(fmt: str = "PNG") -> bytes:
    img = Image.new("RGB", (224, 224), color=(54, 140, 62))
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


class AgroSensePortalTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp_dir = tempfile.TemporaryDirectory()
        os.environ["AGROSENSE_AUTH_DB"] = str(Path(cls._tmp_dir.name) / "test_users.db")
        load_services()
        cls.client_cm = TestClient(app)
        cls.client = cls.client_cm.__enter__()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client_cm.__exit__(None, None, None)
        cls._tmp_dir.cleanup()

    def setUp(self) -> None:
        self.client.cookies.clear()

    def _login_demo(self) -> None:
        res = self.client.post(
            "/api/auth/login",
            json={"email": "farmer@agrosense.in", "password": "agrosense123"},
        )
        self.assertEqual(res.status_code, 200)

    def test_health_hides_model_details(self) -> None:
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["status"], "ok")
        self.assertTrue(body["ready"])
        self.assertNotIn("model_arch", body)
        self.assertNotIn("test_metrics", body)

    def test_unauthenticated_access_blocked(self) -> None:
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)
        self.assertEqual(self.client.get("/api/classes").status_code, 401)
        img_bytes = _make_dummy_leaf_bytes("JPEG")
        res = self.client.post(
            "/api/predict",
            files={"file": ("leaf.jpg", img_bytes, "image/jpeg")},
        )
        self.assertEqual(res.status_code, 401)

    def test_register_login_logout_flow(self) -> None:
        reg = self.client.post(
            "/api/auth/register",
            json={
                "full_name": "Test Farmer",
                "email": "testfarmer@example.com",
                "password": "password123",
                "farm_location": "Vidisha, MP",
            },
        )
        self.assertEqual(reg.status_code, 200)
        self.assertEqual(reg.json()["user"]["full_name"], "Test Farmer")

        me = self.client.get("/api/auth/me")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["user"]["email"], "testfarmer@example.com")

        out = self.client.post("/api/auth/logout")
        self.assertEqual(out.status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_classes_guide_requires_auth_and_returns_measures(self) -> None:
        self._login_demo()
        res = self.client.get("/api/classes")
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body["total_conditions"], 27)
        self.assertIn("Tomato", body["crops"])
        self.assertTrue(body["guides"][0]["immediate_actions"])
        self.assertTrue(body["guides"][0]["preventive_measures"])

    def test_predict_returns_crop_measures_without_model_info(self) -> None:
        self._login_demo()
        img_bytes = SAMPLE_IMG.read_bytes() if SAMPLE_IMG.exists() else _make_dummy_leaf_bytes("JPEG")
        res = self.client.post(
            "/api/predict",
            files={"file": ("leaf.jpg", img_bytes, "image/jpeg")},
            data={"crop_stage": "flowering", "humidity_level": "high"},
        )
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertNotIn("model_arch", body)
        self.assertIn("diagnosis", body)
        self.assertTrue(body["advisory"]["immediate_actions"])
        self.assertTrue(body["advisory"]["preventive_measures"])
        self.assertTrue(body["advisory"]["safe_input_guidance"])
        self.assertEqual(body["context"]["crop_stage"], "flowering")

    def test_predict_rejects_corrupt_and_empty_files(self) -> None:
        self._login_demo()
        r1 = self.client.post("/api/predict", files={"file": ("bad.jpg", b"not-an-image", "image/jpeg")})
        self.assertEqual(r1.status_code, 400)
        r2 = self.client.post("/api/predict", files={"file": ("empty.jpg", b"", "image/jpeg")})
        self.assertEqual(r2.status_code, 400)

    def test_frontend_login_page_served(self) -> None:
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("Sign In to Portal", res.text)
        self.assertIn("i18n.js", res.text)
        self.assertNotIn("Model Performance", res.text)

        res_i18n = self.client.get("/i18n.js")
        self.assertEqual(res_i18n.status_code, 200)
        self.assertIn("AgroI18n", res_i18n.text)

    def test_agrobot_chat_requires_auth_and_supports_en_hi_hinglish(self) -> None:
        unauth = self.client.post("/api/chat", json={"message": "How can I protect my tomato crop?"})
        self.assertEqual(unauth.status_code, 401)

        self._login_demo()
        empty = self.client.post("/api/chat", json={"message": "   ", "language": "en"})
        self.assertEqual(empty.status_code, 400)

        en_res = self.client.post(
            "/api/chat",
            json={"message": "How can I protect my tomato crop?", "language": "en"},
        )
        self.assertEqual(en_res.status_code, 200)
        self.assertIn("Tomato", en_res.json()["reply"])

        hi_res = self.client.post(
            "/api/chat",
            json={"message": "tamatar ki fasal ko kaise bachaye?", "language": "hi"},
        )
        self.assertEqual(hi_res.status_code, 200)
        self.assertIn("टमाटर", hi_res.json()["reply"])


if __name__ == "__main__":
    unittest.main()
