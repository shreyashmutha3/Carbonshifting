"""
CarbonShiftAI — Automatic Job Queue
Carbon-aware job queue that schedules workloads at optimal
low-carbon time windows, with deadline support and GPU awareness.
"""

from __future__ import annotations

from datetime import datetime, timezone
from backend.database import SessionLocal, Job as JobModel
from backend.model import fetch_current_carbon_intensity, fetch_last_24h_data, predict_next_24h, find_best_window
from backend.scheduler import calculate_emissions
from backend.gpu_profiles import calculate_gpu_energy


class JobManager:
    """Manages the carbon-aware job queue."""

    STATUSES = ("PENDING", "SCHEDULED", "RUNNING", "COMPLETED", "FAILED", "CANCELLED")

    @staticmethod
    def submit_job(
        name: str,
        energy_kwh: float,
        zone: str = "IN",
        deadline: str | None = None,
        gpu_type: str | None = None,
        gpu_duration_hours: float | None = None,
        org_id: int | None = None,
    ) -> dict:
        """Submit a new job to the queue."""
        db = SessionLocal()
        try:
            # If GPU specified, calculate energy from GPU profile
            if gpu_type and gpu_duration_hours:
                gpu_info = calculate_gpu_energy(gpu_type, gpu_duration_hours)
                if "error" not in gpu_info:
                    energy_kwh = gpu_info["energy_kwh"]

            dl = None
            if deadline:
                try:
                    dl = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
                except Exception:
                    pass

            job = JobModel(
                name=name,
                energy_kwh=energy_kwh,
                zone=zone,
                gpu_type=gpu_type,
                deadline=dl,
                status="PENDING",
                org_id=org_id,
            )
            db.add(job)
            db.commit()
            db.refresh(job)

            return _job_to_dict(job)
        finally:
            db.close()

    @staticmethod
    def process_queue() -> list[dict]:
        """Process all PENDING jobs: find best time slot and schedule them."""
        db = SessionLocal()
        scheduled = []
        try:
            pending_jobs = (
                db.query(JobModel)
                .filter(JobModel.status == "PENDING")
                .order_by(JobModel.created_at)
                .all()
            )

            for job in pending_jobs:
                zone = job.zone or "IN"
                history = fetch_last_24h_data(zone)
                predictions = predict_next_24h(history)
                current_intensity = fetch_current_carbon_intensity(zone)

                # Filter predictions by deadline
                if job.deadline:
                    dl = job.deadline
                    if dl.tzinfo is None:
                        dl = dl.replace(tzinfo=timezone.utc)
                    predictions = [
                        p for p in predictions
                        if datetime.fromisoformat(
                            p["datetime"].replace("Z", "+00:00")
                        ) <= dl
                    ]

                best = find_best_window(predictions) if predictions else None

                if best:
                    best_intensity = best["best_intensity"]
                    best_time_str = best["best_time"]
                    try:
                        scheduled_dt = datetime.fromisoformat(
                            best_time_str.replace("Z", "+00:00")
                        )
                    except Exception:
                        scheduled_dt = datetime.now(timezone.utc)
                else:
                    best_intensity = current_intensity
                    scheduled_dt = datetime.now(timezone.utc)

                emission = calculate_emissions(job.energy_kwh, best_intensity)
                emission_now = calculate_emissions(job.energy_kwh, current_intensity)
                savings = round(emission_now - emission, 4)

                job.status = "SCHEDULED"
                job.scheduled_time = scheduled_dt
                job.emission_kg = emission
                job.savings_kg = savings
                job.carbon_intensity = best_intensity

                scheduled.append(_job_to_dict(job))

            db.commit()
            return scheduled
        finally:
            db.close()

    @staticmethod
    def complete_job(job_id: int) -> dict:
        """Mark a scheduled job as RUNNING then COMPLETED."""
        db = SessionLocal()
        try:
            job = db.query(JobModel).filter(JobModel.id == job_id).first()
            if not job:
                return {"error": "Job not found"}
            job.status = "COMPLETED"
            job.completed_at = datetime.now(timezone.utc)
            db.commit()

            # Update org totals if applicable
            if job.org_id:
                _update_org_totals(db, job)

            return _job_to_dict(job)
        finally:
            db.close()

    @staticmethod
    def cancel_job(job_id: int) -> dict:
        """Cancel a pending or scheduled job."""
        db = SessionLocal()
        try:
            job = db.query(JobModel).filter(JobModel.id == job_id).first()
            if not job:
                return {"error": "Job not found"}
            if job.status in ("COMPLETED", "CANCELLED"):
                return {"error": f"Cannot cancel job in {job.status} state"}
            job.status = "CANCELLED"
            db.commit()
            return _job_to_dict(job)
        finally:
            db.close()

    @staticmethod
    def get_job(job_id: int) -> dict:
        """Get a single job by ID."""
        db = SessionLocal()
        try:
            job = db.query(JobModel).filter(JobModel.id == job_id).first()
            if not job:
                return {"error": "Job not found"}
            return _job_to_dict(job)
        finally:
            db.close()

    @staticmethod
    def list_jobs(
        org_id: int | None = None,
        status: str | None = None,
        limit: int = 50,
    ) -> list[dict]:
        """List jobs, optionally filtered."""
        db = SessionLocal()
        try:
            query = db.query(JobModel)
            if org_id:
                query = query.filter(JobModel.org_id == org_id)
            if status:
                query = query.filter(JobModel.status == status)
            jobs = query.order_by(JobModel.created_at.desc()).limit(limit).all()
            return [_job_to_dict(j) for j in jobs]
        finally:
            db.close()

    @staticmethod
    def get_queue_stats() -> dict:
        """Get aggregate queue statistics."""
        db = SessionLocal()
        try:
            all_jobs = db.query(JobModel).all()
            stats = {s: 0 for s in JobManager.STATUSES}
            total_emission = 0.0
            total_savings = 0.0
            for j in all_jobs:
                stats[j.status] = stats.get(j.status, 0) + 1
                if j.emission_kg:
                    total_emission += j.emission_kg
                if j.savings_kg:
                    total_savings += j.savings_kg
            return {
                "total_jobs": len(all_jobs),
                "by_status": stats,
                "total_emission_kg": round(total_emission, 2),
                "total_savings_kg": round(total_savings, 2),
            }
        finally:
            db.close()


