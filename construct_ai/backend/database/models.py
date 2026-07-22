from datetime import datetime, timezone
import enum
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Enum, Float
from sqlalchemy.orm import relationship
from .session import Base

class RoleEnum(str, enum.Enum):
    ADMIN = "Admin"
    PROJECT_MANAGER = "Project Manager"
    QAQC = "QAQC"
    PROCUREMENT = "Procurement"
    ENGINEER = "Engineer"
    CLIENT = "Client"

class Organization(Base):
    __tablename__ = "organizations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    users = relationship("User", back_populates="organization")
    projects = relationship("Project", back_populates="organization")

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(RoleEnum), nullable=False, default=RoleEnum.ENGINEER)
    is_active = Column(Boolean, default=True)
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    organization = relationship("Organization", back_populates="users")

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String, default="PLANNING")
    org_id = Column(Integer, ForeignKey("organizations.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    organization = relationship("Organization", back_populates="projects")
    documents = relationship("Document", back_populates="project")

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    doc_type = Column(String, default="SPECIFICATION")
    status = Column(String, default="PENDING_PROCESSING")
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    project = relationship("Project", back_populates="documents")
    uploader = relationship("User")

class DecisionHistory(Base):
    __tablename__ = "decision_history"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    input_data = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Recommendation(Base):
    __tablename__ = "recommendations"
    id = Column(Integer, primary_key=True, index=True)
    decision_id = Column(Integer, ForeignKey("decision_history.id"), nullable=False)
    rank = Column(Integer, nullable=False)
    priority = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    reason = Column(Text, nullable=False)

class Scenario(Base):
    __tablename__ = "scenarios"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    scenario_description = Column(String, nullable=False)
    risk_level = Column(String, nullable=False)
    impact_summary = Column(Text, nullable=False)

class ImpactAnalysis(Base):
    __tablename__ = "impact_analysis"
    id = Column(Integer, primary_key=True, index=True)
    decision_id = Column(Integer, ForeignKey("decision_history.id"), nullable=False)
    schedule_delay_days = Column(Integer, default=0)
    budget_impact = Column(Float, default=0.0)

class RuleExecution(Base):
    __tablename__ = "rule_executions"
    id = Column(Integer, primary_key=True, index=True)
    decision_id = Column(Integer, ForeignKey("decision_history.id"), nullable=False)
    rule_name = Column(String, nullable=False)
    matched = Column(Boolean, default=False)

class MLModel(Base):
    __tablename__ = "ml_models"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    version = Column(String, nullable=False)
    model_type = Column(String, nullable=False)
    deployment_stage = Column(String, nullable=False, default="Staging")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class ModelMetrics(Base):
    __tablename__ = "model_metrics"
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ml_models.id"), nullable=False)
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    f1 = Column(Float)
    mae = Column(Float)
    rmse = Column(Float)

class TrainingRun(Base):
    __tablename__ = "training_runs"
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ml_models.id"), nullable=False)
    features_used = Column(String)
    training_date = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Prediction(Base):
    __tablename__ = "predictions"
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ml_models.id"), nullable=False)
    input_data = Column(String)
    prediction = Column(String)
    probability = Column(Float)
    confidence = Column(Float)
    feature_importance = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class FeatureSnapshot(Base):
    __tablename__ = "feature_snapshots"
    id = Column(Integer, primary_key=True, index=True)
    entity_id = Column(String, nullable=False)
    features = Column(String, nullable=False)
    version = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class DriftAlert(Base):
    __tablename__ = "drift_alerts"
    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(Integer, ForeignKey("ml_models.id"), nullable=False)
    drift_type = Column(String, nullable=False)
    description = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Drawing(Base):
    __tablename__ = "drawings"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    filename = Column(String, nullable=False)
    drawing_type = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class DrawingRevision(Base):
    __tablename__ = "drawing_revisions"
    id = Column(Integer, primary_key=True, index=True)
    drawing_id = Column(Integer, ForeignKey("drawings.id"), nullable=False)
    revision_number = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class DetectedObject(Base):
    __tablename__ = "detected_objects"
    id = Column(Integer, primary_key=True, index=True)
    drawing_revision_id = Column(Integer, ForeignKey("drawing_revisions.id"), nullable=False)
    object_type = Column(String, nullable=False)
    bounding_box = Column(String)
    confidence = Column(Float)

class DetectedAnnotation(Base):
    __tablename__ = "detected_annotations"
    id = Column(Integer, primary_key=True, index=True)
    drawing_revision_id = Column(Integer, ForeignKey("drawing_revisions.id"), nullable=False)
    text_content = Column(String)
    annotation_type = Column(String)

class InspectionImage(Base):
    __tablename__ = "inspection_images"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    filename = Column(String, nullable=False)
    defect_detected = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class VisionReport(Base):
    __tablename__ = "vision_reports"
    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String, nullable=False)
    reference_id = Column(Integer, nullable=False)
    summary = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Integration(Base):
    __tablename__ = "integrations"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    name = Column(String, nullable=False)
    system_type = Column(String, nullable=False) # e.g. Primavera, SAP, Procore
    status = Column(String, default="Disconnected")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Connector(Base):
    __tablename__ = "connectors"
    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    api_endpoint = Column(String, nullable=False)
    encrypted_credentials = Column(String, nullable=False)
    last_connected = Column(DateTime)

class SyncJob(Base):
    __tablename__ = "sync_jobs"
    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    sync_type = Column(String, nullable=False) # Initial, Incremental, Manual
    status = Column(String, default="Pending")
    records_imported = Column(Integer, default=0)
    errors = Column(Integer, default=0)
    started_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime)

class WebhookEvent(Base):
    __tablename__ = "webhook_events"
    id = Column(Integer, primary_key=True, index=True)
    source_system = Column(String, nullable=False)
    event_type = Column(String, nullable=False)
    payload = Column(String, nullable=False)
    processed = Column(Boolean, default=False)
    received_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class IntegrationLog(Base):
    __tablename__ = "integration_logs"
    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    log_level = Column(String, nullable=False)
    message = Column(String, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class SyncHistory(Base):
    __tablename__ = "sync_history"
    id = Column(Integer, primary_key=True, index=True)
    integration_id = Column(Integer, ForeignKey("integrations.id"), nullable=False)
    summary = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class DashboardSnapshot(Base):
    __tablename__ = "dashboard_snapshots"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    snapshot_data = Column(String, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class ExecutiveReport(Base):
    __tablename__ = "executive_reports"
    id = Column(Integer, primary_key=True, index=True)
    report_type = Column(String, nullable=False)
    content = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True, index=True)
    recipient = Column(String, nullable=False)
    channel = Column(String, nullable=False)
    message = Column(String, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class KPIHistory(Base):
    __tablename__ = "kpi_history"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=False)
    kpi_name = Column(String, nullable=False)
    kpi_value = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class PortfolioMetrics(Base):
    __tablename__ = "portfolio_metrics"
    id = Column(Integer, primary_key=True, index=True)
    total_projects = Column(Integer)
    total_budget = Column(Float)
    overall_health_score = Column(Float)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
