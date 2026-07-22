"""
CarbonShiftAI — Real-Time Carbon Alerts
Monitors carbon intensity thresholds and generates alerts
when intensity crosses user-defined boundaries.
"""

from __future__ import annotations

from datetime import datetime, timezone
from backend.database import SessionLocal, Alert as AlertModel
from backend.model import fetch_current_carbon_intensity


class AlertManager:
    """Manages carbon intensity alert rules and evaluations."""

    ALERT_TYPES = {
        "HIGH_INTENSITY": "Carbon intensity above threshold",
        "LOW_CARBON_WINDOW": "Carbon intensity below threshold (good time to run)",
        "BUDGET_WARNING": "Approaching carbon budget limit",
    }

    @staticmethod
    def create_alert(
        zone: str,
        threshold: float,
        direction: str = "above",
        alert_type: str = "HIGH_INTENSITY",
        org_id: int | None = None,
    ) -> dict:
        """Create a new alert rule.

        Args:
            zone: Grid zone to monitor
            threshold: Intensity threshold (gCO₂/kWh)
            direction: 'above' or 'below'
            alert_type: One of ALERT_TYPES
            org_id: Optional organization ID
        """
        db = SessionLocal()
        try:
            direction = direction.lower().strip()
            if direction not in {"above", "below"}:
                return {"error": "direction must be 'above' or 'below'"}
            if alert_type not in AlertManager.ALERT_TYPES:
                return {"error": f"alert_type must be one of: {', '.join(AlertManager.ALERT_TYPES)}"}

            alert = AlertModel(
                zone=zone,
                threshold=threshold,
                direction=direction,
                alert_type=alert_type,
                is_active=True,
                org_id=org_id,
            )
            db.add(alert)
            db.commit()
            db.refresh(alert)
            return {
                "id": alert.id,
                "zone": alert.zone,
                "threshold": alert.threshold,
                "direction": alert.direction,
                "alert_type": alert.alert_type,
                "is_active": alert.is_active,
                "created_at": alert.created_at.isoformat() if alert.created_at else None,
            }
        finally:
            db.close()

    @staticmethod
    def check_all_alerts() -> list[dict]:
        """Evaluate all active alerts against current intensity.

        Returns list of triggered alerts with current values.
        """
        db = SessionLocal()
        triggered = []
        try:
            active_alerts = db.query(AlertModel).filter(
                AlertModel.is_active == True  # noqa: E712
            ).all()

            # Group by zone to avoid duplicate API calls
            zone_cache: dict[str, float] = {}

            for alert in active_alerts:
                if alert.zone not in zone_cache:
                    zone_cache[alert.zone] = fetch_current_carbon_intensity(alert.zone)

                current = zone_cache[alert.zone]
                is_triggered = False

                if alert.direction == "above" and current >= alert.threshold:
                    is_triggered = True
                elif alert.direction == "below" and current <= alert.threshold:
                    is_triggered = True

                if is_triggered:
                    alert.last_triggered = datetime.now(timezone.utc)
                    alert.trigger_count = (alert.trigger_count or 0) + 1
                    triggered.append({
                        "alert_id": alert.id,
                        "zone": alert.zone,
                        "threshold": alert.threshold,
                        "direction": alert.direction,
                        "alert_type": alert.alert_type,
                        "current_intensity": round(current, 1),
                        "triggered_at": alert.last_triggered.isoformat(),
                        "trigger_count": alert.trigger_count,
                        "message": _build_alert_message(alert, current),
                    })

            db.commit()
            return triggered
        finally:
            db.close()

    @staticmethod
    def get_alerts(
        zone: str | None = None,
        org_id: int | None = None,
        active_only: bool = False,
    ) -> list[dict]:
        """Retrieve alerts, optionally filtered by zone/org/status."""
        db = SessionLocal()
        try:
            query = db.query(AlertModel)
            if zone:
                query = query.filter(AlertModel.zone == zone)
            if org_id:
                query = query.filter(AlertModel.org_id == org_id)
            if active_only:
                query = query.filter(AlertModel.is_active == True)  # noqa: E712

            alerts = query.order_by(AlertModel.created_at.desc()).all()
            return [
                {
                    "id": a.id,
                    "zone": a.zone,
                    "threshold": a.threshold,
                    "direction": a.direction,
                    "alert_type": a.alert_type,
                    "is_active": a.is_active,
                    "trigger_count": a.trigger_count or 0,
                    "last_triggered": a.last_triggered.isoformat() if a.last_triggered else None,
                    "created_at": a.created_at.isoformat() if a.created_at else None,
                }
                for a in alerts
            ]
        finally:
            db.close()

    @staticmethod
    def dismiss_alert(alert_id: int) -> dict:
        """Deactivate an alert."""
        db = SessionLocal()
        try:
            alert = db.query(AlertModel).filter(AlertModel.id == alert_id).first()
            if not alert:
                return {"error": "Alert not found"}
            alert.is_active = False
            db.commit()
            return {"id": alert_id, "is_active": False, "status": "dismissed"}
        finally:
            db.close()


def _build_alert_message(alert: AlertModel, current: float) -> str:
    """Generate a human-readable alert message."""
    if alert.direction == "above":
        return (
            f"⚠️ High carbon intensity in {alert.zone}: "
            f"{current:.0f} gCO₂/kWh (threshold: {alert.threshold:.0f}). "
            f"Consider delaying workloads."
        )
    else:
        return (
            f"🟢 Low carbon window in {alert.zone}: "
            f"{current:.0f} gCO₂/kWh (threshold: {alert.threshold:.0f}). "
            f"Good time to run workloads!"
        )
