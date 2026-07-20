# API Reference Guide

ConstructAI provides a modular REST API built with FastAPI. All endpoints follow the `/api/v1` namespace (implied by router prefixes).

## Core Services
1. **Authentication (`/auth`)**: JWT-based RBAC enforcement.
2. **Documents (`/documents`)**: OCR and RAG embedding pipelines.
3. **Knowledge Graph (`/graph`)**: Cypher-backed Digital Twin querying.
4. **AI Orchestrator (`/ai`)**: Central intelligence loop (`/ai/chat`).
5. **Decision Engine (`/decision`)**: Rules, Root Cause, and Impact Analysis.
6. **Machine Learning (`/ml`)**: Predictive pipeline and SHAP explainability.
7. **Computer Vision (`/vision`)**: YOLOv11 and OCR drawing integrations.
8. **Integrations (`/integrations`)**: External Webhooks and system syncing.
9. **Analytics (`/analytics`)**: Executive Dashboards and Portfolio Intelligence.

For the full OpenAPI spec, visit `http://localhost:8000/docs` while the server is running.
