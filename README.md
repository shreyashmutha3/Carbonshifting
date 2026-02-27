# 🌍 CarbonShift AI

**Carbon-aware AI workload scheduling platform** — Optimize when, where, and how to run compute workloads for minimal CO₂ impact.

Uses real-time carbon intensity data from [ElectricityMaps API](https://www.electricitymaps.com/) to recommend the lowest-carbon time windows for running your workloads.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://carbonshiftai.streamlit.app)

---

## ✨ Features

| Feature | Description |
|---|---|
| ⚡ **Smart Scheduling** | Recommend best time to run workloads based on real-time carbon data |
| 📈 **24h Forecast** | Predict next 24 hours of carbon intensity using polynomial regression |
| 🤖 **ML Forecast** | XGBoost + LSTM ensemble for higher accuracy predictions |
| 🎮 **GPU Optimizer** | Carbon-aware scheduling with 8 GPU power profiles (NVIDIA + AMD) |
| 📋 **Job Queue** | Automatic carbon-aware job scheduling with deadlines |
| 🔔 **Alerts** | Real-time carbon intensity threshold monitoring |
| 🏢 **Organizations** | Multi-tenant carbon tracking with budget management |
| 🌍 **Multi-Region** | Compare carbon intensity across 10 global regions |
| 💰 **Carbon Budget** | Analyze how many workloads fit within your carbon budget |

## 🚀 Quick Start

### 1. Clone
```bash
git clone https://github.com/shreyashmutha3/Carbonshifting.git
cd Carbonshifting
```

### 2. Install
```bash
pip install -r requirements.txt
```

### 3. Set API Key
Get a free API key from [ElectricityMaps](https://api-portal.electricitymaps.com/).

Create `.env` file:
```
ELECTRICITY_API_KEY=your_key_here
```

### 4. Run
```bash
streamlit run streamlit_app.py
```

Open **http://localhost:8501** ✅

---

## 🌐 Supported Regions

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

## 🏗️ Architecture

```
CarbonShiftAI/
├── streamlit_app.py          # Main app (Streamlit Cloud entry)
├── backend/
│   ├── model.py              # ElectricityMaps API + forecasting
│   ├── scheduler.py          # Carbon-aware scheduling engine
│   ├── gpu_profiles.py       # GPU power profiles (8 GPUs)
│   ├── forecaster.py         # XGBoost + LSTM ensemble
│   ├── job_queue.py          # Automatic job scheduling
│   ├── alerts.py             # Carbon intensity alerts
│   └── database.py           # SQLAlchemy models (SQLite)
├── frontend/
│   └── App.py                # Legacy FastAPI-connected frontend
├── requirements.txt
└── .streamlit/config.toml
```

## 💸 Carbon Pricing

All costs are calculated in **₹ INR** at **₹4,150 per ton of CO₂** (India Carbon Credit market rate).

## 📄 License

MIT

---

Built with ❤️ for a greener future 🌱
