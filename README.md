# CarbonShift AI & ConstructAI Platform 🌍🏗️

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://carbonshiftai.streamlit.app)

A unified platform combining **Carbon-aware AI Workload Scheduling** and an **Autonomous EPC Project Intelligence Platform** built for complex hyperscale data center construction and enterprise management.

## 🌟 Overview

### 1. CarbonShift AI (Workload Optimizer)
Optimize when, where, and how to run compute workloads for lower CO2 impact. By utilizing real-time carbon intensity data (via ElectricityMaps API), the system recommends lower-carbon time windows for running heavy compute and ML workloads.

### 2. ConstructAI (EPC Intelligence)
A hackathon-winning enterprise platform designed for Data Centre Engineering, Procurement, and Construction (EPC). Moving beyond passive "Systems of Record", ConstructAI is an **Active System of Intelligence** that autonomously unifies Document Intelligence (RAG), Knowledge Graphs, Predictive Machine Learning, Computer Vision, and Global Supply Chain tracking via a Multi-Agent Swarm.

---

## 🏗️ System Architecture

Our enterprise-grade architecture is designed for scale, speed, and intelligence, coordinating multiple microservices, real-time event buses, and AI agent swarms.

```mermaid
graph TD
    App[Web/Mobile App] --> API[FastAPI API Gateway]
    
    API --> Auth[Auth / JWT]
    API --> Orchestrator[Multi-Agent Orchestrator]
    API --> Core[Core Services]
    
    Orchestrator --> Agents[15+ Specialized AI Agents]
    
    Agents --> LLM[LLM Gateway / OpenAI]
    Agents --> RAG[RAG Pipeline]
    
    RAG --> PgVector[(PgVector / Pinecone)]
    RAG --> Neo4j[(Neo4j Knowledge Graph)]
    
    Core --> Postgres[(PostgreSQL)]
    Core --> Redis[(Redis Cache)]
    Core --> Celery[Celery Task Queue]
    
    Celery --> Kafka[Kafka Event Bus]
    Kafka --> APIs[IoT / Primavera / Procore APIs]
```

## 🗄️ Entity Relationship Diagram

The knowledge graph and relational databases map complex project dependencies, ensuring that a delay in one component (e.g., equipment delivery) immediately flags associated downstream tasks and RFIs.

```mermaid
erDiagram
    PROJECT ||--o{ DOCUMENT : "contains"
    DOCUMENT ||--o{ RFI : "triggers"
    PROJECT ||--o{ TASK : "has"
    TASK ||--o{ EQUIPMENT : "uses"
    EQUIPMENT ||--o{ VENDOR : "supplied_by"
```

---

## 🚀 Key Features

### 🟢 Carbon & Compute Optimization
| Feature | Description |
|---|---|
| **Smart Scheduling** | Recommend best time to run workloads based on real-time carbon data |
| **24h Forecast** | Predict next 24 hours of carbon intensity using polynomial regression |
| **ML Forecast** | XGBoost + LSTM-style ensemble path with graceful fallbacks |
| **GPU Optimizer** | Carbon-aware scheduling with NVIDIA and AMD GPU power profiles |
| **Job Queue & Alerts** | Automatic carbon-aware job scheduling with deadlines and intensity alerts |
| **Multi-Region** | Compare carbon intensity across global regions and manage carbon budgets |

### 🏢 Autonomous Construction Intelligence
| Feature | Description |
|---|---|
| **Autonomous RFI Resolution** | AI auto-drafts RFI responses by cross-referencing DWGs, specs, and historical data. |
| **Self-Healing Schedule** | Automatically proposes schedule re-baselining based on real-time global supply chain API data. |
| **Spec-to-Submittal RAG** | Instantly highlights deviations between a vendor's PDF manual and the master Tier IV specs. |
| **Living Knowledge Graph** | Maps the blast radius of delayed equipment directly to tasks and commissioning logic. |
| **Vendor Trust Score (VTS)** | ML-driven dynamic scoring of vendors based on past delivery timelines and quality audits. |
| **Live Quality Copilot** | Real-time mobile OCR and YOLOv8 CV to validate installed equipment on-site. |

---

## 🧠 Multi-Agent Swarm

Powered by LangGraph/LangChain, a fleet of specialized agents monitor the project 24/7:
- **Spec Compliance Agent:** Constantly verifies submittals against master specifications.
- **Schedule Risk Agent:** Monitors external variables (weather, supply chain) to predict delays.
- **Quality Inspection Agent:** Analyzes site photos against approved drawings.
- **Supply Chain Agent:** Tracks vendor deliveries and updates Vendor Trust Scores.
- **Executive Dashboard Agent:** Summarizes global project health for stakeholders.

---

## 💻 Quick Start Guide

### 1. CarbonShift Core & Streamlit App

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```
*Access the dashboard at http://localhost:8501.*

**Optional API Key:**
Get an API key from ElectricityMaps and create a `.env` file:
```env
ELECTRICITY_API_KEY=your_key_here
```
*(The app falls back to synthetic demo data when the API key is missing or unavailable).*

### 2. FastAPI Backend (Optional)
Run the backend separately to test API endpoints or use the legacy frontend.

**Terminal 1 (Backend):**
```powershell
uvicorn backend.main:app --reload --port 8000
```
**Terminal 2 (Frontend):**
```powershell
streamlit run frontend\App.py
```

### 3. ConstructAI Platform (Docker)
The `construct_ai/` directory contains the infrastructure-heavy EPC platform (Postgres, Redis, Neo4j).

```powershell
cd construct_ai
docker-compose up --build -d
```
*Access the AI Command Center at http://localhost:8501.*

---

## 🌍 Supported Carbon Regions

| Code | Region | Code | Region |
|---|---|---|---|
| **IN** | India | **GB** | Great Britain |
| **DE** | Germany | **AU-NSW** | Australia (NSW) |
| **FR** | France | **JP-TK** | Japan (Tokyo) |
| **US-CAL-CISO** | California (US) | **BR-S** | Brazil (South) |
| **US-NY-NYIS** | New York (US) | **SE** | Sweden |

> **Note:** All carbon pricing and costs are calculated in INR at Rs. 4,150 per ton of CO2.

## 📁 Repository Structure

```text
CarbonShiftAI/
|-- streamlit_app.py          # Main app
|-- backend/
|   |-- model.py              # ElectricityMaps API + forecasting
|   |-- scheduler.py          # Carbon-aware scheduling engine
|   |-- forecaster.py         # ML ensemble forecaster
|   `-- ...                   # job queues, profiles, db
|-- frontend/                 # Legacy frontend
|-- construct_ai/             # Autonomous EPC Platform (Docker, Compose)
|   |-- backend/              # FastAPI & Orchestrator
|   |-- frontend/             # AI Command Center UI
|   `-- docker-compose.yml    # Infra stack (Neo4j, Postgres, Redis)
`-- requirements.txt
```

## 📜 License
MIT License
