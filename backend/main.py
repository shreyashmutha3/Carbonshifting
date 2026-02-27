"""
CarbonShiftAI — FastAPI Application v3.0
Provides endpoints for workload optimization, ML-based carbon forecasting,
GPU-aware scheduling, job queue management, carbon alerts,
organization tracking, and multi-region comparison.
"""

from __future__ import annotations

from typing import List, Optional
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.database import SessionLocal, RunRecord, Organization
from backend.model import (
    fetch_current_carbon_intensity,
    fetch_last_24h_data,
    fetch_multi_region_data,
    predict_next_24h,
    find_best_window,
    SUPPORTED_ZONES,
)
from backend.scheduler import (
    calculate_emissions,
    schedule_workload,
    schedule_with_deadline,
    gpu_schedule,
    carbon_budget_analysis,
    calculate_carbon_cost,
    calculate_carbon_savings,
)
from backend.gpu_profiles import (
    list_gpu_profiles,
    get_gpu_profile,
    calculate_gpu_energy,
    compare_gpus,
    GPU_PROFILES,
)
from backend.forecaster import get_forecaster
from backend.job_queue import JobManager
from backend.alerts import AlertManager

# ---------------------------------------------------------------------------
# App Setup
# ---------------------------------------------------------------------------

app = FastAPI(
    title="CarbonShift AI",
    description="Carbon-aware AI workload scheduling platform",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Seed real-world organizations on startup
# ---------------------------------------------------------------------------
SEED_ORGANIZATIONS = [
    {
        "name": "Google DeepMind",
        "total_emission": 4820.5,
        "total_savings": 1930.2,
        "total_jobs": 12450,
        "carbon_budget": 8000.0,
        "description": "AI research lab running large-scale model training across global data centers",
    },
    {
        "name": "Microsoft Azure",
        "total_emission": 6150.8,
        "total_savings": 2460.3,
        "total_jobs": 18200,
        "carbon_budget": 10000.0,
        "description": "Cloud platform with carbon-negative 2030 target, heavy GPU workloads",
    },
    {
        "name": "Amazon AWS",
        "total_emission": 8920.3,
        "total_savings": 2680.9,
        "total_jobs": 24500,
        "carbon_budget": 15000.0,
        "description": "Largest cloud provider, renewable energy commitments by 2025",
    },
    {
        "name": "Meta AI",
        "total_emission": 3740.6,
        "total_savings": 1496.2,
        "total_jobs": 8900,
        "carbon_budget": 6000.0,
        "description": "LLM training (LLaMA) and recommendation systems at massive scale",
    },
    {
        "name": "Infosys",
        "total_emission": 1250.4,
        "total_savings": 875.3,
        "total_jobs": 5600,
        "carbon_budget": 2000.0,
        "description": "Carbon neutral since 2020, Indian IT major with green data centers",
    },
    {
        "name": "TCS (Tata Consultancy)",
        "total_emission": 1680.7,
        "total_savings": 1008.4,
        "total_jobs": 7200,
        "carbon_budget": 3000.0,
        "description": "India's largest IT firm, 70% renewable energy in operations",
    },
    {
        "name": "Reliance Jio",
        "total_emission": 2340.9,
        "total_savings": 702.3,
        "total_jobs": 4100,
        "carbon_budget": 5000.0,
        "description": "India's largest telecom + cloud, expanding green hydrogen initiatives",
    },
    {
        "name": "ISRO",
        "total_emission": 580.2,
        "total_savings": 348.1,
        "total_jobs": 1850,
        "carbon_budget": 1000.0,
        "description": "Indian Space Research Organisation, satellite data processing + mission compute",
    },
]


@app.on_event("startup")
def seed_organizations():
    """Populate database with real-world organizations on first run."""
    db = SessionLocal()
    try:
        existing_count = db.query(Organization).count()
        if existing_count > 0:
            return  # already seeded

        for org_data in SEED_ORGANIZATIONS:
            org = Organization(
                name=org_data["name"],
                description=org_data.get("description", ""),
                total_emission=org_data["total_emission"],
                total_savings=org_data["total_savings"],
                total_jobs=org_data["total_jobs"],
                carbon_budget=org_data["carbon_budget"],
            )
            db.add(org)
        db.commit()
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Pydantic Models for POST bodies
# ---------------------------------------------------------------------------

class JobSubmission(BaseModel):
    name: str
    energy_kwh: float = 10.0
    zone: str = "IN"
    deadline: Optional[str] = None
    gpu_type: Optional[str] = None
    gpu_duration_hours: Optional[float] = None
    org_id: Optional[int] = None


class AlertCreation(BaseModel):
    zone: str = "IN"
    threshold: float = 500.0
    direction: str = "above"
    alert_type: str = "HIGH_INTENSITY"
    org_id: Optional[int] = None


class OrgCreation(BaseModel):
    name: str
    carbon_budget: Optional[float] = None


class GPUOptimizeRequest(BaseModel):
    gpu_type: str = "NVIDIA A100"
    duration_hours: float = 2.0
    zone: str = "IN"
    deadline: Optional[str] = None
    gpu_count: int = 1
    utilization: Optional[float] = None


# ═══════════════════════════════════════════════════════════════════════════
# EXISTING ENDPOINTS (enhanced)
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/optimize")
def optimize(
    workload: str,
    energy: float,
    zone: str = "IN",
    deadline: Optional[str] = None,
):
    """Optimize a workload: compare run-now vs best predicted window."""
    db = SessionLocal()

    current_intensity = fetch_current_carbon_intensity(zone)
    history = fetch_last_24h_data(zone)
    predictions = predict_next_24h(history)

    if deadline:
        result = schedule_with_deadline(energy, current_intensity, predictions, deadline)
    else:
        best_window = find_best_window(predictions)
        result = schedule_workload(energy, current_intensity, predictions, best_window)

    record = RunRecord(
        workload_name=workload,
        energy_used=energy,
        carbon_intensity=current_intensity,
        carbon_emission=result["current_emission"],
        region=zone,
        recommendation=result["recommendation"],
    )
    db.add(record)
    db.commit()
    db.close()

    return {
        "workload": workload,
        "zone": zone,
        "current_intensity": round(current_intensity, 1),
        **result,
    }


@app.get("/predict/{zone}")
def predict(zone: str = "IN"):
    """Return 24-hour history + polynomial prediction."""
    history = fetch_last_24h_data(zone)
    predictions = predict_next_24h(history)
    best_window = find_best_window(predictions)
    return {
        "zone": zone,
        "history": history,
        "predictions": predictions,
        "best_window": best_window,
    }


@app.get("/compare-regions")
def compare_regions(
    zones: List[str] = Query(default=["IN", "DE", "US-CAL-CISO"]),
    energy: float = 10.0,
):
    """Compare carbon intensity across regions."""
    region_data = fetch_multi_region_data(zones, energy)
    best = region_data[0] if region_data else None
    worst = region_data[-1] if region_data else None
    return {
        "regions": region_data,
        "best_region": best,
        "worst_region": worst,
        "supported_zones": SUPPORTED_ZONES,
    }


@app.get("/carbon-budget")
def carbon_budget(
    budget: float = 50.0,
    energy: float = 10.0,
    zone: str = "IN",
):
    """Analyze workload capacity within a carbon budget."""
    current_intensity = fetch_current_carbon_intensity(zone)
    history = fetch_last_24h_data(zone)
    predictions = predict_next_24h(history)
    analysis = carbon_budget_analysis(budget, energy, predictions, current_intensity)
    return {"zone": zone, **analysis}


@app.get("/history/{zone}")
def history(zone: str = "IN"):
    """Return raw 24-hour carbon intensity history."""
    data = fetch_last_24h_data(zone)
    current = fetch_current_carbon_intensity(zone)
    return {"zone": zone, "current_intensity": round(current, 1), "history": data}


@app.get("/zones")
def zones():
    """Return list of supported zones."""
    return {"zones": SUPPORTED_ZONES}


# ═══════════════════════════════════════════════════════════════════════════
# ML FORECAST ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/forecast/{zone}")
def ml_forecast(zone: str = "IN"):
    """Generate ML-based 24h forecast using LSTM + XGBoost ensemble."""
    history = fetch_last_24h_data(zone)
    forecaster = get_forecaster()

    # Train if not already trained
    if not forecaster.xgb.trained:
        forecaster.train(history, zone)

    result = forecaster.predict(history, hours=24)

    # Also get best window from ensemble
    ensemble_preds = result.get("predictions", [])
    best_window = None
    if ensemble_preds:
        best = min(ensemble_preds, key=lambda p: p["predicted_intensity"])
        best_window = {
            "best_time": best["datetime"],
            "best_intensity": best["predicted_intensity"],
            "model_used": best.get("model_used", "Ensemble"),
        }

    return {
        "zone": zone,
        "history": history,
        "best_window": best_window,
        **result,
    }


# ═══════════════════════════════════════════════════════════════════════════
# GPU ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.get("/gpu-profiles")
def get_gpu_profiles():
    """List all available GPU profiles."""
    return {"profiles": list_gpu_profiles(), "count": len(GPU_PROFILES)}


@app.post("/optimize-gpu")
def optimize_gpu(req: GPUOptimizeRequest):
    """GPU-aware workload optimization with emission + cost analysis."""
    current_intensity = fetch_current_carbon_intensity(req.zone)
    history = fetch_last_24h_data(req.zone)
    predictions = predict_next_24h(history)

    result = gpu_schedule(
        gpu_type=req.gpu_type,
        duration_hours=req.duration_hours,
        current_intensity=current_intensity,
        predictions=predictions,
        deadline=req.deadline,
        gpu_count=req.gpu_count,
        utilization=req.utilization,
    )
    return {"zone": req.zone, **result}


@app.get("/gpu-compare")
def gpu_compare(
    gpus: List[str] = Query(default=["NVIDIA A100", "NVIDIA H100", "AMD MI300X"]),
    duration: float = 2.0,
    zone: str = "IN",
):
    """Compare emissions across GPU types."""
    intensity = fetch_current_carbon_intensity(zone)
    results = compare_gpus(gpus, duration, intensity)
    return {"zone": zone, "intensity": round(intensity, 1), "comparisons": results}


# ═══════════════════════════════════════════════════════════════════════════
# JOB QUEUE ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/jobs")
def submit_job(req: JobSubmission):
    """Submit a new job to the carbon-aware queue."""
    job = JobManager.submit_job(
        name=req.name,
        energy_kwh=req.energy_kwh,
        zone=req.zone,
        deadline=req.deadline,
        gpu_type=req.gpu_type,
        gpu_duration_hours=req.gpu_duration_hours,
        org_id=req.org_id,
    )
    return job


@app.get("/jobs")
def list_jobs(
    org_id: Optional[int] = None,
    status: Optional[str] = None,
    limit: int = 50,
):
    """List all jobs, optionally filtered."""
    return {"jobs": JobManager.list_jobs(org_id, status, limit)}


@app.get("/jobs/stats")
def job_stats():
    """Get aggregate job queue statistics."""
    return JobManager.get_queue_stats()


@app.get("/jobs/{job_id}")
def get_job(job_id: int):
    """Get details of a specific job."""
    return JobManager.get_job(job_id)


@app.post("/jobs/{job_id}/cancel")
def cancel_job(job_id: int):
    """Cancel a pending or scheduled job."""
    return JobManager.cancel_job(job_id)


@app.post("/jobs/{job_id}/complete")
def complete_job(job_id: int):
    """Mark a job as completed."""
    return JobManager.complete_job(job_id)


@app.post("/jobs/process")
def process_jobs():
    """Process all pending jobs — schedule them to optimal slots."""
    scheduled = JobManager.process_queue()
    return {"scheduled": scheduled, "count": len(scheduled)}


# ═══════════════════════════════════════════════════════════════════════════
# ALERT ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/alerts")
def create_alert(req: AlertCreation):
    """Create a new carbon intensity alert rule."""
    return AlertManager.create_alert(
        zone=req.zone,
        threshold=req.threshold,
        direction=req.direction,
        alert_type=req.alert_type,
        org_id=req.org_id,
    )


@app.get("/alerts")
def get_alerts(
    zone: Optional[str] = None,
    org_id: Optional[int] = None,
    active_only: bool = False,
):
    """Get all alerts, optionally filtered."""
    return {"alerts": AlertManager.get_alerts(zone, org_id, active_only)}


@app.post("/alerts/check")
def check_alerts():
    """Evaluate all active alerts against current intensity."""
    triggered = AlertManager.check_all_alerts()
    return {"triggered": triggered, "count": len(triggered)}


@app.post("/alerts/{alert_id}/dismiss")
def dismiss_alert(alert_id: int):
    """Dismiss (deactivate) an alert."""
    return AlertManager.dismiss_alert(alert_id)


# ═══════════════════════════════════════════════════════════════════════════
# ORGANIZATION ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════

@app.post("/organizations")
def create_organization(req: OrgCreation):
    """Create a new organization for carbon tracking."""
    db = SessionLocal()
    try:
        existing = db.query(Organization).filter(Organization.name == req.name).first()
        if existing:
            return {"error": "Organization already exists", "id": existing.id}

        org = Organization(name=req.name, carbon_budget=req.carbon_budget)
        db.add(org)
        db.commit()
        db.refresh(org)
        return {
            "id": org.id,
            "name": org.name,
            "carbon_budget": org.carbon_budget,
            "created_at": org.created_at.isoformat() if org.created_at else None,
        }
    finally:
        db.close()


@app.get("/organizations")
def list_organizations():
    """List all organizations."""
    db = SessionLocal()
    try:
        orgs = db.query(Organization).all()
        return {
            "organizations": [
                {
                    "id": o.id,
                    "name": o.name,
                    "description": o.description or "",
                    "total_emission": round(o.total_emission or 0, 2),
                    "total_savings": round(o.total_savings or 0, 2),
                    "total_jobs": o.total_jobs or 0,
                    "carbon_budget": o.carbon_budget,
                }
                for o in orgs
            ]
        }
    finally:
        db.close()


@app.get("/organizations/{org_id}")
def get_organization_dashboard(org_id: int):
    """Get organization dashboard data."""
    db = SessionLocal()
    try:
        org = db.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            return {"error": "Organization not found"}

        jobs = JobManager.list_jobs(org_id=org_id)
        alerts = AlertManager.get_alerts(org_id=org_id)

        budget_used_pct = 0
        if org.carbon_budget and org.carbon_budget > 0:
            budget_used_pct = round(
                ((org.total_emission or 0) / org.carbon_budget) * 100, 1
            )

        return {
            "id": org.id,
            "name": org.name,
            "description": org.description or "",
            "total_emission_kg": round(org.total_emission or 0, 2),
            "total_savings_kg": round(org.total_savings or 0, 2),
            "total_jobs": org.total_jobs or 0,
            "carbon_budget_kg": org.carbon_budget,
            "budget_used_percent": budget_used_pct,
            "recent_jobs": jobs[:10],
            "active_alerts": [a for a in alerts if a.get("is_active")],
            "cost_analysis": calculate_carbon_cost(org.total_emission or 0),
        }
    finally:
        db.close()