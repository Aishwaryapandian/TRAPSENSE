"""
Rule-Based Attacker Behavior Classifier for TRAPSENSE.

Classification System Overview
================================
This module applies a transparent, deterministic rule set to a list of
HTTP interactions from a single source IP to identify behavioral patterns.

Categories (not mutually exclusive — multiple can apply):
──────────────────────────────────────────────────────────
1. RECONNAISSANCE
   Rule: Attacker touches 5+ distinct top-level URL namespaces OR
         performs sequential, broad path scanning (short paths at root level).
   Evidence: Variety of first-level path segments (e.g., /admin, /api,
             /config, /.git, /robots.txt accessed in one session).

2. CREDENTIAL_DISCOVERY
   Rule: Any request path or query string matches credential-related
         patterns (login, auth, passwd, password, credentials, htpasswd,
         .env with user/pass variables, /wp-login, /xmlrpc.php).
   Evidence: attacker is attempting to locate or brute-force credentials.

3. SENSITIVE_FILE_DISCOVERY
   Rule: Any requested path matches known sensitive file signatures:
         .env, .git, .ssh, id_rsa, private.key, backup, web.config,
         wp-config.php, database.yml, secrets.yml, docker-compose.yml,
         /etc/passwd, shadow, .bash_history, .aws/credentials.
   Evidence: attacker is scanning for secrets and configuration leakage.

4. WEB_ENUMERATION
   Rule: 3+ requests to standard web-framework or CMS admin/panel paths
         OR 3+ requests using HTTP methods beyond GET (POST, PUT, DELETE,
         PATCH, OPTIONS). Common paths include /admin, /phpmyadmin,
         /wp-admin, /dashboard, /manager, /console, /setup.
   Evidence: automated web scanner or manual exploration of web surfaces.

5. REPEATED_PROBING
   Rule: The repetition_ratio (duplicate path requests / total requests)
         exceeds 0.3, meaning 30%+ of requests are to paths already
         visited. OR the same path is requested 3+ times.
   Evidence: brute-force or retry behaviour — scanning multiple payloads
             at the same endpoint.

Metrics computed per session
──────────────────────────────────────────────────────────
- total_requests: Count of all captured HTTP requests from source_ip.
- unique_paths: Count of distinct URL paths accessed.
- duration_seconds: Seconds between first and last request in session.
- request_frequency_per_min: Requests per minute (0 if single request).
- sensitive_path_attempts: Count of requests matching SENSITIVE_FILE_DISCOVERY paths.
- repetition_ratio: (total_requests - unique_paths) / total_requests.
"""

import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Sequence


# ── Sensitive-file path patterns (lowercase matching) ────────────────────────
SENSITIVE_PATH_PATTERNS: List[str] = [
    ".env", ".env.", "web.config", "wp-config", ".git/", ".git\\",
    "/.ssh/", "id_rsa", "private.key", "secret", "backup",
    "database.yml", "database.yaml", "secrets.yml", "secrets.yaml",
    "docker-compose.yml", "docker-compose.yaml", "/etc/passwd",
    "/etc/shadow", ".bash_history", ".aws/credentials", "credentials.json",
    "config.php", "settings.py", "local_settings.py", "appsettings.json",
    ".htpasswd", ".htaccess",
]

# ── Credential-hunting path/query patterns (lowercase matching) ───────────────
CREDENTIAL_PATH_PATTERNS: List[str] = [
    "login", "/auth", "password", "passwd", "credentials",
    "wp-login", "xmlrpc.php", "/signin", "/sign-in",
    "admin-login", "user-login", "user_login", "htpasswd",
    "ldap", "oauth", "token", "api-key", "apikey", "access_key",
]

# ── Web-enumeration panel paths (lowercase matching) ─────────────────────────
WEB_ENUM_PANEL_PATTERNS: List[str] = [
    "/admin", "/phpmyadmin", "/wp-admin", "/dashboard",
    "/manager", "/console", "/setup", "/install",
    "/webadmin", "/cpanel", "/plesk", "/directadmin",
    "/jmx-console", "/status", "/server-status", "/actuator",
    "/swagger", "/graphql", "/graphiql",
]

