"""FastAPI backend serving AgroSense authentication, crop diagnosis, and preventive care guidance."""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Request, Response, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.auth import AuthStore
from backend.chatbot import generate_agrobot_reply
from src.disease_kb import DISEASE_KB, get_disease_info
from src.inference import PlantDiseasePredictor, resolve_model_path

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_AUTH_DB = BASE_DIR / "data" / "agrosense_users.db"
FRONTEND_DIR = BASE_DIR / "frontend"
SAMPLES_DIR = FRONTEND_DIR / "samples"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
SESSION_COOKIE_NAME = "agrosense_session"


class AppState:
    predictor: Optional[PlantDiseasePredictor] = None
    auth_store: Optional[AuthStore] = None
    load_error: Optional[str] = None


state = AppState()


class LoginPayload(BaseModel):
    email: str
    password: str


class RegisterPayload(BaseModel):
    full_name: str
    email: str
    password: str
    farm_location: str = ""


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatPayload(BaseModel):
    message: str
    language: str = "en"
    history: List[ChatMessage] = []
    crop_context: Optional[Dict[str, Any]] = None


def load_services() -> None:
    """Initialize user authentication store and crop-health diagnosis engine."""
    db_path = Path(os.getenv("AGROSENSE_AUTH_DB", str(DEFAULT_AUTH_DB)))
    state.auth_store = AuthStore(db_path)

    model_path = resolve_model_path(BASE_DIR)

    try:
        state.predictor = PlantDiseasePredictor(model_path)
        state.load_error = None
    except Exception as exc:  # pragma: no cover
        state.predictor = None
        state.load_error = str(exc)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    load_services()
    yield


app = FastAPI(
    title="AgroSense — Crop Health & Farmer Advisory",
    description="Farmer portal for early crop disease diagnosis and field management measures.",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def disable_frontend_cache(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path == "/" or path.endswith((".html", ".js", ".css")):
        response.headers["Cache-Control"] = "no-store, max-age=0"
    return response


def _extract_token(request: Request, authorization: Optional[str] = Header(default=None)) -> Optional[str]:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization.split(" ", 1)[1].strip()
    cookie_token = request.cookies.get(SESSION_COOKIE_NAME)
    return cookie_token.strip() if cookie_token else None


def require_user(
    request: Request,
    authorization: Optional[str] = Header(default=None),
) -> Dict[str, Any]:
    """Ensure the request has a valid authenticated farmer session."""
    if state.auth_store is None:
        load_services()
    assert state.auth_store is not None
    token = _extract_token(request, authorization)
    user = state.auth_store.get_user_by_token(token or "")
    if user is None:
        raise HTTPException(status_code=401, detail="Please sign in to access crop advisory.")
    return user


@app.get("/api/health")
def health_check() -> Dict[str, Any]:
    """Minimal service readiness check without exposing internal model details."""
    return {
        "status": "ok" if state.predictor is not None else "unavailable",
        "ready": state.predictor is not None,
    }


@app.post("/api/auth/register")
def register_account(payload: RegisterPayload, response: Response) -> Dict[str, Any]:
    """Create a farmer account and start an authenticated session."""
    if state.auth_store is None:
        load_services()
    assert state.auth_store is not None

    try:
        state.auth_store.register_user(
            full_name=payload.full_name,
            email=payload.email,
            password=payload.password,
            farm_location=payload.farm_location,
        )
        session = state.auth_store.login_user(payload.email, payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session["token"],
        httponly=True,
        samesite="lax",
        max_age=7 * 24 * 3600,
    )
    return session


@app.post("/api/auth/login")
def login_account(payload: LoginPayload, response: Response) -> Dict[str, Any]:
    """Authenticate an existing farmer account and issue a session cookie/token."""
    if state.auth_store is None:
        load_services()
    assert state.auth_store is not None

    try:
        session = state.auth_store.login_user(payload.email, payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc

    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session["token"],
        httponly=True,
        samesite="lax",
        max_age=7 * 24 * 3600,
    )
    return session


@app.post("/api/auth/logout")
def logout_account(
    request: Request,
    response: Response,
    authorization: Optional[str] = Header(default=None),
) -> Dict[str, str]:
    """Invalidate the current session and clear cookie."""
    if state.auth_store is not None:
        token = _extract_token(request, authorization)
        if token:
            state.auth_store.logout_token(token)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return {"status": "signed_out"}


@app.get("/api/auth/me")
def current_user(user: Dict[str, Any] = Depends(require_user)) -> Dict[str, Any]:
    """Return profile details for the signed-in farmer."""
    return {"user": user}


@app.get("/api/classes")
def list_crop_guides(_user: Dict[str, Any] = Depends(require_user)) -> Dict[str, Any]:
    """Return crop-health conditions and recommended field care measures."""
    class_names = (
        state.predictor.classes
        if state.predictor is not None
        else sorted(DISEASE_KB.keys())
    )
    guides = []
    for name in class_names:
        info = get_disease_info(name)
        guides.append({
            "crop": info["crop"],
            "condition": info["condition"],
            "category": info["category"],
            "severity": info["severity"],
            "symptoms": info["symptoms"],
            "immediate_actions": info["immediate_actions"],
            "preventive_measures": info["preventive_measures"],
            "safe_input_guidance": info["safe_input_guidance"],
        })
    crops = sorted({item["crop"] for item in guides})
    return {
        "total_conditions": len(guides),
        "crops": crops,
        "guides": guides,
    }


@app.get("/api/samples")
def list_samples(_user: Dict[str, Any] = Depends(require_user)) -> Dict[str, List[Dict[str, str]]]:
    """Return sample leaf photos so farmers can try an example diagnosis."""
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
async def diagnose_crop_leaf(
    file: UploadFile = File(...),
    crop_stage: str = Form("vegetative"),
    humidity_level: str = Form("moderate"),
    _user: Dict[str, Any] = Depends(require_user),
) -> Dict[str, Any]:
    """Diagnose crop leaf condition and return actionable care measures without model internals."""
    if state.predictor is None:
        raise HTTPException(
            status_code=503,
            detail="Crop advisory service is temporarily unavailable.",
        )

    contents = await file.read()
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds the 10 MB upload limit.",
        )

    try:
        raw = state.predictor.predict_bytes(
            contents,
            top_k=3,
            crop_stage=crop_stage,
            humidity_level=humidity_level,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    pred = raw["prediction"]
    possible_conditions = [
        {
            "crop": item["crop"],
            "condition": item["condition"],
            "category": item["category"],
            "likelihood_pct": round(item["confidence"] * 100, 1),
        }
        for item in raw["top_k"]
    ]

    return {
        "filename": file.filename,
        "context": {
            "crop_stage": crop_stage,
            "humidity_level": humidity_level,
        },
        "diagnosis": {
            "crop": pred["crop"],
            "condition": pred["condition"],
            "category": pred["category"],
            "severity": pred["severity"],
            "is_healthy": pred["is_healthy"],
            "match_pct": round(pred["confidence"] * 100, 1),
        },
        "possible_conditions": possible_conditions,
        "advisory": raw["advisory"],
    }


@app.post("/api/chat")
async def agrobot_chat(
    payload: ChatPayload,
    _user: Dict[str, Any] = Depends(require_user),
) -> Dict[str, Any]:
    """Handle AgroBot AI Crop Assistant messages securely on the backend."""
    try:
        result = await generate_agrobot_reply(
            message=payload.message,
            language=payload.language,
            history=[m.model_dump() for m in payload.history],
            crop_context=payload.crop_context,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return result


if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
