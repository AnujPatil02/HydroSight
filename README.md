<div align="center">

# 💧 HydroSight
### Integrated Reservoir Intelligence & Hydropower Generation Optimization Platform

*Forecasting • Optimization • Risk Analytics • ESG Water Intelligence — across 10 major Indian reservoirs*

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-2.0-EA5B0C)
![TensorFlow](https://img.shields.io/badge/TensorFlow-LSTM-FF6F00?logo=tensorflow&logoColor=white)
![Prophet](https://img.shields.io/badge/Prophet-Time--Series-0068B5)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-FF4B4B?logo=streamlit&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?logo=fastapi&logoColor=white)
![MLflow](https://img.shields.io/badge/MLflow-Experiment%20Tracking-0194E2)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

[**Live Demo**](#) · [**Dashboard Screenshots**](#-dashboard-preview) · [**API Docs**](#-api-reference)

</div>

---

## 📌 Overview

HydroSight is a full-stack water intelligence platform that unifies three operational problems dam operators solve in isolation — **how much water will be available, how much power can be generated, and how much financial/ecological risk a basin carries** — into one decision-support system.

Built across **10 major Indian reservoirs** (Bhakra Nangal, Sardar Sarovar, Tehri, Hirakud, Nagarjuna Sagar, Tungabhadra, Rihand, Koyna, Srisailam, Indira Sagar), it combines time-series forecasting, multi-objective optimization, explainable AI, anomaly detection, and corporate ESG water-risk scoring behind a production-style Streamlit dashboard and FastAPI backend.

| | |
|---|---|
| **Reservoirs modeled** | 10 |
| **Dashboard pages** | 8 |
| **API endpoints** | 13 |
| **ML models** | LSTM, Prophet, XGBoost, K-Means, Isolation Forest |
| **Companies scored (AquaLens)** | 50 across 9 sectors |

---

## 🏗️ Architecture

```
Layer 1  Water Reservoir Forecasting     → LSTM + Prophet, 90-day storage forecast
Layer 2  Hydropower Generation Intel     → XGBoost vs Prophet + split-conformal intervals
Layer 3  Multi-Objective Optimization    → SciPy linprog — Power Priority vs Water Security
Layer 4  Drought & Flood Risk Engine     → Threshold-based alerts + Isolation Forest anomalies
Layer 5  AquaLens Corporate Water Risk   → ESG scoring, groundwater forecast, K-Means benchmarking
Layer 6  Explainability (XAI)            → SHAP global + local + seasonal analysis
Layer 7  LLM Operations Brief            → LangChain + Gemini plain-English reports
Layer 8  Unified Dashboard + API         → Streamlit (8 pages) + FastAPI (13 endpoints)
```

Every layer reads dam parameters from a single source of truth (`data/dam_registry.py`), eliminating hardcoded per-reservoir logic across the codebase.

---

## 🖥️ Dashboard Preview

| Command Center | Model Benchmarking | Hydropower Generation | AquaLens ESG Risk |
|---|---|---|---|
| ![overview](assets/screenshots/command_center.png) | ![benchmark](assets/screenshots/model_benchmark.png) | ![generation](assets/screenshots/generation.png) | ![aqualens](assets/screenshots/aqualens.png) |

---

## 🔬 Methodology & Research Depth

| Component | Approach | Why |
|---|---|---|
| Generation forecasting | XGBoost vs Prophet, compared on RMSE/MAE/R² | XGBoost captures non-linear head–flow–season interactions; Prophet can't |
| Uncertainty quantification | Split-conformal prediction (manual, MAPIE-free) | Distribution-free 90% coverage guarantee |
| Water release optimization | SciPy `linprog` (HiGHS) | Two scenarios — maximize generation vs guarantee downstream demand |
| Explainability | SHAP TreeExplainer | Global + local + seasonal driver analysis for every forecast |
| Anomaly detection | Isolation Forest, 5% contamination | Flags storage collapse, demand spikes, sedimentation anomalies |
| ESG risk scoring | Weighted composite (5 drivers) | WRI Aqueduct basin stress + CGWB groundwater + BRSR disclosure |
| Physics corrections | Net head = `rated_head × √(storage_pct/100)`; CWC sedimentation norms (0.5–1.0%/yr) | Domain-accurate, not formula shortcuts |

---

## 🛠️ Tech Stack

| Layer | Tools |
|---|---|
| Forecasting | XGBoost, Prophet, LSTM (TensorFlow) |
| Optimization | SciPy `linprog` |
| Explainability | SHAP |
| Anomaly Detection | Isolation Forest (scikit-learn) |
| Geospatial | GeoPandas, Folium |
| Dashboard | Streamlit, Plotly (custom "AquaCommand" theme) |
| Backend API | FastAPI, Uvicorn |
| LLM Layer | LangChain + Google Gemini |
| Experiment Tracking | MLflow |
| Data | CWC, IMD, NASA POWER, WRI Aqueduct, BRSR (+ synthetic generation) |

---

## 📁 Project Structure

```
HydroSight/
├── api/                      # FastAPI backend (13 endpoints)
│   └── routers/               forecast, generation, optimization, risk, aqualens, groundwater
├── modules/
│   ├── water_forecasting/     LSTM + Prophet storage models
│   ├── generation_forecasting/ XGBoost + Prophet + conformal prediction
│   ├── optimization/          Release scheduling + scenarios
│   ├── risk_intelligence/     Drought/flood alerts + anomaly detection
│   ├── aqualens/               ESG scoring, groundwater, geospatial, sector benchmarking
│   ├── xai/                   SHAP explainability
│   ├── llm/                   Gemini operations brief generator
│   └── dashboard/              8-page Streamlit app
├── ui/                        Theme, components, layout (custom dark UI)
├── data/                      dam_registry.py (single source of truth) + synthetic data generator
├── models/saved/               Trained model artifacts
├── notebooks/                  8 Jupyter notebooks — EDA to full pipeline demo
├── scripts/                    Training, evaluation, report generation
├── config/                     Settings + constants
├── tests/                      Unit tests per module
└── start_hydrosight.py        One-command launcher (Dashboard + API + MLflow)
```

---

## ⚡ Quick Start

```bash
git clone https://github.com/AnujPatil02/HydroSight.git
cd hydrosight-water-intelligence
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt
cp .env.example .env           # add GEMINI_API_KEY (optional)
```

**One-command launch** (auto-generates data + trains models on first run):
```bash
python start_hydrosight.py
```

| Service | URL |
|---|---|
| Dashboard | http://localhost:8501 |
| API Docs (Swagger) | http://localhost:8000/docs |
| MLflow UI | http://localhost:5000 |

<details>
<summary><b>Manual step-by-step setup</b></summary>

```bash
python data/generate_synthetic_data.py     # generates 6 CSVs (~40K rows)
python scripts/setup_mlflow.py
python scripts/train_all_models.py --all   # or --reservoir "Bhakra Nangal" for one
python scripts/evaluate_models.py

streamlit run app.py                        # Terminal 1
python run_api.py                           # Terminal 2
mlflow ui --backend-store-uri file:///path/to/mlflow_runs   # Terminal 3
```
</details>

---

## 🌐 API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/forecast/storage` | 90-day reservoir storage forecast |
| GET | `/forecast/demand` | Sector-wise water demand forecast |
| GET | `/forecast/reservoirs` | List all reservoirs |
| GET | `/generation/forecast` | MW forecast with P10/P90 bands |
| GET | `/generation/summary` | Current generation KPIs |
| GET | `/release/optimize` | Optimized release schedule |
| GET | `/alerts/alerts` | Drought + flood + anomaly alerts |
| GET | `/alerts/anomalies` | Recent anomaly events |
| GET | `/corporate/water-risk/{company}` | Company ESG water risk score |
| GET | `/corporate/sector-summary` | Sector risk rankings |
| GET | `/corporate/top-risk` | Top-N riskiest companies |
| GET | `/groundwater/forecast` | District groundwater trajectory to 2030 |
| GET | `/groundwater/districts` | List all tracked districts |

Full interactive docs at `/docs` (Swagger UI) once the API is running.

---

## 📓 Notebooks

| # | Notebook | Covers |
|---|---|---|
| 01 | `data_exploration` | EDA, correlations, seasonal patterns |
| 02 | `water_level_forecasting` | LSTM/Prophet storage forecasting |
| 03 | `generation_forecasting_benchmark` | XGBoost vs Prophet + conformal intervals |
| 04 | `optimization_analysis` | Power Priority vs Water Security scenarios |
| 05 | `risk_intelligence` | Drought/flood alerts + anomaly detection |
| 06 | `aqualens_water_risk` | ESG scoring + geospatial mapping |
| 07 | `xai_shap_analysis` | Global/local SHAP explanations |
| 08 | `full_pipeline_demo` | End-to-end walkthrough |

---

## 🎯 Skills Demonstrated

Time-series forecasting (LSTM, Prophet) · Gradient-boosted regression (XGBoost) · Conformal prediction / uncertainty quantification · Linear programming optimization (SciPy) · Explainable AI (SHAP) · Unsupervised anomaly detection & clustering (Isolation Forest, K-Means) · Geospatial analytics (Folium/GeoPandas) · REST API design (FastAPI) · MLOps (MLflow) · LLM-powered reporting (LangChain + Gemini) · Full-stack dashboard engineering (Streamlit)

---

## 💼 Target Roles

Data Scientist / ML Engineer — Energy & Utilities · Hydropower Operations Analyst · ESG/Sustainability Data Analyst · Water Resources Analytics Consultant

**Relevant employers:** NHPC, THDC, SJVN, NTPC Hydro, Tata Power, Adani Green Energy, Voith Hydro, Deloitte Energy Practice, EY Climate Risk, Tredence, Fractal Analytics

---

## 📄 License

MIT License — free to use for learning and portfolio reference.

---

<div align="center">

**Built by [Anuj Patil](https://github.com/AnujPatil02)** · [LinkedIn](#) · [Portfolio](#)

</div>


