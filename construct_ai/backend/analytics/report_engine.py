class ReportEngine:
    def generate_report(self, report_type: str):
        return {
            "status": "Generated",
            "report_type": report_type,
            "url": f"/downloads/{report_type}_report.pdf"
        }
