# Architecture Guide

## The AI Brain
ConstructAI does not use multi-agent chaotic loops. Instead, it uses a central **AI Orchestrator** leveraging `LangGraph` and a `ToolRegistry`. The Intent Classifier selects exactly which tools (e.g., GraphTool, RAGTool, VisionTool) to invoke to preserve token limits and guarantee determinism.

## The Digital Twin
A **Neo4j** graph database acts as the single source of truth for relationships (e.g., `(RFI)-[:IMPACTS]->(ScheduleTask)`).

## Event Bus & Integrations
A decoupled Pub/Sub architecture (`backend/integrations/event_bus.py`) ensures vendor payloads (Primavera, Procore) normalize into the unified Domain Model without tightly coupling to core ML services.
