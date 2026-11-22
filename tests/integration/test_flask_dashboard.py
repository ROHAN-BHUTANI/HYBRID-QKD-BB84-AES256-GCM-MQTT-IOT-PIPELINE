# -*- coding: utf-8 -*-
"""
Integration test suite for Flask Web Dashboard & Landing Page.
Verifies HTTP endpoints, landing page, console rendering, JSON APIs,
and benchmark dataset downloads without mocks.
"""
import pytest
import json
from dashboard.app import app


@pytest.fixture
def client():
    """Provides a test client for Flask route verification."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


class TestFlaskDashboardEndpoints:
    """Rigorous verification of web pages, API schemas, and asset downloads."""

    def test_landing_page_renders_successfully(self, client):
        """GET / returns HTTP 200 with required research titles and CTAs."""
        res = client.get("/")
        assert res.status_code == 200
        html = res.data.decode("utf-8")
        assert "Securing the Next Generation of" in html
        assert "Launch Live Dashboard" in html
        assert "Explore Architecture" in html
        assert "GRAPHIC ERA" in html
        assert "AES-256-GCM" in html

    def test_dashboard_console_renders_successfully(self, client):
        """GET /dashboard returns HTTP 200 with security console and tables."""
        res = client.get("/dashboard")
        assert res.status_code == 200
        html = res.data.decode("utf-8")
        assert "SECURITY CONSOLE" in html
        assert "Decrypted IoT Sensor Telemetry Stream" in html
        assert "Autonomous Key Lifecycle" in html
        assert "Intrusion Detection" in html

    def test_legacy_index_redirects_to_dashboard(self, client):
        """GET /index and /index.html redirect safely to /dashboard."""
        res = client.get("/index")
        assert res.status_code == 302
        assert "/dashboard" in res.headers.get("Location", "")

        res2 = client.get("/index.html")
        assert res2.status_code == 302
        assert "/dashboard" in res2.headers.get("Location", "")

    def test_api_stats_returns_valid_schema(self, client):
        """GET /api/stats returns HTTP 200 with summary and latest_qkd."""
        res = client.get("/api/stats")
        assert res.status_code == 200
        data = json.loads(res.data.decode("utf-8"))
        assert "summary" in data
        assert "latest_qkd" in data
        assert "active_key_preview" in data
        assert "authenticated_packets" in data["summary"]
        assert "tampered_packets" in data["summary"]

    def test_api_readings_returns_list(self, client):
        """GET /api/readings returns HTTP 200 with reading array."""
        res = client.get("/api/readings")
        assert res.status_code == 200
        data = json.loads(res.data.decode("utf-8"))
        assert isinstance(data, list)

    def test_api_alerts_returns_list(self, client):
        """GET /api/alerts returns HTTP 200 with alerts array."""
        res = client.get("/api/alerts")
        assert res.status_code == 200
        data = json.loads(res.data.decode("utf-8"))
        assert isinstance(data, list)

    def test_api_lifecycle_returns_list(self, client):
        """GET /api/lifecycle returns HTTP 200 with key lifecycle events."""
        res = client.get("/api/lifecycle")
        assert res.status_code == 200
        data = json.loads(res.data.decode("utf-8"))
        assert isinstance(data, list)

    def test_api_qkd_sessions_returns_list(self, client):
        """GET /api/qkd_sessions returns HTTP 200 with session records."""
        res = client.get("/api/qkd_sessions")
        assert res.status_code == 200
        data = json.loads(res.data.decode("utf-8"))
        assert isinstance(data, list)

    def test_benchmark_download_success(self, client):
        """GET /benchmarks/<filename> downloads existing CSV datasets."""
        res = client.get("/benchmarks/qkd_benchmark.csv")
        assert res.status_code == 200
        assert "attachment" in res.headers.get("Content-Disposition", "")
        body = res.data.decode("utf-8")
        assert len(body) > 0

    def test_benchmark_download_not_found(self, client):
        """GET /benchmarks/<nonexistent> returns HTTP 404."""
        res = client.get("/benchmarks/nonexistent_data.csv")
        assert res.status_code == 404
