# ConstructAI - AI Powered EPC Project Intelligence Platform

## Overview
ConstructAI is a flagship enterprise platform designed for Engineering, Procurement, and Construction (EPC) projects. It autonomously unifies Document Intelligence (RAG), Knowledge Graphs (Digital Twins), Predictive Machine Learning, Computer Vision, and Enterprise Integrations into a single AI Orchestrator.

## Core Capabilities
- **Document Intelligence**: OCR and chunking via LangChain and pgvector for instant RFI/Spec lookups.
- **Digital Twin Knowledge Graph**: Neo4j-backed relational tracking of schedule, equipment, and tasks.
- **AI Orchestrator**: A sophisticated agentic system routing user intents to specialized tools.
- **Decision Intelligence**: Rule engines predicting impact, root cause, and recommending paths forward.
- **Predictive Analytics**: Feature stores and SHAP-explainable ML models forecasting risk and cost.
- **Computer Vision**: YOLO-based Drawing parsing and defect detection from site imagery.
- **Enterprise Integrations**: Bi-directional syncing with Primavera, Procore, and SAP.
- **Executive Command Center**: Autonomous briefings, Copilot Q&A, and KPI aggregation.

## Architecture
```mermaid
graph TD;
    User-->FastAPI;
    FastAPI-->AI_Orchestrator;
    FastAPI-->Analytics_Engine;
    AI_Orchestrator-->KnowledgeGraph[Neo4j Knowledge Graph];
    AI_Orchestrator-->RAG[pgvector RAG];
    AI_Orchestrator-->DecisionEngine[Decision Intelligence];
    DecisionEngine-->MLModels[Predictive ML];
    FastAPI-->Vision[Computer Vision];
    Integrations[Enterprise Integrations]-->EventBus;
    EventBus-->KnowledgeGraph;
```

## Quick Start (Docker)
```bash
docker-compose up --build -d
```
Visit the UI at `http://localhost:8501`.

## Documentation
See `docs/` for the complete Architecture Guide, API Guide, and Deployment Guide.