# ── Non-read HTTP methods ────────────────────────────────────────────────────
WRITE_METHODS = {"POST", "PUT", "DELETE", "PATCH"}


@dataclass
class InteractionRecord:
    """Lightweight representation of a single decoy interaction for classification."""

    path: str
    method: str
    query_params: str | None
    timestamp: datetime


@dataclass
class ClassificationResult:
    """Full output of the behavior classification pipeline for one source IP."""

    source_ip: str
    first_seen: datetime
    last_seen: datetime
    total_requests: int
    unique_paths: int
    duration_seconds: float
    request_frequency_per_min: float
    sensitive_path_attempts: int
    repetition_ratio: float
    classified_categories: List[str]
    classification_details: Dict[str, Any]


def _normalize_path(path: str) -> str:
    """Lowercase and strip query strings from a path for pattern matching."""
    return path.lower().split("?")[0]


def _matches_any(target: str, patterns: Sequence[str]) -> bool:
    """Return True if the lowercase target string contains any of the patterns."""
    t = target.lower()
    return any(p in t for p in patterns)


def classify_interactions(
    source_ip: str,
    interactions: List[Dict[str, Any]],
) -> ClassificationResult:
    """
    Apply the TRAPSENSE rule-based classification pipeline to a list of
    interaction dicts from one source IP.

    Parameters
    ----------
    source_ip : str
        The attacker's source IP address.
    interactions : list of dict
        Each dict must contain: 'requested_path', 'http_method',
        'query_params', 'timestamp'.

    Returns
    -------
    ClassificationResult
        All computed metrics and applied classification categories.
    """
    if not interactions:
        now = datetime.now(timezone.utc)
        return ClassificationResult(
            source_ip=source_ip,
            first_seen=now,
            last_seen=now,
            total_requests=0,
            unique_paths=0,
            duration_seconds=0.0,
            request_frequency_per_min=0.0,
            sensitive_path_attempts=0,
            repetition_ratio=0.0,
            classified_categories=[],
            classification_details={},
        )

    # ── Parse timestamps ──────────────────────────────────────────────────────
    timestamps: List[datetime] = []
    for ix in interactions:
        ts = ix.get("timestamp")
        if isinstance(ts, str):
            # Handle ISO-format strings from SQLite
            try:
                ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            except ValueError:
                ts = datetime.now(timezone.utc)
        elif not isinstance(ts, datetime):
            ts = datetime.now(timezone.utc)
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        timestamps.append(ts)

    first_seen = min(timestamps)
    last_seen = max(timestamps)
    duration_seconds = (last_seen - first_seen).total_seconds()

    # ── Core path/method metrics ──────────────────────────────────────────────
    paths = [_normalize_path(ix.get("requested_path", "/")) for ix in interactions]
    methods = [ix.get("http_method", "GET").upper() for ix in interactions]
    queries = [ix.get("query_params") or "" for ix in interactions]

    total_requests = len(paths)
    path_counts = Counter(paths)
    unique_paths = len(path_counts)

    # Repetition ratio: fraction of requests that are to a path already visited
    repeated_requests = sum(c - 1 for c in path_counts.values())
    repetition_ratio = round(repeated_requests / total_requests, 4) if total_requests > 0 else 0.0

    # Frequency
    if duration_seconds > 0:
        request_frequency_per_min = round((total_requests / duration_seconds) * 60, 4)
    else:
        request_frequency_per_min = 0.0

    # ── Sensitive-file attempts ───────────────────────────────────────────────
    sensitive_hits = [
        p for p, q in zip(paths, queries)
        if _matches_any(p, SENSITIVE_PATH_PATTERNS) or _matches_any(q, SENSITIVE_PATH_PATTERNS)
    ]
    sensitive_path_attempts = len(sensitive_hits)

    # ── Rule 1: RECONNAISSANCE ────────────────────────────────────────────────
    # Condition: 5+ distinct first-level URL namespaces (e.g. /admin ≠ /api)
    top_level_segments = set()
    for p in paths:
        parts = [seg for seg in p.strip("/").split("/") if seg]
        top_level_segments.add(parts[0] if parts else "/")

    is_reconnaissance = len(top_level_segments) >= 5
    recon_evidence: List[str] = []
    if is_reconnaissance:
        recon_evidence = sorted(top_level_segments)

    # ── Rule 2: CREDENTIAL_DISCOVERY ─────────────────────────────────────────
    cred_matches = [
        p for p, q in zip(paths, queries)
        if _matches_any(p, CREDENTIAL_PATH_PATTERNS) or _matches_any(q, CREDENTIAL_PATH_PATTERNS)
    ]
    is_credential_discovery = len(cred_matches) > 0
    cred_evidence = sorted(set(cred_matches))

    # ── Rule 3: SENSITIVE_FILE_DISCOVERY ─────────────────────────────────────
    is_sensitive_file = sensitive_path_attempts > 0
    sensitive_evidence = sorted(set(sensitive_hits))

    # ── Rule 4: WEB_ENUMERATION ───────────────────────────────────────────────
    # Condition A: 3+ requests to known panel paths
    panel_hits = [p for p in paths if _matches_any(p, WEB_ENUM_PANEL_PATTERNS)]
    # Condition B: 3+ requests using write HTTP methods
    write_method_hits = [m for m in methods if m in WRITE_METHODS]
    is_web_enum = len(set(panel_hits)) >= 3 or len(write_method_hits) >= 3
    enum_evidence = sorted(set(panel_hits)) + [f"method:{m}" for m in sorted(set(write_method_hits))]

    # ── Rule 5: REPEATED_PROBING ──────────────────────────────────────────────
    # Condition: repetition_ratio > 0.3 OR any single path requested 3+ times
    max_repeat = max(path_counts.values()) if path_counts else 0
    is_repeated_probing = repetition_ratio > 0.3 or max_repeat >= 3
    probe_evidence: List[str] = []
    if is_repeated_probing:
        probe_evidence = [
            f"{path}(×{count})"
            for path, count in sorted(path_counts.items(), key=lambda x: -x[1])
            if count >= 2
        ]

    # ── Assemble categories ───────────────────────────────────────────────────
    classified_categories: List[str] = []
    if is_reconnaissance:
        classified_categories.append("Reconnaissance")
    if is_credential_discovery:
        classified_categories.append("Credential Discovery")
    if is_sensitive_file:
        classified_categories.append("Sensitive File Discovery")
    if is_web_enum:
        classified_categories.append("Web Enumeration")
    if is_repeated_probing:
        classified_categories.append("Repeated Probing")

    classification_details: Dict[str, Any] = {
        "rules_evaluated": {
            "Reconnaissance": {
                "triggered": is_reconnaissance,
                "rule": "≥5 distinct top-level URL namespaces accessed",
                "evidence": recon_evidence,
            },
            "Credential Discovery": {
                "triggered": is_credential_discovery,
                "rule": "Path or query string matches credential-related patterns",
                "evidence": cred_evidence,
            },
            "Sensitive File Discovery": {
                "triggered": is_sensitive_file,
                "rule": "Path matches known sensitive file/config signatures",
                "evidence": sensitive_evidence,
            },
            "Web Enumeration": {
                "triggered": is_web_enum,
                "rule": "≥3 distinct admin/panel paths OR ≥3 write-method (POST/PUT/DELETE/PATCH) requests",
                "evidence": enum_evidence,
            },
            "Repeated Probing": {
                "triggered": is_repeated_probing,
                "rule": "repetition_ratio > 0.30 OR any path requested ≥3 times",
                "evidence": probe_evidence,
            },
        },
        "top_paths": [
            {"path": p, "count": c}
            for p, c in path_counts.most_common(10)
        ],
        "methods_used": dict(Counter(methods)),
    }

    return ClassificationResult(
        source_ip=source_ip,
        first_seen=first_seen,
        last_seen=last_seen,
        total_requests=total_requests,
        unique_paths=unique_paths,
        duration_seconds=round(duration_seconds, 3),
        request_frequency_per_min=request_frequency_per_min,
        sensitive_path_attempts=sensitive_path_attempts,
        repetition_ratio=repetition_ratio,
        classified_categories=classified_categories,
        classification_details=classification_details,
    )
