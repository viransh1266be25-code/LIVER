# HepatoCare AI: An Explainable AI-Based Liver Disease Risk Screening and Patient Education Platform

**HepatoCare AI** is an open-science, trustworthy educational research prototype designed for explainable AI-based liver disease risk screening, laboratory report OCR extraction, and comprehensive patient education.

> **IMPORTANT MEDICAL & RESEARCH DISCLAIMER**:
> HepatoCare AI is strictly an educational research prototype and **NOT a medical diagnostic device**. It does not provide medical diagnoses, treatment recommendations, or clinical prevention. Always consult a qualified healthcare professional for clinical decisions.

---

## Key Features

- **Explainable AI (SHAP)**: Plain-language feature attributions showing how each clinical parameter influences screening scores relative to dataset baselines.
- **Strict ML Feature Integrity**: The ML model is trained **exclusively** on 10 verified clinical laboratory features from the UCI ILPD dataset. Contextual symptoms and medical history are strictly isolated from the model payload.
- **Laboratory Report OCR Parser**: Parse PDF and image lab reports with pattern matching and mandatory human-in-the-loop verification before running AI analysis.
- **Urgent Care Red-Flag Triage**: Automatic emergency alert triggers for critical symptoms (e.g., vomiting blood, acute encephalopathy, black tarry stools).
- **Zero-Retention Ephemeral Privacy**: Patient data is processed in ephemeral memory and immediately cleared after the session.
- **Multilingual Support**: Built-in support for **English** and **Hindi**.

---

## System Architecture

```
hepato-care-ai/
├── frontend/                     # React + TypeScript + Vite + Tailwind CSS
│   ├── src/
│   │   ├── components/           # UI Components (Navbar, Footer, Wizard, OCR, SHAP, Risk Gauge)
│   │   ├── pages/                # 10 Pages (Landing, HowItWorks, Assessment, Upload, Results, Education, Transparency, Privacy, About, NotFound)
│   │   ├── i18n/                 # Translation Dictionaries (English & Hindi)
│   │   ├── services/             # Axios API Client
│   │   └── types/                # TypeScript Interfaces
├── backend/                      # Python FastAPI REST Server
│   ├── app/
│   │   ├── api/v1/               # Health, Model Card, Assessment, Report Extract, Education, Data Delete
│   │   ├── schemas/              # Pydantic Schemas with strict field isolation
│   │   ├── services/             # Inference Engine, OCR Parser, Education Service
│   │   └── main.py               # FastAPI App
│   └── tests/                    # API Integration Tests
├── ml/                           # ML Pipeline & Data Workbench
│   ├── data/                     # Dataset storage & provenance
│   ├── src/                      # Dataset loader, pure-NumPy Logistic Regression / Random Forest, cross-validator, model card generator
│   ├── models/                   # Serialized pipeline artifacts (.joblib & model_card.json)
│   └── tests/                    # Pipeline unit tests & schema boundary checks
└── docs/                         # Research Paper, Model Card, Dataset Datasheet
```

---

## Local Installation & Launch

### Prerequisites
- Python 3.11+ (or `uv` package manager)
- Node.js v18+ and `npm`

### 1. Run Machine Learning Pipeline & Train Model
```bash
# From workspace root
uv run --with numpy --with joblib --with ucimlrepo python -m ml.src.train
```

### 2. Run Test Suite
```bash
$env:PYTHONPATH="backend;ml;ml/src;."
uv run --with pytest --with fastapi --with uvicorn --with pydantic --with pydantic-settings --with python-multipart --with httpx --with numpy --with joblib --with ucimlrepo python -m pytest ml/tests backend/tests
```

### 3. Launch Backend REST API (FastAPI)
```bash
$env:PYTHONPATH="backend;ml;ml/src;."
uv run --with fastapi --with uvicorn --with pydantic --with pydantic-settings --with python-multipart --with numpy --with joblib uvicorn backend.app.main:app --reload --port 8000
```
Open API documentation at: `http://localhost:8000/docs`

### 4. Launch Frontend Web App (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
Open application at: `http://localhost:5173`

---

## License & Citation

Licensed under the MIT License for educational research purposes.

**Dataset Citation**:
> UCI Machine Learning Repository. *Indian Liver Patient Dataset (ILPD)*. [https://archive.ics.uci.edu/dataset/225/ilpd+indian+liver+patient+dataset](https://archive.ics.uci.edu/dataset/225/ilpd+indian+liver+patient+dataset)
