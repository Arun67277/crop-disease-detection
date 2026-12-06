# AgroSense — Early Detection & Management of Crop Diseases and Pest Infestation

Minor Project (V Semester B.Tech CSE – Data Science, Oriental Institute of Science & Technology, Bhopal) aligned with Smart India Hackathon Problem Statement **26131**.

## Features
- **Deep Learning Model Comparison (PyTorch)**:
  - **Baseline Custom CNN** (4-block convolutional network trained from scratch)
  - **MobileNetV2 Transfer Learning** (two-stage fine-tuning with data augmentation, label smoothing, and class-weighted loss)
- **Automated EDA & Evaluation**:
  - Class alignment check across `train` and `test` splits (27 canonical classes across 13 crop species)
  - Generates accuracy, macro/weighted precision, recall, F1-score, confusion matrix, training curves, and model comparison plots
- **FastAPI Backend + Responsive Web Frontend**:
  - `POST /api/predict` — Leaf image diagnosis with Top-3 confidence scores, contextual field risk alerts, and Integrated Pest & Disease Management (IPM) guidance
  - `GET /api/metrics` — Live evaluation metrics & visualizations
  - `GET /api/classes` — Searchable catalog of all 27 crop/disease classes
  - `GET /api/health` — Model readiness & metadata
- **Optional Streamlit App** (`streamlit_app.py`) for quick academic demo alongside the FastAPI web app.

## Project Structure
```text
agrosense/
├── backend/
│   └── main.py              # FastAPI server + static UI hosting
├── frontend/
│   ├── index.html           # Responsive web dashboard
│   ├── styles.css
│   ├── app.js
│   └── samples/             # 1-click demo leaf images
├── src/
│   ├── dataset.py           # PlantDoc alignment, EDA & augmentation
│   ├── disease_kb.py        # 27-class agronomic IPM knowledge base
│   ├── inference.py         # Model loader & prediction wrapper
│   ├── models.py            # CustomCNN & MobileNetV2 builders
│   └── train.py             # End-to-end training & evaluation pipeline
├── tests/
│   └── test_app.py          # Pytest + FastAPI TestClient suite
├── models/                  # Saved checkpoints (best_model.pt, etc.)
├── outputs/                 # EDA & evaluation charts + JSON report
├── streamlit_app.py         # Optional Streamlit UI
├── Dockerfile
├── render.yaml
└── requirements.txt
```

## Quick Start (Local)

1. **Install dependencies** (already installed in your Python environment if running locally):
   ```bash
   pip install -r requirements.txt
   ```

2. **Train & Evaluate Models** (already completed when `models/best_model.pt` exists):
   ```bash
   python -m src.train
   ```

3. **Run Directly Using the Single Launcher (`run_agrosense.py`)**:
   - **Launch Web App & API (opens browser automatically):**
     ```bash
     python run_agrosense.py
     ```
   - **Predict a single leaf image directly from terminal:**
     ```bash
     python run_agrosense.py --image frontend/samples/tomato_early_blight.jpg
     ```
   - Or start Uvicorn manually:
     ```bash
     uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
     ```
   Open **http://127.0.0.1:8000** in your browser (interactive API docs at **http://127.0.0.1:8000/docs**).

4. **Run the Optional Streamlit UI**:
   ```bash
   streamlit run streamlit_app.py
   ```

5. **Run Automated Tests**:
   ```bash
   pytest -v
   ```

## Deployment Guide

### Option A: Deploy to Render (Free / Hobby Python Web Service)
1. Push this `agrosense/` folder to a GitHub repository (ensure `models/best_model.pt` and `outputs/` are committed; `data/` is excluded via `.gitignore`).
2. Sign in to [Render](https://render.com) -> **New +** -> **Blueprint** (or **Web Service**), connect your GitHub repo.
3. Render automatically reads `render.yaml`:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - Health Check Path: `/api/health`

### Option B: Deploy with Docker (Any Cloud / VPS / Hugging Face Spaces)
```bash
docker build -t agrosense .
docker run -p 8000:8000 agrosense
```
For **Hugging Face Spaces** (Docker SDK): create a Space choosing **Docker**, upload this project (or push via Git), and set `app_port: 8000` in the Space `README.md` metadata.
