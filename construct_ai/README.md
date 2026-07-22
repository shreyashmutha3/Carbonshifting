# ConstructAI - Autonomous EPC Project Intelligence Platform 🏆

*(Built for the Hackathon: Industrial Intelligence in Infrastructure Construction)*

## Overview
ConstructAI is a **Hackathon-Winning Enterprise Platform** designed to solve the massive complexities of hyperscale Data Centre Engineering, Procurement, and Construction (EPC). 

Moving beyond passive "Systems of Record" (like Procore or Autodesk), ConstructAI is an **Active System of Intelligence**. It autonomously unifies Document Intelligence (RAG), Knowledge Graphs, Predictive Machine Learning, Computer Vision, and Global Supply Chain tracking into a single Multi-Agent Orchestrator.

## 🚀 Hackathon Winning Innovations
- **Autonomous RFI Resolution:** AI auto-drafts RFI responses by cross-referencing DWGs, specs, and historical data.
- **Self-Healing Project Schedule:** Automatically proposes schedule re-baselining based on real-time global supply chain API data.
- **Spec-to-Submittal RAG Validator:** Instantly highlights deviations between a vendor's PDF manual and the master Tier IV specs.
- **Living Knowledge Graph (Neo4j):** Maps the blast radius of a delayed transformer directly to the electrician's task and the downstream server room commissioning.
- **Vendor Trust Score (VTS):** ML-driven dynamic scoring of vendors based on past delivery timelines and quality audits.
- **Live Quality Copilot (Computer Vision):** Real-time mobile OCR and YOLOv8 CV that validates installed equipment against approved submittals on-site.

## 🏗️ Architecture
Our enterprise-grade architecture is designed for scale, speed, and intelligence.

```mermaid
graph TD;
    User-->FastAPI;
    FastAPI-->AgentOrchestrator[15+ Agent Swarm Orchestrator];
    AgentOrchestrator-->KnowledgeGraph[Neo4j Knowledge Graph];
    AgentOrchestrator-->RAG[pgvector Semantic Search];
    AgentOrchestrator-->DecisionEngine[Decision Intelligence];
    DecisionEngine-->MLModels[XGBoost Predictive ML];
    FastAPI-->Vision[YOLOv8 Computer Vision];
    Integrations[Supply Chain / IoT / ERP]-->EventBus;
    EventBus-->KnowledgeGraph;
```

## 🧠 Multi-Agent Swarm
Powered by LangGraph/LangChain, a fleet of specialized agents monitor the project 24/7:
- `Spec Compliance Agent`
- `Schedule Risk Agent`
- `Quality Inspection Agent`
- `Supply Chain Agent`
- `Executive Dashboard Agent`

## 📊 Business Impact & ROI
A 1% reduction in schedule delays on a $500M data centre yields $5M in savings. ConstructAI targets the root cause of delays (spec deviations, vendor delays, RFI bottlenecks), effectively paying for itself by preventing a single Tier IV commissioning failure.

## 🚀 Quick Start (Docker)
Ensure Docker and Docker Compose are installed.
```bash
docker-compose up --build -d
```
Visit the AI Command Center at `http://localhost:8502`.

## 📚 Hackathon Deliverables
All required deliverables are located in the `docs/` folder:
- `docs/pitch_deck.md` - The 15-slide presentation deck.
- `docs/architecture.md` - In-depth technical architecture diagrams.
- `docs/api_guide.md` - API Endpoints documentation.
