
"""Tests for the Phase 3 Attacker Behavior Analysis subsystem.

Tests cover:
- Rule-based classifier logic for all five categories
- Metric calculations (duration, frequency, repetition ratio)
- BehaviorAnalyzer integration with the database
- API endpoints (run analysis, list profiles, get single profile)
"""

import pytest
from datetime import datetime, timezone, timedelta

from sqlalchemy import select

from app.core.database import get_db_session
from app.models.attacker_behavior import AttackerBehaviorProfile
from app.models.decoy_interaction import DecoyInteraction
from app.services.analysis.classifier import classify_interactions


# ----------------------------------------------------------------------
# Helpers — seed real DecoyInteraction records into the DB
# ----------------------------------------------------------------------

async def _seed_interactions(session, source_ip, records):
    """Insert DecoyInteraction rows from (method, path, query, offset) tuples."""
    base_ts = datetime(2026, 1, 15, 10, 0, 0, tzinfo=timezone.utc)

    for method, path, query, offset_secs in records:
        row = DecoyInteraction(
            decoy_id="http-decoy-test",
            source_ip=source_ip,
            source_port=50000,
            http_method=method,
            requested_path=path,
            query_params=query,
            user_agent="test-scanner/1.0",
            request_metadata={},
            response_status=200,
            timestamp=base_ts + timedelta(seconds=offset_secs),
        )
        session.add(row)

    await session.commit()


async def _clear_analysis_data(session):
    """Remove all data from the analysis tables."""
    result = await session.execute(select(AttackerBehaviorProfile))
    for profile in result.scalars().all():
        await session.delete(profile)

    result = await session.execute(select(DecoyInteraction))
    for interaction in result.scalars().all():
        await session.delete(interaction)

    await session.commit()


# ----------------------------------------------------------------------
# Classifier Unit Tests
# ----------------------------------------------------------------------

class TestClassifierReconnaissance:
    """Rule: 5 or more distinct top-level URL namespaces."""

    def test_triggers_with_5_distinct_top_namespaces(self):
        interactions = [
            {"requested_path": "/admin/index.html", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)},
            {"requested_path": "/api/users", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 10, tzinfo=timezone.utc)},
            {"requested_path": "/config/db", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 20, tzinfo=timezone.utc)},
            {"requested_path": "/.git/HEAD", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 30, tzinfo=timezone.utc)},
            {"requested_path": "/robots.txt", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 40, tzinfo=timezone.utc)},
        ]

        result = classify_interactions("10.0.0.1", interactions)
        assert "Reconnaissance" in result.classified_categories

    def test_does_not_trigger_with_3_namespaces(self):
        interactions = [
            {"requested_path": "/admin/index.html", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)},
            {"requested_path": "/admin/users", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 10, tzinfo=timezone.utc)},
            {"requested_path": "/api/health", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 20, tzinfo=timezone.utc)},
        ]

        result = classify_interactions("10.0.0.2", interactions)
        assert "Reconnaissance" not in result.classified_categories


class TestClassifierCredentialDiscovery:
    """Rule: Path or query matches credential patterns."""

    def test_triggers_on_login_path(self):
        interactions = [
            {"requested_path": "/wp-login.php", "http_method": "POST", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)},
        ]

        result = classify_interactions("10.0.0.3", interactions)
        assert "Credential Discovery" in result.classified_categories

    def test_does_not_trigger_on_normal_paths(self):
        interactions = [
            {"requested_path": "/index.html", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)},
            {"requested_path": "/about", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 5, tzinfo=timezone.utc)},
        ]

        result = classify_interactions("10.0.0.4", interactions)
        assert "Credential Discovery" not in result.classified_categories


