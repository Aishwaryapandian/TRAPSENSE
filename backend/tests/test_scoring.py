
from app.services.scoring.scorer import calculate_effectiveness_score


def test_empty_interactions_score_zero():
    result = calculate_effectiveness_score(
        total_requests=0,
        unique_paths=0,
        sensitive_path_attempts=0,
        repetition_ratio=0.0,
        duration_seconds=0.0,
    )
    assert result["score"] == 0
    assert result["interpretation"] == "No observed engagement"


def test_maximum_metrics_score_100():
    result = calculate_effectiveness_score(
        total_requests=10,
        unique_paths=10,
        sensitive_path_attempts=5,
        repetition_ratio=1.0,
        duration_seconds=300.0,
    )
    assert result["score"] == 100


def test_sensitive_probes_increase_score():
    baseline = calculate_effectiveness_score(
        total_requests=5,
        unique_paths=3,
        sensitive_path_attempts=0,
        repetition_ratio=0.0,
        duration_seconds=60.0,
    )
    probed = calculate_effectiveness_score(
        total_requests=5,
        unique_paths=3,
        sensitive_path_attempts=2,
        repetition_ratio=0.0,
        duration_seconds=60.0,
    )
    assert probed["score"] > baseline["score"]


def test_score_stays_within_zero_and_100():
    result = calculate_effectiveness_score(
        total_requests=100,
        unique_paths=100,
        sensitive_path_attempts=50,
        repetition_ratio=2.0,
        duration_seconds=5000.0,
    )
    assert 0 <= result["score"] <= 100


def test_negative_metrics_do_not_create_negative_score():
    result = calculate_effectiveness_score(
        total_requests=-1,
        unique_paths=-2,
        sensitive_path_attempts=-3,
        repetition_ratio=-0.5,
        duration_seconds=-10.0,
    )
    assert result["score"] == 0
