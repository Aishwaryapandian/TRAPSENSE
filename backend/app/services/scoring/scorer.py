
"""Evidence-based decoy engagement scoring for TRAPSENSE.

The score measures observable engagement with a decoy.
It does not prove that an attacker was deceived.
"""

from typing import Any


def _clamp(value: float, maximum: float) -> float:
    """Normalize a non-negative value to the range 0.0–1.0."""
    return min(max(value, 0.0) / maximum, 1.0)


def calculate_effectiveness_score(
    *,
    total_requests: int,
    unique_paths: int,
    sensitive_path_attempts: int,
    repetition_ratio: float,
    duration_seconds: float,
) -> dict[str, Any]:
    """Calculate a documented 0–100 decoy engagement score.

    Weights:
        Request volume:       20 points
        Path exploration:     25 points
        Sensitive-path probes:30 points
        Interaction duration: 15 points
        Repeated probing:     10 points
    """
    requests = max(0, total_requests)
    paths = max(0, unique_paths)
    sensitive = max(0, sensitive_path_attempts)
    duration = max(0.0, duration_seconds)
    repetition = min(max(repetition_ratio, 0.0), 1.0)

    components = {
        "request_volume": round(_clamp(requests, 10) * 20, 2),
        "path_exploration": round(_clamp(paths, 10) * 25, 2),
        "sensitive_path_probes": round(_clamp(sensitive, 5) * 30, 2),
        "interaction_duration": round(_clamp(duration, 300) * 15, 2),
        "repeated_probing": round(repetition * 10, 2),
    }

    score = round(sum(components.values()), 2)

    return {
        "score": score,
        "components": components,
        "interpretation": (
            "No observed engagement"
            if requests == 0
            else "High observed engagement"
            if score >= 70
            else "Moderate observed engagement"
            if score >= 35
            else "Low observed engagement"
        ),
        "metric_note": (
            "This score measures observed decoy engagement, "
            "not proof of successful deception."
        ),
    }
