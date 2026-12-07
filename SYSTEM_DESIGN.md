# AgroSense — System Design Document

**Product:** AgroSense (Early Crop Disease Detection & Field Care Advisory Portal)  
**Domain:** AgriTech / Computer Vision / Decision Support  
**Tech Stack:** FastAPI, PyTorch & Torchvision, SQLite, Vanilla HTML/CSS/JS, Streamlit (Optional UI), Docker & Render

---

## 1. Product Overview & Design Goals

AgroSense enables farmers and agricultural extension workers to upload a crop leaf photograph along with field context (**Crop Growth Stage** and **Weather / Field Humidity**) and immediately receive actionable crop care measures—without exposing machine learning jargon or internal model details in the farmer-facing UI.

### Key Non-Functional & Architectural Goals
- **Farmer-Centric Abstraction:** Separate ML internals (architectures, confusion matrices, accuracy scores) from the user portal; surface only symptoms, immediate actions, preventive measures, safe spray guidance, and contextual risk alerts.
- **Session-Protected API:** Require salted PBKDF2-authenticated sessions before running inference or accessing crop guides.
- **Low-Memory Cloud Portability:** Support both a high-accuracy **3-Model Ensemble** (`models/best_model.pt`, ~133 MB) for local/high-RAM hosts and an automatic lightweight fallback (`models/efficientnet_b0.pt`, ~16.8 MB) for 512 MB free-tier cloud environments (Render).
- **Safe Failure Modes:** Reject empty/corrupt/oversized (`>10 MB`) uploads (`400`/`413`) and warn users when visual confidence falls below `45%`.

---

## 2. High-Level System Architecture

![AgroSense System Architecture](outputs/system_architecture.png)

```mermaid
flowchart TD
    User["Farmer / Extension Officer Browser"] -->|"HTTPS / HTTP :8000"| StaticUI["Static Web Portal (frontend/index.html, app.js, styles.css)"]
    StaticUI -->|"REST + HttpOnly Cookie (agrosense_session)"| FastAPI["FastAPI Application Gateway (backend/main.py)"]

    subgraph BackendServices["Application & Security Layer"]
        FastAPI --> AuthGuard["Session Dependency (require_user)"]
        AuthGuard --> AuthStore["AuthStore (backend/auth.py)"]
        AuthStore --> SQLite[("SQLite DB: data/agrosense_users.db")]
        FastAPI --> Predictor["PlantDiseasePredictor (src/inference.py)"]
        FastAPI --> DiseaseKB["Agronomic Knowledge Base (src/disease_kb.py)"]
    end

    subgraph InferenceEngine["Deep Learning Inference Pipeline"]
        Predictor --> PathResolver["resolve_model_path()"]
        PathResolver -->|"Local / High-RAM"| EnsembleCkpt["models/best_model.pt (ConvNeXt-Tiny + EfficientNet-B0 + MobileNetV2)"]
        PathResolver -->|"Cloud Free Tier (AGROSENSE_MODEL_PATH)"| EffNetCkpt["models/efficientnet_b0.pt"]
        Predictor --> TTA["3-View Test-Time Augmentation (Original, H-Flip, Center Zoom)"]
        TTA --> RiskEngine["Contextual Risk Engine (_compute_context_risk_alert)"]
    end

    subgraph OfflineTraining["Offline ML Training & Evaluation Pipeline (src/train.py)"]
        PlantDoc["PlantDoc Dataset (2,572 Raw Images)"] --> Prep["Long-Path Rescue & Class Alignment (27 Canonical Classes)"]
        Prep --> Split["Stratified Train/Val Split (2,100 Train / 234 Val / 236 Test)"]
        Split --> Trainers["Train CustomCNN, MobileNetV2, EfficientNet-B0, ConvNeXt-Tiny"]
        Trainers --> Eval["3-View TTA Evaluation & Ensemble Selection"]
        Eval --> Artifacts["Saved Checkpoints (models/*.pt) & Metrics (outputs/*.png, *.json)"]
    end
```

---

## 3. Component Breakdown

### 3.1 Presentation Layer (`frontend/` & `streamlit_app.py`)
- **Primary Web Portal ([`frontend/index.html`](frontend/index.html), [`frontend/app.js`](frontend/app.js), [`frontend/styles.css`](frontend/styles.css)):**
  - **Authentication View (`#authView`):** Sign In / Create Account tabs with a 1-click Demo Farmer option (`farmer@agrosense.in`).
  - **Crop Leaf Check & Measures (`#tab-diagnose`):** Drag-and-drop / file picker, 6 bundled sample leaves (`frontend/samples/`), Growth Stage selector (`seedling`, `vegetative`, `flowering`, `fruiting`), Humidity selector (`low`, `moderate`, `high`), and structured **Immediate Measures**, **Preventive Care**, **Safe Input Guidance**, and **Contextual Risk Alert**.
  - **Crop Care Guide (`#tab-catalog`):** Searchable and crop-filterable reference across all 27 conditions.
