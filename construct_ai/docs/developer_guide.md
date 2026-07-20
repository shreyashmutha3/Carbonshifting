# Developer Guide

## Core Principles
1. **Python First**: If it can be solved with Python, DO NOT use an LLM.
2. **No Agent-to-Agent Loops**: All tools are orchestrated centrally by the `AI Orchestrator` to preserve determinism and token bounds.
3. **Domain Segregation**: Keep ML pipelines (`backend/ml/`) physically segregated from Graph Logic (`backend/graph/`) to prevent circular imports. Use the FastAPI routers or internal event bus for cross-communication.

## Running Locally
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```
