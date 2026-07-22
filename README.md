# CarbonShift AI

Carbon-aware AI workload scheduling platform. Optimize when, where, and how to run compute workloads for lower CO2 impact.

Uses real-time carbon intensity data from the ElectricityMaps API to recommend lower-carbon time windows for running workloads.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://carbonshiftai.streamlit.app)

## Features

| Feature | Description |
|---|---|
| Smart Scheduling | Recommend best time to run workloads based on real-time carbon data |
| 24h Forecast | Predict next 24 hours of carbon intensity using polynomial regression |
| ML Forecast | XGBoost + LSTM-style ensemble path with graceful fallbacks |
| GPU Optimizer | Carbon-aware scheduling with NVIDIA and AMD GPU power profiles |
| Job Queue | Automatic carbon-aware job scheduling with deadlines |
| Alerts | Carbon intensity threshold monitoring |
| Organizations | Multi-tenant carbon tracking with budget management |
| Multi-Region | Compare carbon intensity across global regions |
| Carbon Budget | Analyze how many workloads fit within your carbon budget |

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open http://localhost:8501.

## Optional API Key

Get an API key from ElectricityMaps and create a `.env` file:

```env
ELECTRICITY_API_KEY=your_key_here
```

The app falls back to synthetic demo data when the API key is missing or the API is unavailable.

## Optional FastAPI Backend

The main Streamlit app imports the backend modules directly, so this is not required for normal use. Run it only if you want to use `frontend/App.py` or test the API endpoints.

Terminal 1:

```powershell
uvicorn backend.main:app --reload --port 8000
```

Terminal 2:

```powershell
streamlit run frontend\App.py
```

Open http://localhost:8501.

## ConstructAI Nested Project

The `construct_ai/` directory is a separate infrastructure-heavy app with Postgres, Redis, and Neo4j.

```powershell
cd construct_ai
docker-compose up --build -d
```

Open http://localhost:8501.

For a local non-Docker frontend run, set the API URL if the backend is not on localhost:

```powershell
$env:API_URL="http://localhost:8000"
streamlit run frontend\app.py
```

## Supported Regions

| Code | Region |
|---|---|
| IN | India |
| DE | Germany |
| FR | France |
| US-CAL-CISO | California (US) |
| US-NY-NYIS | New York (US) |
| GB | Great Britain |
| AU-NSW | Australia (NSW) |
| JP-TK | Japan (Tokyo) |
| BR-S | Brazil (South) |
| SE | Sweden |

## Architecture

```text
CarbonShiftAI/
|-- streamlit_app.py          # Main app
|-- backend/
|   |-- model.py              # ElectricityMaps API + forecasting
|   |-- scheduler.py          # Carbon-aware scheduling engine
|   |-- gpu_profiles.py       # GPU power profiles
|   |-- forecaster.py         # XGBoost/LSTM-style ensemble with fallbacks
|   |-- job_queue.py          # Automatic job scheduling
|   |-- alerts.py             # Carbon intensity alerts
|   `-- database.py           # SQLAlchemy models (SQLite)
|-- frontend/
|   `-- App.py                # Legacy FastAPI-connected frontend
|-- construct_ai/             # Separate ConstructAI platform
|-- requirements.txt
`-- .streamlit/config.toml
```

## Carbon Pricing

All costs are calculated in INR at Rs. 4,150 per ton of CO2.

## License

MIT
