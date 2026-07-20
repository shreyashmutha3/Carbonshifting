import time
import requests
import json
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

API_URL = "http://localhost:8000"

def run_benchmarks():
    logger.info("Starting ConstructAI Benchmark Suite...")
    metrics = {}

    # 1. API Latency
    start = time.time()
    try:
        requests.get(f"{API_URL}/health")
        metrics["api_health_ms"] = (time.time() - start) * 1000
    except:
        metrics["api_health_ms"] = -1

    # 2. Analytics Engine Latency
    start = time.time()
    try:
        requests.get(f"{API_URL}/analytics/dashboard")
        metrics["analytics_dashboard_ms"] = (time.time() - start) * 1000
    except:
        metrics["analytics_dashboard_ms"] = -1

    # Generate Report
    report_path = "benchmark_report.json"
    with open(report_path, "w") as f:
        json.dump(metrics, f, indent=4)
        
    logger.info(f"Benchmarking complete. Saved to {report_path}")
    logger.info(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    run_benchmarks()
