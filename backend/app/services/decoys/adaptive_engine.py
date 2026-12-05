
"""Rule-based adaptive response selection for TRAPSENSE.

This module selects predefined synthetic responses from observable
behavior categories and an engagement score. It never executes input
or reads host files.
"""

from typing import Any


DEFAULT_RESPONSE = {
    "status": "ok",
    "message": "Service operational",
}

RECON_RESPONSE = {
    "status": "ok",
    "service": "gateway",
    "message": "Gateway service operational",
}

ENUMERATION_RESPONSE = {
    "status": "ok",
    "service": "application",
    "message": "Application endpoint available",
}

SENSITIVE_PATH_RESPONSE = {
    "status": "not_found",
    "message": "The requested resource was not found",
}


def select_adaptive_response(
    *,
    categories: list[str] | None = None,
    engagement_score: float = 0.0,
) -> dict[str, Any]:
    """Choose a safe synthetic response using explicit decision rules.

    The score is an engagement metric, not proof of malicious intent.
    Unknown categories and invalid scores fall back to the default.
    """
    if not isinstance(engagement_score, (int, float)):
        return {
            "response_profile": "default",
            "response_body": DEFAULT_RESPONSE.copy(),
            "reason": "Invalid score; using default response",
        }

    if not 0 <= engagement_score <= 100:
        return {
            "response_profile": "default",
            "response_body": DEFAULT_RESPONSE.copy(),
            "reason": "Score outside allowed range; using default response",
        }

    safe_categories = {
        item
        for item in (categories or [])
        if isinstance(item, str)
    }

    if "Sensitive File Discovery" in safe_categories:
        profile = "resource_not_found"
        body = SENSITIVE_PATH_RESPONSE
        reason = "Sensitive-path discovery category observed"

    elif (
        "Web Enumeration" in safe_categories
        and engagement_score >= 35
    ):
        profile = "application_endpoint"
        body = ENUMERATION_RESPONSE
        reason = "Web enumeration observed with moderate or higher engagement"

    elif "Reconnaissance" in safe_categories:
        profile = "gateway"
        body = RECON_RESPONSE
        reason = "Reconnaissance category observed"

    else:
        profile = "default"
        body = DEFAULT_RESPONSE
        reason = "No matching adaptation rule"

    return {
        "response_profile": profile,
        "response_body": body.copy(),
        "reason": reason,
    }
