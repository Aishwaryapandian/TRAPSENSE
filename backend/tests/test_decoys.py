
import asyncio
import json
from types import SimpleNamespace

import httpx
import pytest

from app.services.decoys.http_decoy import HTTPDecoyServer


@pytest.mark.asyncio
async def test_decoy_lifecycle():
    """Test that HTTPDecoyServer starts and stops cleanly on a local port."""
    decoy = HTTPDecoyServer(
        host="127.0.0.1",
        port=9091,
        decoy_id="test-decoy-lifecycle",
    )
    assert not decoy.is_running

    started = await decoy.start()
    assert started is True
    assert decoy.is_running is True

    status = decoy.get_status()
    assert status["is_running"] is True
    assert status["decoy_id"] == "test-decoy-lifecycle"
    assert status["port"] == 9091
    assert status["host"] == "127.0.0.1"

    stopped = await decoy.stop()
    assert stopped is True
    assert decoy.is_running is False


@pytest.mark.asyncio
async def test_decoy_host_enforcement():
    """Test that non-local interfaces are restricted to 127.0.0.1."""
    decoy = HTTPDecoyServer(
        host="0.0.0.0",
        port=9092,
        decoy_id="test-host-restrict",
    )
    assert decoy.host == "127.0.0.1"


@pytest.mark.asyncio
async def test_decoy_interaction_capture():
    """Test request capture and metadata persistence."""
    decoy = HTTPDecoyServer(
        host="127.0.0.1",
        port=9093,
        decoy_id="test-capture",
    )
    await decoy.start()

    try:
        async with httpx.AsyncClient() as client:
            get_resp = await client.get(
                "http://127.0.0.1:9093/admin/login?source=scanner",
                headers={
                    "User-Agent": "CyberProbe/1.0",
                    "X-Custom-Scanner": "TestProbe",
                },
            )
            assert get_resp.status_code == 200
            assert get_resp.json()["status"] == "ok"
            assert "server" in get_resp.headers

            post_payload = {
                "username": "admin",
                "password": "malicious' OR '1'='1",
            }
            post_resp = await client.post(
                "http://127.0.0.1:9093/api/v1/auth",
                json=post_payload,
                headers={"User-Agent": "AttackerClient/2.4"},
            )
            assert post_resp.status_code == 200
            assert post_resp.json()["status"] == "ok"

        await asyncio.sleep(0.1)

        assert decoy.interaction_count == 2
        recent = list(decoy._recent_interactions)
        assert len(recent) == 2

        get_record = recent[0]
        assert get_record["decoy_id"] == "test-capture"
        assert get_record["http_method"] == "GET"
        assert get_record["requested_path"] == "/admin/login"
        assert get_record["query_params"] == "source=scanner"
        assert get_record["user_agent"] == "CyberProbe/1.0"
        assert get_record["source_ip"] == "127.0.0.1"
        assert "x-custom-scanner" in get_record["request_metadata"]["headers"]

        post_record = recent[1]
        assert post_record["http_method"] == "POST"
        assert post_record["requested_path"] == "/api/v1/auth"
        assert post_record["user_agent"] == "AttackerClient/2.4"
        assert post_record["request_metadata"]["body_preview"] is not None
        assert "malicious" in post_record["request_metadata"]["body_preview"]

    finally:
        await decoy.stop()


@pytest.mark.asyncio
async def test_decoy_safe_isolation():
    """Verify malicious-looking payloads are captured but never executed."""
    decoy = HTTPDecoyServer(
        host="127.0.0.1",
        port=9094,
        decoy_id="test-isolation",
    )
    await decoy.start()

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "http://127.0.0.1:9094/ping?host=127.0.0.1;cat%20/etc/passwd;rm%20-rf%20/",
                content=b"`whoami` && powershell.exe -enc aW52b2tl",
                headers={"Content-Type": "application/octet-stream"},
            )
            assert resp.status_code == 200
            assert resp.json()["status"] == "ok"

        await asyncio.sleep(0.1)

        recent = list(decoy._recent_interactions)
        assert len(recent) == 1

        record = recent[0]
        assert record["requested_path"] == "/ping"
        assert "cat%20/etc/passwd" in record["query_params"]
        assert "`whoami`" in record["request_metadata"]["body_preview"]

    finally:
        await decoy.stop()


@pytest.mark.asyncio
async def test_decoy_api_endpoints(async_client):
    """Test decoy management and interaction retrieval APIs."""
    start_resp = await async_client.post(
        "/api/v1/decoys/start",
        json={
            "host": "127.0.0.1",
            "port": 9095,
            "decoy_id": "api-test-decoy",
        },
    )
    assert start_resp.status_code == 200

    start_data = start_resp.json()
    assert start_data["is_running"] is True
    assert start_data["decoy_id"] == "api-test-decoy"
    assert start_data["port"] == 9095

    status_resp = await async_client.get(
        "/api/v1/decoys/status?decoy_id=api-test-decoy"
    )
    assert status_resp.status_code == 200
    assert status_resp.json()["is_running"] is True

    async with httpx.AsyncClient() as direct_client:
        probe_resp = await direct_client.get(
            "http://127.0.0.1:9095/vulnerable-endpoint",
            headers={"User-Agent": "DecoyTester/1.0"},
        )
        assert probe_resp.status_code == 200

    await asyncio.sleep(0.1)

    list_resp = await async_client.get(
        "/api/v1/decoys/interactions?decoy_id=api-test-decoy"
    )
    assert list_resp.status_code == 200

    list_data = list_resp.json()
    assert list_data["total"] >= 1
    assert len(list_data["items"]) >= 1

    interaction_item = list_data["items"][0]
    assert interaction_item["decoy_id"] == "api-test-decoy"
    assert interaction_item["requested_path"] == "/vulnerable-endpoint"
    assert interaction_item["user_agent"] == "DecoyTester/1.0"
    assert interaction_item["source_ip"] == "127.0.0.1"

    item_id = interaction_item["id"]

    single_resp = await async_client.get(
        f"/api/v1/decoys/interactions/{item_id}"
    )
    assert single_resp.status_code == 200
    assert single_resp.json()["id"] == item_id
    assert single_resp.json()["requested_path"] == "/vulnerable-endpoint"

    not_found_resp = await async_client.get(
        "/api/v1/decoys/interactions/999999"
    )
    assert not_found_resp.status_code == 404

    filter_resp = await async_client.get(
        "/api/v1/decoys/interactions?http_method=GET"
    )
    assert filter_resp.status_code == 200
    assert filter_resp.json()["total"] >= 1

    stop_resp = await async_client.post(
        "/api/v1/decoys/stop?decoy_id=api-test-decoy"
    )
    assert stop_resp.status_code == 200
    assert stop_resp.json()["is_running"] is False


