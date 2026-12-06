"""Optional Streamlit UI for AgroSense (aligned with Synopsis Sections 1 & 5)."""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from src.inference import PlantDiseasePredictor

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "best_model.pt"
SUMMARY_PATH = BASE_DIR / "outputs" / "evaluation_summary.json"

st.set_page_config(page_title="AgroSense — Leaf Disease Detection", page_icon="🌿", layout="wide")


@st.cache_resource
def get_predictor() -> PlantDiseasePredictor:
    return PlantDiseasePredictor(MODEL_PATH)


st.title("AgroSense — Early Crop Disease & Pest Detection")
st.caption("Minor Project (CSE – Data Science, OIST Bhopal) • PlantDoc Deep Learning Classifier")

if not MODEL_PATH.exists():
    st.error("Trained model not found at `models/best_model.pt`. Run `python -m src.train` first.")
    st.stop()

predictor = get_predictor()

col1, col2 = st.columns([1, 1.2], gap="large")

with col1:
    st.subheader("Upload Leaf Image")
    uploaded = st.file_uploader("Choose a leaf image (JPG/PNG)", type=["jpg", "jpeg", "png", "webp"])
    crop_stage = st.selectbox("Crop Growth Stage", ["seedling", "vegetative", "flowering", "fruiting"], index=1)
    humidity = st.selectbox("Field Humidity", ["low", "moderate", "high"], index=1)

    if uploaded is not None:
        st.image(uploaded, caption="Uploaded Leaf", use_container_width=True)

with col2:
    st.subheader("Diagnosis & Management Advisory")
    if uploaded is None:
        st.info("Upload a crop leaf photo on the left to run inference.")
    else:
        result = predictor.predict_bytes(
            uploaded.getvalue(),
            top_k=3,
            crop_stage=crop_stage,
            humidity_level=humidity,
        )
        pred = result["prediction"]
        adv = result["advisory"]

        if pred["is_healthy"]:
            st.success(f"**{pred['crop']} — {pred['condition']}** ({pred['confidence']*100:.1f}% confidence)")
        else:
            st.warning(f"**{pred['crop']} — {pred['condition']}** ({pred['confidence']*100:.1f}% confidence)")

        st.write(f"**Category:** {pred['category'].title()} | **Severity:** {pred['severity']} | **Model:** `{result['model_arch']}`")
        st.info(adv["contextual_risk_alert"])

        st.markdown("#### Top-3 Predictions")
        for item in result["top_k"]:
            st.progress(item["confidence"], text=f"{item['crop']} — {item['condition']} ({item['confidence']*100:.1f}%)")

        st.markdown("#### Observed Symptoms")
        st.write(adv["symptoms"])
        st.markdown("#### Immediate Actions")
        for action in adv["immediate_actions"]:
            st.write(f"- {action}")
        st.markdown("#### Preventive Measures")
        for prev in adv["preventive_measures"]:
            st.write(f"- {prev}")
        st.caption(f"Safe Input Guidance: {adv['safe_input_guidance']}")

if SUMMARY_PATH.exists():
    with st.expander("View Model Evaluation Metrics (Custom CNN vs MobileNetV2)"):
        summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
        st.json(summary["models"])
