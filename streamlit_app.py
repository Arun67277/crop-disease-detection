"""Streamlit Farmer Portal for AgroSense (Login + Crop Health & Field Care Measures)."""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st

from backend.auth import AuthStore
from src.inference import PlantDiseasePredictor, resolve_model_path

BASE_DIR = Path(__file__).resolve().parent
AUTH_DB_PATH = Path(os.getenv("AGROSENSE_AUTH_DB", str(BASE_DIR / "data" / "agrosense_users.db")))

st.set_page_config(page_title="AgroSense — Crop Health & Field Care", page_icon="🌿", layout="wide")


@st.cache_resource
def get_predictor(model_path_str: str) -> PlantDiseasePredictor:
    return PlantDiseasePredictor(Path(model_path_str))


@st.cache_resource
def get_auth_store() -> AuthStore:
    return AuthStore(AUTH_DB_PATH)


auth_store = get_auth_store()
if "user" not in st.session_state:
    st.session_state["user"] = None

if st.session_state["user"] is None:
    st.title("🌿 AgroSense — Crop Health & Field Care Portal")
    st.caption("Sign in to check leaf symptoms and get immediate field care measures.")

    tab_login, tab_reg = st.tabs(["Sign In", "Create Account"])
    with tab_login:
        with st.form("st_login_form"):
            email = st.text_input("Email Address", placeholder="farmer@agrosense.in")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign In to Portal", use_container_width=True)
            if submitted:
                try:
                    session = auth_store.login_user(email, password)
                    st.session_state["user"] = session["user"]
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))

        if st.button("Quick Demo Sign In (farmer@agrosense.in)", use_container_width=True):
            session = auth_store.login_user("farmer@agrosense.in", "agrosense123")
            st.session_state["user"] = session["user"]
            st.rerun()

    with tab_reg:
        with st.form("st_reg_form"):
            full_name = st.text_input("Full Name")
            reg_email = st.text_input("Email Address")
            farm_location = st.text_input("Village / District (Optional)")
            reg_pw = st.text_input("Password (min. 6 characters)", type="password")
            reg_submit = st.form_submit_button("Create Farmer Account", use_container_width=True)
            if reg_submit:
                try:
                    auth_store.register_user(full_name, reg_email, reg_pw, farm_location)
                    session = auth_store.login_user(reg_email, reg_pw)
                    st.session_state["user"] = session["user"]
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    st.stop()

user = st.session_state["user"]
header_col, user_col = st.columns([3, 1])
with header_col:
    st.title("🌿 AgroSense — Crop Health & Field Care")
with user_col:
    loc = f" • {user['farm_location']}" if user.get("farm_location") else ""
    st.caption(f"Signed in as **{user['full_name']}**{loc}")
    if st.button("Sign Out"):
        st.session_state["user"] = None
        st.rerun()

model_path = resolve_model_path(BASE_DIR)
if not model_path.exists():
    st.error("Crop advisory checkpoint is missing in `models/`.")
    st.stop()

predictor = get_predictor(str(model_path))

col1, col2 = st.columns([1, 1.25], gap="large")

with col1:
    st.subheader("1. Upload Crop Leaf Photo")
    uploaded = st.file_uploader("Choose a leaf image (JPG/PNG)", type=["jpg", "jpeg", "png", "webp"])
    crop_stage = st.selectbox("Crop Growth Stage", ["seedling", "vegetative", "flowering", "fruiting"], index=1)
    humidity = st.selectbox("Weather / Field Humidity", ["low", "moderate", "high"], index=1)

    if uploaded is not None:
        st.image(uploaded, caption="Uploaded Leaf", use_container_width=True)

with col2:
    st.subheader("2. Crop Status & Measures to Take")
    if uploaded is None:
        st.info("Upload a crop leaf photo on the left to view immediate measures and preventive care.")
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
            st.success(f"**{pred['crop']} — {pred['condition']}** (Healthy Crop)")
        else:
            st.warning(f"**{pred['crop']} — {pred['condition']}** ({pred['category'].title()} Issue • Severity: {pred['severity']})")

        st.info(adv["contextual_risk_alert"])

        st.markdown("#### Observed Symptoms")
        st.write(adv["symptoms"])

        st.markdown("#### Immediate Measures to Take")
        for action in adv["immediate_actions"]:
            st.write(f"- {action}")

        st.markdown("#### Preventive Measures for Your Field")
        for prev in adv["preventive_measures"]:
            st.write(f"- {prev}")

        st.success(f"**Safe Input & Spray Guidance:** {adv['safe_input_guidance']}")

        others = ", ".join(f"{item['crop']}: {item['condition']}" for item in result["top_k"])
        st.caption(f"Other possible crop conditions to rule out: {others}")