@pytest.mark.asyncio
async def test_decoy_large_payload_truncation():
    """Verify oversized payloads are safely truncated."""
    decoy = HTTPDecoyServer(
        host="127.0.0.1",
        port=9096,
        decoy_id="test-truncation",
    )
    await decoy.start()

    try:
        large_payload = b"A" * 10000

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "http://127.0.0.1:9096/upload",
                content=large_payload,
            )
            assert resp.status_code == 200

        await asyncio.sleep(0.1)

        recent = list(decoy._recent_interactions)
        assert len(recent) == 1

        metadata = recent[0]["request_metadata"]
        assert metadata["body_truncated"] is True
        assert len(metadata["body_preview"]) <= (
            HTTPDecoyServer.MAX_BODY_CAPTURE_BYTES
        )

    finally:
        await decoy.stop()


@pytest.mark.asyncio
async def test_decoy_custom_response():
    """Verify custom status codes and response bodies."""
    custom_body = {
        "error": "Authentication required",
        "realm": "Corporate Intranet",
    }

    decoy = HTTPDecoyServer(
        host="127.0.0.1",
        port=9097,
        decoy_id="test-custom-resp",
        response_status=401,
        response_body=custom_body,
    )
    await decoy.start()

    try:
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "http://127.0.0.1:9097/secure/portal"
            )
            assert resp.status_code == 401
            assert resp.json() == custom_body

    finally:
        await decoy.stop()


@pytest.mark.asyncio
async def test_api_pagination_and_query_filtering(async_client):
    """Test pagination and query filtering."""
    list_resp = await async_client.get(
        "/api/v1/decoys/interactions?limit=1&offset=0"
    )
    assert list_resp.status_code == 200

    data = list_resp.json()
    assert data["limit"] == 1
    assert data["offset"] == 0
    assert len(data["items"]) <= 1


@pytest.mark.asyncio
async def test_remote_attacker_triggers_live_behavior_analysis(monkeypatch):
    """Verify remote IP requests trigger analysis and adaptive responses."""

    from app.services.decoys import http_decoy

    decoy = HTTPDecoyServer(
        host="127.0.0.1",
        port=9098,
        decoy_id="test-remote-analysis",
    )

    simulated_ip = "203.0.113.77"
    analyzer_calls = []

    async def fake_analyze_source_ip(source_ip, session):
        analyzer_calls.append(source_ip)

        return SimpleNamespace(
            classified_categories=["Reconnaissance"],
            total_requests=3,
            unique_paths=3,
            sensitive_path_attempts=0,
            repetition_ratio=0.0,
            duration_seconds=10.0,
        )

    monkeypatch.setattr(
        http_decoy.behavior_analyzer,
        "analyze_source_ip",
        fake_analyze_source_ip,
    )

    received_messages = []
    sent_messages = []

    async def receive():
        if not received_messages:
            received_messages.append(True)
            return {
                "type": "http.request",
                "body": b"",
                "more_body": False,
            }

        return {
            "type": "http.disconnect",
        }

    async def send(message):
        sent_messages.append(message)

    scope = {
        "type": "http",
        "asgi": {
            "version": "3.0",
        },
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/dashboard",
        "raw_path": b"/dashboard",
        "query_string": b"",
        "headers": [
            (b"user-agent", b"RemoteAttackerTest/1.0"),
        ],
        "client": (simulated_ip, 54321),
        "server": ("127.0.0.1", 9098),
    }

    await decoy._handle_http_request(
        scope,
        receive,
        send,
    )

    # Verify the remote IP reaches the behavior analyzer.
    assert analyzer_calls == [simulated_ip]

    # Verify the interaction is recorded.
    assert decoy.interaction_count == 1

    record = list(decoy._recent_interactions)[0]
    assert record["source_ip"] == simulated_ip
    assert record["requested_path"] == "/dashboard"

    # Verify that an HTTP response was generated.
    response_start = next(
        message
        for message in sent_messages
        if message["type"] == "http.response.start"
    )

    response_body_message = next(
        message
        for message in sent_messages
        if message["type"] == "http.response.body"
    )

    assert response_start["status"] == 200

    response_data = json.loads(
        response_body_message["body"].decode("utf-8")
    )

    # Verify the adaptive gateway response.
    assert isinstance(response_data, dict)
    assert response_data["status"] == "ok"
    assert response_data["service"] == "gateway"
    assert response_data["message"] == "Gateway service operational"
