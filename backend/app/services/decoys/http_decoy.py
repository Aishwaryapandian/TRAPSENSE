
import asyncio
from collections import deque
from datetime import datetime, timezone
import json
import ipaddress
from typing import Any, Dict, Optional

import uvicorn
from sqlalchemy import select, update

from app.core.config import settings
from app.core.database import get_session_maker
from app.core.logging import logger
from app.models.decoy_interaction import DecoyInteraction
from app.models.attacker_behavior import AttackerBehaviorProfile
from app.services.analysis.analyzer import behavior_analyzer
from app.services.decoys.adaptive_engine import select_adaptive_response
from app.services.decoys.dynamic_fake_assets import build_dynamic_fake_response
from app.services.scoring.scorer import calculate_effectiveness_score


class HTTPDecoyServer:
    """Controlled HTTP decoy server for local and authorized lab use."""

    MAX_BODY_CAPTURE_BYTES = 4096

    def __init__(
        self,
        host: str = "127.0.0.1",
        port: int = 8080,
        decoy_id: str = "http-decoy-primary",
        response_status: int = 200,
        response_body: Optional[Dict[str, Any]] = None,
    ):
        allowed_hosts = {"127.0.0.1", "localhost", "::1"}

        if settings.DECOY_LAB_MODE:
            allowed_hosts.add("192.168.56.1")
            if settings.DECOY_ALLOW_ALL_INTERFACES:
                allowed_hosts.add("0.0.0.0")

        if host not in allowed_hosts:
            logger.warning(
                "Unauthorized decoy host '%s'. Enforcing 127.0.0.1.",
                host,
            )
            self.host = "127.0.0.1"
        else:
            self.host = host

        self.port = port
        self.decoy_id = decoy_id
        self.response_status = response_status
        self.response_body = response_body or {
            "status": "ok",
            "message": "Service operational",
        }

        self._server: Optional[uvicorn.Server] = None
        self._server_task: Optional[asyncio.Task] = None
        self._interaction_count = 0
        self._recent_interactions: deque = deque(maxlen=500)
        self._lock = asyncio.Lock()

    @property
    def is_running(self) -> bool:
        return (
            self._server is not None
            and getattr(self._server, "started", False)
        )

    @property
    def interaction_count(self) -> int:
        return self._interaction_count

    def get_status(self) -> Dict[str, Any]:
        return {
            "decoy_id": self.decoy_id,
            "host": self.host,
            "port": self.port,
            "is_running": self.is_running,
            "total_recorded_interactions": self._interaction_count,
        }

    def _create_asgi_app(self):
        async def asgi_app(scope, receive, send):
            await self._handle_http_request(scope, receive, send)

        return asgi_app

    @staticmethod
    def _classify_request(
        path: str,
        query_string: Optional[str],
    ) -> list[str]:
        path_lower = path.lower()
        query_lower = (query_string or "").lower()
        categories = []

        sensitive_patterns = (
            ".env",
            ".git",
            "wp-config",
            "credentials",
            "secrets",
            "config.php",
        )

        if any(
            pattern in path_lower or pattern in query_lower
            for pattern in sensitive_patterns
        ):
            categories.append("Sensitive File Discovery")

        enumeration_patterns = (
            "/admin",
            "/login",
            "/api",
            "/wp-admin",
            "/phpmyadmin",
            "/dashboard",
        )

        if any(pattern in path_lower for pattern in enumeration_patterns):
            categories.append("Web Enumeration")

        if not categories and path.count("/") >= 3:
            categories.append("Reconnaissance")

        return categories

    async def _get_engagement_score(self, source_ip: str) -> float:
        """Get the engagement score for this IP on this decoy."""

        session_maker = get_session_maker()

        if session_maker is None:
            return 0.0

        try:
            async with session_maker() as session:
                result = await session.execute(
                    select(AttackerBehaviorProfile).where(
                        AttackerBehaviorProfile.source_ip == source_ip,
                        AttackerBehaviorProfile.decoy_id == self.decoy_id,
                    )
                )
                profile = result.scalar_one_or_none()

                if profile is None:
                    return 0.0

                score_result = calculate_effectiveness_score(
                    total_requests=profile.total_requests,
                    unique_paths=profile.unique_paths,
                    sensitive_path_attempts=profile.sensitive_path_attempts,
                    repetition_ratio=profile.repetition_ratio,
                    duration_seconds=profile.duration_seconds,
                )

                return float(score_result["score"])

        except Exception as exc:
            logger.warning(
                "Engagement score lookup failed for %s on %s: %s",
                source_ip,
                self.decoy_id,
                exc,
            )
            return 0.0

    async def _analyze_attacker(
        self,
        source_ip: str,
    ) -> tuple[list[str], float]:
        """Analyze this IP's interactions with this specific decoy."""

        if source_ip in ("127.0.0.1", "::1", "localhost"):
            logger.info(
                "[BEHAVIOR-ANALYSIS] Skipping historical profiling "
                "for loopback IP: %s",
                source_ip,
            )
            return [], 0.0

        session_maker = get_session_maker()

        if session_maker is None:
            return [], 0.0

        try:
            async with session_maker() as session:
                profile = await behavior_analyzer.analyze_source_ip(
                    source_ip,
                    session,
                    decoy_id=self.decoy_id,
                )

                await session.commit()

                categories = list(profile.classified_categories or [])

                score_result = calculate_effectiveness_score(
                    total_requests=profile.total_requests,
                    unique_paths=profile.unique_paths,
                    sensitive_path_attempts=profile.sensitive_path_attempts,
                    repetition_ratio=profile.repetition_ratio,
                    duration_seconds=profile.duration_seconds,
                )

                score = float(score_result["score"])

                logger.info(
                    "[BEHAVIOR-ANALYSIS] IP=%s decoy=%s "
                    "categories=%s score=%.2f",
                    source_ip,
                    self.decoy_id,
                    categories,
                    score,
                )

                return categories, score

        except Exception as exc:
            logger.error(
                "Attacker analysis failed for %s on %s: %s",
                source_ip,
                self.decoy_id,
                exc,
            )
            return [], 0.0

    async def _update_persisted_response_status(
        self,
        record: Dict[str, Any],
        response_status: int,
    ) -> None:
        """Synchronize the stored response status with the actual response."""

        session_maker = get_session_maker()

        if session_maker is None:
            return

        try:
            async with session_maker() as session:
                await session.execute(
                    update(DecoyInteraction)
                    .where(
                        DecoyInteraction.decoy_id == record["decoy_id"],
                        DecoyInteraction.source_ip == record["source_ip"],
                        DecoyInteraction.timestamp == record["timestamp"],
                    )
                    .values(response_status=response_status)
                )
                await session.commit()

        except Exception as exc:
            logger.warning(
                "Could not update persisted response status: %s",
                exc,
            )

    async def _handle_http_request(self, scope, receive, send) -> None:
        if scope.get("type") != "http":
            return

        timestamp = datetime.now(timezone.utc)
        method = scope.get("method", "UNKNOWN").upper()
        path = scope.get("path", "/")

        query_bytes = scope.get("query_string", b"")
        query_string = (
            query_bytes.decode("utf-8", errors="replace")
            if query_bytes
            else None
        )

        client = scope.get("client")
        peer_ip = client[0] if client else "127.0.0.1"
        source_port = client[1] if client else None

        headers: Dict[str, str] = {}

        for key_bytes, val_bytes in scope.get("headers", []):
            try:
                key = key_bytes.decode("latin1").lower()
                value = val_bytes.decode("latin1", errors="replace")
                headers[key] = value
            except (AttributeError, UnicodeError):
                continue

        # Determine the original client IP behind the production proxy.
        source_ip = peer_ip

        if settings.ENVIRONMENT.lower() == "production":
            candidate = headers.get("cf-connecting-ip", "").strip()

            try:
                if candidate:
                    source_ip = str(ipaddress.ip_address(candidate))
            except ValueError:
                source_ip = peer_ip

        else:
            forwarded_for = headers.get("x-forwarded-for")

            if peer_ip == "172.24.64.1" and forwarded_for:
                candidate = forwarded_for.split(",")[0].strip()

                try:
                    source_ip = str(ipaddress.ip_address(candidate))
                except ValueError:
                    source_ip = peer_ip

        user_agent = headers.get("user-agent")

        # Read only a bounded amount of request-body data.
        body_chunks = []
        body_bytes_read = 0
        body_truncated = False

        while True:
            message = await receive()
            chunk = message.get("body", b"")

            if chunk:
                remaining = self.MAX_BODY_CAPTURE_BYTES - body_bytes_read

                if remaining > 0:
                    captured = chunk[:remaining]
                    body_chunks.append(captured)
                    body_bytes_read += len(captured)

                if len(chunk) > remaining:
                    body_truncated = True

            if not message.get("more_body", False):
                break

        is_production = settings.ENVIRONMENT.lower() == "production"

        sensitive_headers = {
            "authorization",
            "cookie",
            "set-cookie",
            "proxy-authorization",
        }

        safe_headers = {
            key: value
            for key, value in headers.items()
            if key not in sensitive_headers
        }

        body_preview = None

        if not is_production and body_chunks:
            body_preview = (
                b"".join(body_chunks)
                .decode("utf-8", errors="replace")
                .replace("\x00", "")
            )

        stored_query = None if is_production else query_string

        request_metadata = {
            "headers": safe_headers,
            "query_string": stored_query,
            "content_type": headers.get("content-type"),
            "content_length": headers.get("content-length"),
            "body_preview": body_preview,
            "body_truncated": body_truncated,
        }

        immediate_categories = self._classify_request(
            path,
            query_string,
        )

        initial_result = select_adaptive_response(
            categories=immediate_categories,
            engagement_score=0.0,
        )

        response_status = (
            404
            if initial_result["response_profile"] == "resource_not_found"
            else self.response_status
        )

        interaction_record = {
            "decoy_id": self.decoy_id,
            "timestamp": timestamp,
            "source_ip": source_ip,
            "source_port": source_port,
            "http_method": method,
            "requested_path": path,
            "query_params": stored_query,
            "user_agent": user_agent,
            "request_metadata": request_metadata,
            "response_status": response_status,
        }

        self._interaction_count += 1
        self._recent_interactions.append(interaction_record)

        logger.info(
            "[DECOY-ALERT] %s recorded from %s:%s -> %s %s [UA: %s]",
            self.decoy_id,
            source_ip,
            source_port,
            method,
            path,
            user_agent or "None",
        )

        await self._persist_interaction(interaction_record)

        analyzed_categories, engagement_score = (
            await self._analyze_attacker(source_ip)
        )

        combined_categories = list(
            dict.fromkeys(immediate_categories + analyzed_categories)
        )

        adaptive_result = select_adaptive_response(
            categories=combined_categories,
            engagement_score=engagement_score,
        )

        # Select a synthetic asset based on the requested URL path.
        dynamic_result = build_dynamic_fake_response(path)

        if dynamic_result["asset"] != "generic_fake_resource":
            response_body = dynamic_result
            response_status = 200

            logger.info(
                "[DYNAMIC-FAKE-ASSET] asset=%s path=%s",
                dynamic_result["asset"],
                path,
            )
        else:
            if adaptive_result["response_profile"] == "default":
                response_body = self.response_body
            else:
                response_body = adaptive_result["response_body"]

            response_status = (
                404
                if adaptive_result["response_profile"] == "resource_not_found"
                else self.response_status
            )

        interaction_record["response_status"] = response_status

        await self._update_persisted_response_status(
            interaction_record,
            response_status,
        )

        logger.info(
            "[ADAPTIVE-DECOY] profile=%s reason=%s score=%.2f categories=%s",
            adaptive_result["response_profile"],
            adaptive_result["reason"],
            engagement_score,
            combined_categories,
        )

        response_bytes = json.dumps(response_body).encode("utf-8")

        await send({
            "type": "http.response.start",
            "status": response_status,
            "headers": [
                [b"content-type", b"application/json"],
                [b"content-length", str(len(response_bytes)).encode("ascii")],
                [b"server", b"nginx/1.22.1"],
            ],
        })

        await send({
            "type": "http.response.body",
            "body": response_bytes,
        })

    async def _persist_interaction(self, record: Dict[str, Any]) -> None:
        """Persist a captured interaction in the database."""

        session_maker = get_session_maker()

        if not session_maker:
            logger.warning(
                "Database session maker unavailable; skipped DB persistence."
            )
            return

        try:
            async with session_maker() as session:
                interaction = DecoyInteraction(
                    decoy_id=record["decoy_id"],
                    timestamp=record["timestamp"],
                    source_ip=record["source_ip"],
                    source_port=record.get("source_port"),
                    http_method=record["http_method"],
                    requested_path=record["requested_path"],
                    query_params=record.get("query_params"),
                    user_agent=record.get("user_agent"),
                    request_metadata=record.get("request_metadata", {}),
                    response_status=record.get("response_status", 200),
                )

                session.add(interaction)
                await session.commit()

        except Exception as exc:
            logger.error("Error saving decoy interaction: %s", exc)

    async def start(self) -> bool:
        async with self._lock:
            if self.is_running:
                logger.info(
                    "HTTP decoy '%s' is already running on %s:%s",
                    self.decoy_id,
                    self.host,
                    self.port,
                )
                return True

            config = uvicorn.Config(
                app=self._create_asgi_app(),
                host=self.host,
                port=self.port,
                log_level="error",
                access_log=False,
                loop="asyncio",
            )

            self._server = uvicorn.Server(config)
            self._server_task = asyncio.create_task(self._server.serve())

            for _ in range(50):
                if self._server.started:
                    break
                await asyncio.sleep(0.05)

            if not self._server.started:
                logger.error(
                    "Failed to start HTTP decoy '%s' on %s:%s",
                    self.decoy_id,
                    self.host,
                    self.port,
                )

                self._server.should_exit = True

                if self._server_task:
                    try:
                        await asyncio.wait_for(
                            self._server_task,
                            timeout=3.0,
                        )
                    except (asyncio.TimeoutError, asyncio.CancelledError):
                        self._server_task.cancel()

                self._server = None
                self._server_task = None
                return False

            logger.info(
                "HTTP decoy '%s' started on http://%s:%s",
                self.decoy_id,
                self.host,
                self.port,
            )
            return True

    async def stop(self) -> bool:
        async with self._lock:
            if self._server is None:
                return True

            self._server.should_exit = True

            if self._server_task:
                try:
                    await asyncio.wait_for(
                        self._server_task,
                        timeout=3.0,
                    )
                except (asyncio.TimeoutError, asyncio.CancelledError):
                    self._server_task.cancel()

            self._server = None
            self._server_task = None

            logger.info(
                "HTTP decoy '%s' stopped on http://%s:%s",
                self.decoy_id,
                self.host,
                self.port,
            )
            return True
