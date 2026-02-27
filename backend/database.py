"""
CarbonShiftAI — Database Models
SQLite via SQLAlchemy with models for run tracking, prediction caching,
job queue, alerts, and organization tracking.
"""

import pathlib
from datetime import datetime, timezone

from sqlalchemy import create_engine, Column, Integer, Float, String, DateTime, Text, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker

_PROJECT_ROOT = pathlib.Path(__file__).resolve().parent.parent
DATABASE_URL = f"sqlite:///{_PROJECT_ROOT / 'carbonshift.db'}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()


# ---------------------------------------------------------------------------
# Run Records
# ---------------------------------------------------------------------------

class RunRecord(Base):
    __tablename__ = "runs"

    id = Column(Integer, primary_key=True, index=True)
    workload_name = Column(String, nullable=False)
    energy_used = Column(Float, nullable=False)
    carbon_intensity = Column(Float)
    carbon_emission = Column(Float)
    region = Column(String, default="IN")
    recommendation = Column(Text, default="")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# Prediction Cache
# ---------------------------------------------------------------------------

class PredictionCache(Base):
    __tablename__ = "prediction_cache"

    id = Column(Integer, primary_key=True, index=True)
    zone = Column(String, nullable=False, index=True)
    prediction_json = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# Job Queue
# ---------------------------------------------------------------------------

class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    energy_kwh = Column(Float, nullable=False)
    zone = Column(String, default="IN")
    gpu_type = Column(String, nullable=True)
    status = Column(String, default="PENDING", index=True)  # PENDING/SCHEDULED/RUNNING/COMPLETED/FAILED/CANCELLED
    deadline = Column(DateTime, nullable=True)
    scheduled_time = Column(DateTime, nullable=True)
    emission_kg = Column(Float, nullable=True)
    savings_kg = Column(Float, nullable=True)
    carbon_intensity = Column(Float, nullable=True)
    org_id = Column(Integer, nullable=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)


# ---------------------------------------------------------------------------
# Alerts
# ---------------------------------------------------------------------------

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    zone = Column(String, nullable=False, index=True)
    threshold = Column(Float, nullable=False)
    direction = Column(String, default="above")  # 'above' or 'below'
    alert_type = Column(String, default="HIGH_INTENSITY")
    is_active = Column(Boolean, default=True)
    trigger_count = Column(Integer, default=0)
    last_triggered = Column(DateTime, nullable=True)
    org_id = Column(Integer, nullable=True, index=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# Organizations
# ---------------------------------------------------------------------------

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(Text, default="")
    total_emission = Column(Float, default=0.0)
    total_savings = Column(Float, default=0.0)
    total_jobs = Column(Integer, default=0)
    carbon_budget = Column(Float, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


# ---------------------------------------------------------------------------
# Create all tables
# ---------------------------------------------------------------------------
Base.metadata.create_all(bind=engine)