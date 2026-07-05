# 💧 HydroSight — Integrated Water Intelligence Platform

> Reservoir Forecasting + Hydropower Optimization + AquaLens ESG Analytics

![Python](https://img.shields.io/badge/Python-3.11-blue)
![XGBoost](https://img.shields.io/badge/XGBoost-2.0-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-green)

---

## 🏗️ Project Architecture
HydroSight combines 3 integrated projects:
Project 1 — Water Reservoir Forecasting (Module 1)
└─ 90-day storage forecasting using LSTM + Prophet
Project 2 — HydroSight Generation Intelligence (Modules 2-4)
└─ XGBoost generation forecast + MAPIE intervals
└─ SciPy linprog multi-objective optimization
└─ Drought/Flood risk + Isolation Forest anomaly detection
Project 3 — AquaLens Corporate Water Risk (Module 5)
└─ ESG water risk scoring (50 companies, 8 sectors)
└─ Prophet groundwater depletion forecast to 2030
└─ K-Means sector benchmarking
└─ Folium geospatial intelligence map

---

## 📁 Folder Structure
HydroSight/
├── data/
│   ├── processed/          # Generated CSVs
│   ├── synthetic/          # Turbine profiles
│   └── generate_synthetic_data.py
├── modules/
│   ├── water_forecasting/  # Module 1
│   ├── generation_forecasting/ # Module 2
│   ├── optimization/       # Module 3
│   ├── risk_intelligence/  # Module 4
│   ├── aqualens/           # Module 5
│   ├── xai/                # Module 6
│   ├── llm/                # Module 7
│   └── dashboard/          # Module 8 (Streamlit)
├── api/                    # FastAPI backend
├── scripts/                # Training + evaluation
├── notebooks/              # 8 Jupyter notebooks
├── models/saved/           # Trained model artifacts
├── config/                 # Settings + constants
├── utils/                  # Data loaders + metrics
── requirements.txt

---

## ⚡ Quick Start

### 1. Clone & Setup Environment
```bash
git clone <repo-url>
cd HydroSight
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Generate Synthetic Data
```bash
python data/generate_synthetic_data.py
```
**Output:** 6 CSV files in `data/processed/` and `data/synthetic/`
- `reservoir_data.csv` — 36,530 rows (10 reservoirs × 10 years)
- `corporate_water_risk.csv` — 350 rows (50 companies × 7 years)
- `groundwater_data.csv` — 1,800 rows (30 districts × quarterly)
- `district_rainfall.csv`, `reservoir_metadata.csv`, `turbine_profiles.csv`

### 3. Setup MLflow
```bash
python scripts/setup_mlflow.py
```

### 4. Train All Models
```bash
# Train single reservoir (faster, for testing)
python scripts/train_all_models.py --reservoir "Bhakra Nangal"

# Train all 10 reservoirs
python scripts/train_all_models.py --all
```
**Output:** Model files saved to `models/saved/`
- `xgb_generation_*.pkl` — XGBoost generation models
- `mapie_generation_*.pkl` — Conformal prediction models
- `anomaly_detector_*.pkl` — Isolation Forest models
- `sector_benchmark.pkl` — K-Means clustering

### 5. Launch Dashboard
```bash
streamlit run modules/dashboard/app.py
```
Open: **http://localhost:8501**

### 6. Launch API
```bash
python run_api.py
```
Open: **http://localhost:8000/docs** (Swagger UI)

### 7. Launch MLflow UI
```bash
mlflow ui --backend-store-uri file:///absolute/path/to/HydroSight/mlflow_runs
```
Open: **http://localhost:5000**

```bash
# Copy environment file
cp .env.example .env
# Edit .env and add GEMINI_API_KEY (optional)

# Build and run
docker-compose up --build

python start_hydrosight.py
# Access:
# Dashboard : http://localhost:8501
# API       : http://localhost:8000/docs
# MLflow    : http://localhost:5000
```

---

## 📓 Jupyter Notebooks

```bash
pip install jupyter
jupyter notebook notebooks/
```

| Notebook | Description |
|----------|-------------|
| 01_data_exploration | Dataset analysis, correlations, seasonal patterns |
| 02_water_level_forecasting | Storage forecast, water balance analysis |
| 03_generation_forecasting_benchmark | XGBoost vs baseline + conformal intervals |
| 04_optimization_analysis | Power Priority vs Water Security scenarios |
| 05_risk_intelligence | Drought/flood alerts + anomaly detection |
| 06_aqualens_water_risk | Corporate ESG scoring + geospatial map |
| 07_xai_shap_analysis | SHAP global/local explanations |
| 08_full_pipeline_demo | End-to-end pipeline demonstration |

---

## 🌐 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/forecast/storage` | 90-day storage forecast |
| GET | `/forecast/demand` | Sector-wise demand forecast |
| GET | `/forecast/reservoirs` | List all reservoirs |
| GET | `/generation/forecast` | MW forecast with P10/P90 |
| GET | `/generation/summary` | Current generation KPIs |
| GET | `/release/optimize` | Release schedule optimization |
| GET | `/alerts/alerts` | Drought + flood + anomaly alerts |
| GET | `/alerts/anomalies` | Recent anomaly events |
| GET | `/corporate/water-risk/{company}` | Company water risk score |
| GET | `/corporate/sector-summary` | Sector risk rankings |
| GET | `/corporate/top-risk` | Top N risky companies |
| GET | `/groundwater/forecast` | District groundwater to 2030 |
| GET | `/groundwater/districts` | List all districts |

---

## 📊 Dashboard Pages

| Page | Description |
|------|-------------|
| 💧 Reservoir Overview | Storage gauge, 90-day forecast, water balance, all-reservoir table |
| 📊 Water Demand | Sector demand forecast, rainfall correlation, district rainfall |
| 🏔️ Storage Intelligence | Percentile bands, year-wise comparison, sedimentation proxy |
| 🌦️ Climate Scenarios | Power Priority vs Water Security optimization with download |
| 🚨 Alert Center | Drought/flood alerts, anomaly table, all-reservoir risk status |
| 🔬 Model Benchmarking | XGBoost metrics, SHAP waterfall, dependence plots, commentary |
| ⚡ Hydropower Generation | MW forecast P10/P90, turbine hill chart, revenue estimation |
| 🏭 AquaLens | Company scorecard, sector clusters, groundwater map |

---

## 🔬 Research Depth

| Component | Methodology |
|-----------|-------------|
| Generation Forecasting | XGBoost vs Prophet benchmark on RMSE/MAE/R² |
| Uncertainty Quantification | Split-conformal prediction — distribution-free 90% coverage |
| Optimization | SciPy HiGHS linear programming — dual scenario trade-off |
| Explainability | SHAP TreeExplainer — global + local + seasonal analysis |
| Anomaly Detection | Isolation Forest — 5% contamination, 4-class type labeling |
| ESG Scoring | Weighted composite score — 5 risk drivers |
| Clustering | K-Means k=4 — water-risk archetype labeling |

---

## 🛠️ Tech Stack

| Layer | Tools |
|-------|-------|
| Forecasting | XGBoost, Prophet, LSTM (TensorFlow) |
| Uncertainty | Split-Conformal Prediction |
| Optimization | SciPy linprog (HiGHS) |
| Explainability | SHAP TreeExplainer |
| Anomaly Detection | Isolation Forest (sklearn) |
| Geospatial | GeoPandas, Folium |
| Dashboard | Streamlit, Plotly |
| API | FastAPI, Uvicorn |
| LLM | LangChain + Google Gemini |
| MLOps | MLflow experiment tracking |
| Data | CWC, IMD, NASA POWER (+ synthetic) |

---

## 💼 Job Market Fit

| Region | Target Employers |
|--------|-----------------|
| India — Hydropower | NHPC, THDC, SJVN, NTPC Hydro, Greenko |
| India — Utilities | Tata Power, Adani Green, Torrent Power |
| India — Government | CWC, CEA, Jal Shakti Ministry |
| India — Consulting | Deloitte Energy, Accenture Sustainability |
| India — IT | TCS, Infosys Energy, LTIMindtree |
| Germany | Voith Hydro, Andritz Hydro, Siemens Energy |
| Global — ESG | EY Climate Risk, PwC ESG Advisory |

---

## 🔑 Environment Variables

```bash
# .env
GEMINI_API_KEY=your_key_here   # https://aistudio.google.com/app/apikey
MLFLOW_URI=file:///path/to/HydroSight/mlflow_runs
API_HOST=0.0.0.0
API_PORT=8000
```

---

## 📋 Full Execution Order

```bash
# 1. Setup
pip install -r requirements.txt
python data/generate_synthetic_data.py
python scripts/setup_mlflow.py

# 2. Train
python scripts/train_all_models.py --all

# 3. Evaluate
python scripts/evaluate_models.py

# 4. Generate Report
python scripts/generate_report.py --reservoir "Bhakra Nangal"

# 5. Run Services
streamlit run app.py   # Terminal 1
python run_api.py                         # Terminal 2
mlflow ui --backend-store-uri file:///path/to/mlflow_runs  # Terminal 3

# 6. Notebooks
jupyter notebook notebooks/

# Local (subsequent runs — skips data+training)
python start_hydrosight.py

# Force retrain models
python start_hydrosight.py --retrain