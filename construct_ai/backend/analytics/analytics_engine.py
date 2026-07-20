from .kpi_engine import KPIEngine
from .portfolio_engine import PortfolioEngine

class AnalyticsEngine:
    def __init__(self):
        self.kpi_engine = KPIEngine()
        self.portfolio_engine = PortfolioEngine()

    def get_dashboard_overview(self):
        return {
            "portfolio_health": self.portfolio_engine.get_health(),
            "kpis": self.kpi_engine.get_all_kpis()
        }