class TestClassifierSensitiveFileDiscovery:
    """Rule: Path matches sensitive-file patterns."""

    def test_triggers_on_env_file(self):
        interactions = [
            {"requested_path": "/.env", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)},
        ]

        result = classify_interactions("10.0.0.5", interactions)
        assert "Sensitive File Discovery" in result.classified_categories
        assert result.sensitive_path_attempts == 1

    def test_triggers_on_git_directory(self):
        interactions = [
            {"requested_path": "/.git/config", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)},
        ]

        result = classify_interactions("10.0.0.6", interactions)
        assert "Sensitive File Discovery" in result.classified_categories


class TestClassifierWebEnumeration:
    """Rule: 3 distinct panel paths OR 3 write-method requests."""

    def test_triggers_on_panel_paths(self):
        interactions = [
            {"requested_path": "/admin", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)},
            {"requested_path": "/phpmyadmin", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 5, tzinfo=timezone.utc)},
            {"requested_path": "/dashboard", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 10, tzinfo=timezone.utc)},
        ]

        result = classify_interactions("10.0.0.7", interactions)
        assert "Web Enumeration" in result.classified_categories

    def test_triggers_on_write_methods(self):
        interactions = [
            {"requested_path": "/page1", "http_method": "POST", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)},
            {"requested_path": "/page2", "http_method": "PUT", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 5, tzinfo=timezone.utc)},
            {"requested_path": "/page3", "http_method": "DELETE", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, 10, tzinfo=timezone.utc)},
        ]

        result = classify_interactions("10.0.0.8", interactions)
        assert "Web Enumeration" in result.classified_categories


class TestClassifierRepeatedProbing:
    """Rule: repetition ratio > 0.3 OR any path requested at least 3 times."""

    def test_triggers_on_same_path_repeated(self):
        interactions = [
            {"requested_path": "/login", "http_method": "POST", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, i, tzinfo=timezone.utc)}
            for i in range(4)
        ]

        result = classify_interactions("10.0.0.9", interactions)
        assert "Repeated Probing" in result.classified_categories

    def test_does_not_trigger_on_distinct_paths(self):
        interactions = [
            {"requested_path": f"/unique-path-{i}", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, i, tzinfo=timezone.utc)}
            for i in range(5)
        ]

        result = classify_interactions("10.0.0.10", interactions)
        assert "Repeated Probing" not in result.classified_categories


class TestClassifierMetrics:
    """Verify duration, frequency and repetition metrics."""

    def test_duration_and_frequency(self):
        base_ts = datetime(2026, 1, 1, 10, 0, 0, tzinfo=timezone.utc)
        interactions = [
            {"requested_path": f"/page{i}", "http_method": "GET", "query_params": None,
             "timestamp": base_ts + timedelta(seconds=i * 30)}
            for i in range(5)
        ]

        result = classify_interactions("10.0.0.11", interactions)
        assert result.total_requests == 5
        assert result.unique_paths == 5
        assert result.duration_seconds == 120.0
        assert abs(result.request_frequency_per_min - 2.5) < 0.01

    def test_repetition_ratio(self):
        interactions = [
            {"requested_path": "/target", "http_method": "GET", "query_params": None,
             "timestamp": datetime(2026, 1, 1, 10, 0, i, tzinfo=timezone.utc)}
            for i in range(4)
        ]

        result = classify_interactions("10.0.0.12", interactions)
        assert abs(result.repetition_ratio - 0.75) < 0.01

    def test_empty_interactions(self):
        result = classify_interactions("10.0.0.13", [])
        assert result.total_requests == 0
        assert result.classified_categories == []


# ----------------------------------------------------------------------
# API Integration Tests
# ----------------------------------------------------------------------