- **Optional Streamlit UI ([`streamlit_app.py`](streamlit_app.py)):** Shares `AuthStore`, `PlantDiseasePredictor`, and `resolve_model_path()` for academic demos.

### 3.2 API & Security Layer ([`backend/main.py`](backend/main.py) & [`backend/auth.py`](backend/auth.py))
- **Authentication & Password Storage (`AuthStore`):**
  - Passwords hashed with **PBKDF2-HMAC-SHA256** (`120,000` iterations) and a unique 16-byte random hex salt per user (`salt$digest`), verified via constant-time `hmac.compare_digest`.
  - Sessions stored in SQLite (`sessions` table) with a 7-day TTL (`SESSION_TTL_SECONDS = 604800`), delivered as `HttpOnly`, `SameSite=Lax` cookies (`agrosense_session`) or `Authorization: Bearer <token>`.
- **API Endpoints:**

| Method | Endpoint | Auth Required | Purpose |
|---|---|---|---|
| `GET` | `/api/health` | No | Minimal readiness probe (`{"status": "ok", "ready": true}`) |
| `POST` | `/api/auth/register` | No | Validates fields, creates farmer account, sets session cookie |
| `POST` | `/api/auth/login` | No | Verifies PBKDF2 password hash, issues session token & cookie |
| `POST` | `/api/auth/logout` | Optional | Deletes session token from SQLite and clears cookie |
| `GET` | `/api/auth/me` | Yes | Returns current authenticated user profile |
| `GET` | `/api/classes` | Yes | Returns 27 crop health guides (`immediate_actions`, `preventive_measures`, `symptoms`, `safe_input_guidance`) |
| `GET` | `/api/samples` | Yes | Lists bundled sample leaf image URLs |
| `POST` | `/api/predict` | Yes | Validates image (`<= 10 MB`), runs 3-view TTA inference, returns crop diagnosis + IPM measures |

### 3.3 Data Model (SQLite: `data/agrosense_users.db`)

```mermaid
erDiagram
    USERS {
        INTEGER id PK
        TEXT full_name
        TEXT email UK
        TEXT farm_location
        TEXT password_hash
        INTEGER created_at
    }
    SESSIONS {
        TEXT token PK
        INTEGER user_id FK
        INTEGER expires_at
    }
    USERS ||--o{ SESSIONS : "owns"
```

---

## 4. Request Lifecycle (Login & Diagnosis Sequence)

```mermaid
sequenceDiagram
    actor Farmer
    participant UI as Web Frontend
    participant API as FastAPI (backend/main.py)
    participant Auth as AuthStore (SQLite)
    participant Inf as PlantDiseasePredictor
    participant KB as DISEASE_KB (src/disease_kb.py)

    Farmer->>UI: Open http://localhost:8000
    UI->>API: GET /api/auth/me
    API-->>UI: 401 Unauthorized (Show Login Page)

    Farmer->>UI: Submit credentials / Quick Demo Sign In
    UI->>API: POST /api/auth/login
    API->>Auth: Verify PBKDF2 hash & create session
    Auth-->>API: {token, user}
    API-->>UI: 200 OK + Set-Cookie (HttpOnly)

    Farmer->>UI: Upload leaf photo + stage + humidity
    UI->>API: POST /api/predict (multipart/form-data)
    API->>Auth: require_user(cookie / bearer token)
    Auth-->>API: Authenticated user
    API->>Inf: predict_bytes(bytes, crop_stage, humidity_level)
    Inf->>Inf: Build 3 TTA views -> Softmax average across model(s)
    Inf->>KB: get_disease_info(top_class)
    Inf->>Inf: _compute_context_risk_alert(category, confidence, stage, humidity)
    Inf-->>API: Diagnosis + Top-3 conditions + IPM measures
    API-->>UI: 200 JSON (no model internals exposed)
    UI-->>Farmer: Render Immediate Measures, Preventive Care & Risk Alert
```

---

## 5. Deep Learning & Inference Design

