import pytest
import time
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_liveness_probe():
    response = client.get("/live")
    assert response.status_code == 200
    assert response.json() == {"status": "alive"}

def test_readiness_probe():
    response = client.get("/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ready"}

def test_metrics_endpoint():
    response = client.get("/metrics")
    assert response.status_code == 200
    assert "constructai_requests_total" in response.text

@pytest.mark.skip(reason="Load test - run manually")
def test_api_latency_under_load():
    """
    Simulates load testing against the /health endpoint.
    Ensures P95 latency is under 50ms.
    """
    latencies = []
    for _ in range(100):
        start = time.time()
        client.get("/health")
        latencies.append(time.time() - start)
        
    p95 = sorted(latencies)[int(len(latencies) * 0.95)]
    assert p95 < 0.05, f"P95 latency too high: {p95}s"