class TestAnalysisAPI:
    """Integration tests for analysis API endpoints."""

    @pytest.fixture(autouse=True)
    async def setup_analysis_data(self, async_client):
        """Seed test data and clean up after each test."""
        async for session in get_db_session():
            await _clear_analysis_data(session)

            recon_records = [
                ("GET", "/admin/index.html", None, 0),
                ("GET", "/api/v1/users", None, 10),
                ("GET", "/.env", None, 20),
                ("GET", "/.git/HEAD", None, 30),
                ("GET", "/config/database.yml", None, 40),
                ("GET", "/backup/site.zip", None, 50),
                ("GET", "/wp-login.php", "redirect_to=/admin", 60),
                ("POST", "/wp-login.php", None, 70),
                ("GET", "/phpmyadmin", None, 80),
                ("GET", "/dashboard", None, 90),
            ]
            await _seed_interactions(session, "192.168.1.100", recon_records)

            probe_records = [
                ("GET", "/login", None, 0),
                ("POST", "/login", "user=admin", 5),
                ("POST", "/login", "user=root", 10),
                ("POST", "/login", "user=test", 15),
            ]
            await _seed_interactions(session, "192.168.1.200", probe_records)
            break

        yield

        async for session in get_db_session():
            await _clear_analysis_data(session)
            break

    async def test_run_analysis_endpoint(self, async_client):
        """Analysis endpoint should create profiles."""
        response = await async_client.post("/api/v1/analysis/run")
        assert response.status_code == 200
        data = response.json()
        assert data["source_ips_processed"] == 2
        assert data["profiles_created"] == 2
        assert data["profiles_updated"] == 0

    async def test_list_profiles_after_run(self, async_client):
        """Listing profiles should return both profiles."""
        await async_client.post("/api/v1/analysis/run")

        response = await async_client.get("/api/v1/analysis/profiles")
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["items"]) == 2

    async def test_get_single_profile(self, async_client):
        """Retrieving a profile should return the requested IP."""
        await async_client.post("/api/v1/analysis/run")

        response = await async_client.get("/api/v1/analysis/profiles/192.168.1.100")
        assert response.status_code == 200
        profile = response.json()
        assert profile["source_ip"] == "192.168.1.100"
        assert profile["total_requests"] == 10
        assert "Reconnaissance" in profile["classified_categories"]
        assert "Sensitive File Discovery" in profile["classified_categories"]

    async def test_get_missing_profile_returns_404(self, async_client):
        """Unknown IP should return 404."""
        response = await async_client.get("/api/v1/analysis/profiles/99.99.99.99")
        assert response.status_code == 404

    async def test_run_analysis_twice_updates(self, async_client):
        """Running analysis twice should update, not duplicate, profiles."""
        await async_client.post("/api/v1/analysis/run")

        response = await async_client.post("/api/v1/analysis/run")
        data = response.json()
        assert data["source_ips_processed"] == 2
        assert data["profiles_created"] == 0
        assert data["profiles_updated"] == 2

    async def test_filter_by_source_ip(self, async_client):
        """Filtering by source IP should return only that profile."""
        await async_client.post("/api/v1/analysis/run")

        response = await async_client.get(
            "/api/v1/analysis/profiles",
            params={"source_ip": "192.168.1.200"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["source_ip"] == "192.168.1.200"

    async def test_probe_ip_has_expected_categories(self, async_client):
        """Probe IP should trigger Credential Discovery and Repeated Probing."""
        await async_client.post("/api/v1/analysis/run")

        response = await async_client.get(
            "/api/v1/analysis/profiles/192.168.1.200"
        )
        assert response.status_code == 200
        profile = response.json()
        categories = profile["classified_categories"]
        assert "Credential Discovery" in categories
        assert "Repeated Probing" in categories

    async def test_filter_by_category(self, async_client):
        """Category filter should return only matching profiles."""
        await async_client.post("/api/v1/analysis/run")

        response = await async_client.get(
            "/api/v1/analysis/profiles",
            params={"category": "Credential Discovery"},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total"] >= 1
        assert all(
            "Credential Discovery" in item["classified_categories"]
            for item in data["items"]
        )

    async def test_profiles_pagination(self, async_client):
        """Limit and offset should return the requested page."""
        await async_client.post("/api/v1/analysis/run")

        response = await async_client.get(
            "/api/v1/analysis/profiles",
            params={"limit": 1, "offset": 1},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["items"]) == 1
        assert data["limit"] == 1
        assert data["offset"] == 1
