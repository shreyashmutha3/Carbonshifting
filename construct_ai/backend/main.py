from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import auth, documents, graph, ai, decision, ml, vision, integrations, analytics, compliance_router
from .database.session import engine, Base
from fastapi import Depends
from .core.security import get_current_user
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from .core.limiter import limiter

# Base.metadata.create_all(bind=engine) # Removed for P1 (Alembic Migration Strategy)

app = FastAPI(
    title="ConstructAI API",
    description="AI Powered EPC Project Intelligence Platform",
    version="1.0.0"
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(documents.router, prefix="/documents", tags=["Documents"], dependencies=[Depends(get_current_user)])
app.include_router(graph.router, prefix="/graph", tags=["Knowledge Graph"], dependencies=[Depends(get_current_user)])
app.include_router(ai.router, prefix="/ai", tags=["AI Orchestrator"], dependencies=[Depends(get_current_user)])
app.include_router(decision.router, prefix="/decision", tags=["Decision Intelligence"], dependencies=[Depends(get_current_user)])
app.include_router(ml.router, prefix="/ml", tags=["Machine Learning"], dependencies=[Depends(get_current_user)])
app.include_router(vision.router, prefix="/vision", tags=["Computer Vision"], dependencies=[Depends(get_current_user)])
app.include_router(integrations.router, prefix="/integrations", tags=["Integrations & Webhooks"], dependencies=[Depends(get_current_user)])
app.include_router(analytics.router, prefix="/analytics", tags=["Executive Analytics"], dependencies=[Depends(get_current_user)])
app.include_router(compliance_router.router, prefix="/compliance", tags=["Compliance Agent"], dependencies=[Depends(get_current_user)])

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "ConstructAI API"}

@app.get("/live")
def liveness_probe():
    return {"status": "alive"}

@app.get("/ready")
def readiness_probe():
    # In production, this would check DB/Redis connectivity
    return {"status": "ready"}

@app.get("/metrics")
def metrics():
    # In production, this would return Prometheus formatted metrics using prometheus_client
    return "constructai_requests_total 1500\nconstructai_errors_total 12\n"