### 5.1 Dataset Preparation ([`src/dataset.py`](src/dataset.py))
- **Source:** PlantDoc Cropped Leaf Dataset (`2,572` total images).
- **Data Cleaning:**
  - Normalized long Windows filenames (`>260` chars) via deterministic MD5 suffixes to rescue 8 otherwise-unreadable training images.
  - Aligned `train` (28 folders) and `test` (27 folders) to **27 canonical classes** across **13 crops**, excluding `Tomato two spotted spider mites leaf` (2 train images, 0 test images) for `2,570` total aligned images (`2,100` train / `234` val / `236` test via `StratifiedShuffleSplit`).
- **Training Augmentation:** `RandomResizedCrop`, `RandomHorizontalFlip`, `RandomVerticalFlip`, `RandomRotation(25)`, `TrivialAugmentWide`, ImageNet normalization, and `RandomErasing(p=0.15)`.

### 5.2 Model Comparison & Selection ([`src/models.py`](src/models.py), [`src/train.py`](src/train.py))
All models were evaluated on the held-out PlantDoc test set (`236` images) using 3-view TTA:

| Model | Role | Best Val Acc | Test Acc | Macro F1 | Weighted F1 | Artifact Size |
|---|---|---:|---:|---:|---:|---:|
| `custom_cnn` | Baseline from scratch | 14.25% | 7.63% | 4.76% | 4.43% | 0.44 MB |
| `mobilenet_v2` | Transfer learning | 53.85% | 57.20% | 56.23% | 57.26% | 8.85 MB |
| `efficientnet_b0` | Fine-tuned (`features[5:]`) | 64.53% | 58.05% | 56.58% | 56.94% | 16.85 MB |
| `convnext_tiny` | Fine-tuned (`features[7:]`) | **65.81%** | 61.86% | 61.53% | 62.36% | 106.97 MB |
| `ensemble` | Soft-voting (`0.50 ConvNeXt + 0.30 EffNet + 0.20 MobileNet`) | **65.81%** | **64.83%** | **63.48%** | **64.57%** | 132.66 MB |

### 5.3 Contextual Risk Alert Rules ([`src/inference.py`](src/inference.py))
Every prediction is enriched by `_compute_context_risk_alert`:
1. **Low Visual Confidence (`confidence < 0.45`):** Advises retaking a closer, well-lit photo on a plain background or consulting an agricultural extension officer.
2. **Weather Amplification (`category in {fungal, bacterial}` and `humidity == "high"`):** Flags elevated sporulation risk and advises morning scouting without overhead watering.
3. **Reproductive Stage Protection (`category != "healthy"` and `crop_stage in {flowering, fruiting}`):** Reminds the farmer to verify pre-harvest intervals and pollinator safety before spraying.

---

## 6. Deployment Topology

```mermaid
flowchart LR
    Local["Local Machine (python run_agrosense.py)"] -->|"Uses models/best_model.pt (Ensemble, 64.83%)"| UvicornLocal["Uvicorn :8000"]
    GitHub["GitHub Repo (Arun67277/crop-disease-detection)"] -->|"render.yaml + requirements-render.txt (<100 MB files)"| Render["Render Web Service (512 MB Free Tier)"]
    Render -->|"AGROSENSE_MODEL_PATH=models/efficientnet_b0.pt"| UvicornRender["Uvicorn :$PORT"]
    DockerImg["Dockerfile (Python 3.11-slim + CPU PyTorch)"] -->|"HF Spaces / Cloud VM"| UvicornDocker["Uvicorn :8000"]
```

- **Local Execution:** [`run_agrosense.py`](run_agrosense.py) auto-selects `models/best_model.pt` when available, falling back seamlessly via `resolve_model_path()` to `models/efficientnet_b0.pt` or `models/mobilenet_v2.pt`.
- **Render Cloud Blueprint ([`render.yaml`](render.yaml)):** Installs CPU-only PyTorch wheels from [`requirements-render.txt`](requirements-render.txt) and sets `AGROSENSE_MODEL_PATH=models/efficientnet_b0.pt` to stay within GitHub's 100 MB file limit and Render Free's 512 MB RAM ceiling.
- **Containerized Deployment ([`Dockerfile`](Dockerfile)):** Builds a standalone CPU-PyTorch image exposing port `8000`.

---

## 7. Security, Reliability & Future Scale Considerations
- **Input & File Safety:** Enforces `10 MB` upload cap (`413`), strict PIL image decoding (`400` on invalid/corrupt payloads), and `HttpOnly` session cookies.
- **Scaling Path:** Replace SQLite `AuthStore` with managed PostgreSQL when scaling beyond a single web instance; move inference behind a dedicated GPU/ONNX Runtime worker queue for high-concurrency field traffic; add multilingual UI/voice advisories and live weather API integration per SIH Problem Statement 26131.
