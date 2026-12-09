# PS-12: Industrial Energy Optimisation & Anomaly Detection

A CPU-efficient Python & Streamlit platform for steel-plant energy demand forecasting, multivariate anomaly detection with plain-English explanations, Time-of-Day (ToD) MILP schedule optimization, multilingual support (**English**, **हिंदी**, **తెలుగు**), and a separated FastAPI Smart-Meter API..

## Project Structure

```text
AIHack26-PS12-SynapseSix/
├── src/                                  # Backend ML, Optimization, Pipeline, Secrets, API & Tests
│   ├── api/
│   │   ├── __init__.py
│   │   └── meter_server.py               # Standalone FastAPI Smart-Meter API (port 8001)
│   ├── app_layer/
│   │   ├── __init__.py
│   │   └── service.py                    # Unified application service layer & timers
│   ├── config/
│   │   ├── __init__.py
│   │   └── secrets.py                    # .env / os.getenv secret loader (backend-only)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── anomaly_detector.py           # Isolation Forest + idle-load rules & Z-scores
│   │   └── forecaster.py                 # CPU LightGBM (optional Prophet) forecaster
│   ├── optimization/
│   │   ├── __init__.py
│   │   ├── scheduler.py                  # PuLP MILP 24-hour machine schedule optimizer
│   │   └── tariff.py                     # Configurable Time-of-Day tariff table
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── features.py                   # Lag, rolling, cyclical & shift features + 80/20 split
│   │   ├── fetch_store.py                # UCI CSV loader, synthetic fallback, Judge CSV/Excel upload
│   │   ├── live_connector.py             # Smart-Meter API client with offline CSV fallback
│   │   └── preprocess.py                 # Schema validation, cleaning & 1h/1D resampling
│   └── tests/
│       ├── __init__.py
│       ├── test_i18n.py                  # Multilingual UI & navigation tests (en/hi/te)
│       ├── test_meter_api.py             # Smart-Meter API auth (401/200) & spike injection tests
│       └── test_smoke.py                 # End-to-end pipeline & SLA smoke tests
├── app/                                  # Streamlit Frontend (Light Aesthetic + 3D Home + i18n)
│   ├── app.py                            # Main dashboard entrypoint & persistent top navbar
│   ├── assets/                           # Static frontend assets
│   ├── i18n/
│   │   ├── __init__.py
│   │   └── translations.py               # English, Hindi, and Telugu translations
│   └── views/
│       ├── __init__.py
│       ├── anomalies.py                  # Waste & Alerts view
│       ├── forecast.py                   # Power Forecast view
│       ├── home.py                       # 3D animated Home landing page & 3-step guide
│       ├── optimization.py               # Smart Schedule view
│       ├── overview.py                   # Today's Factory Power Summary view
│       ├── reports.py                    # Download Reports view
│       └── theme.py                      # Light theme CSS & Plotly helpers
├── notebook/
│   └── 01_energy_eda_and_model_benchmark.ipynb  # EDA & end-to-end model benchmarks
├── data/
│   └── raw/                              # Raw UCI CSV / synthetic fallback telemetry
├── .streamlit/
│   └── config.toml                       # Light Streamlit theme configuration
├── .env.example                          # Template for METER_API_URL and METER_API_KEY
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup & Run Commands

```powershell
# 1. Create & activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment secrets (copy .env.example -> .env)
Copy-Item .env.example .env

# 4. Run full test suite
pytest -v src/tests/
```

### 2-Terminal Launch

- **Terminal 1 (Smart-Meter API on port 8001):**
```powershell
.\.venv\Scripts\python.exe -m uvicorn src.api.meter_server:app --port 8001
```

- **Terminal 2 (Streamlit UI):**
```powershell
.\.venv\Scripts\python.exe -m streamlit run app/app.py
```