def _job_to_dict(job: JobModel) -> dict:
    """Convert Job ORM object to dict."""
    return {
        "id": job.id,
        "name": job.name,
        "energy_kwh": job.energy_kwh,
        "zone": job.zone,
        "gpu_type": job.gpu_type,
        "status": job.status,
        "deadline": job.deadline.isoformat() if job.deadline else None,
        "scheduled_time": job.scheduled_time.isoformat() if job.scheduled_time else None,
        "emission_kg": round(job.emission_kg, 4) if job.emission_kg is not None else None,
        "savings_kg": round(job.savings_kg, 4) if job.savings_kg is not None else None,
        "carbon_intensity": round(job.carbon_intensity, 1) if job.carbon_intensity is not None else None,
        "org_id": job.org_id,
        "created_at": job.created_at.isoformat() if job.created_at else None,
        "completed_at": job.completed_at.isoformat() if job.completed_at else None,
    }


def _update_org_totals(db, job: JobModel):
    """Update organization's cumulative stats after a job completes."""
    from backend.database import Organization
    org = db.query(Organization).filter(Organization.id == job.org_id).first()
    if org:
        org.total_emission = round((org.total_emission or 0) + (job.emission_kg or 0), 4)
        org.total_savings = round((org.total_savings or 0) + (job.savings_kg or 0), 4)
        org.total_jobs = (org.total_jobs or 0) + 1
        db.commit()
