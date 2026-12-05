
from app.services.decoys.adaptive_engine import select_adaptive_response


def test_default_response_when_no_categories_match():
    result = select_adaptive_response()

    assert result["response_profile"] == "default"
    assert result["response_body"]["status"] == "ok"


def test_sensitive_path_discovery_selects_safe_not_found_response():
    result = select_adaptive_response(
        categories=["Sensitive File Discovery"],
        engagement_score=80,
    )

    assert result["response_profile"] == "resource_not_found"
    assert result["response_body"]["status"] == "not_found"


def test_reconnaissance_selects_gateway_response():
    result = select_adaptive_response(
        categories=["Reconnaissance"],
        engagement_score=20,
    )

    assert result["response_profile"] == "gateway"


def test_web_enumeration_requires_score_threshold():
    low = select_adaptive_response(
        categories=["Web Enumeration"],
        engagement_score=20,
    )
    high = select_adaptive_response(
        categories=["Web Enumeration"],
        engagement_score=50,
    )

    assert low["response_profile"] == "default"
    assert high["response_profile"] == "application_endpoint"


def test_invalid_score_uses_default_response():
    result = select_adaptive_response(
        categories=["Reconnaissance"],
        engagement_score=101,
    )

    assert result["response_profile"] == "default"


def test_unknown_category_uses_default_response():
    result = select_adaptive_response(
        categories=["Unknown Category"],
        engagement_score=50,
    )

    assert result["response_profile"] == "default"

def test_adaptation_does_not_infer_sensitive_activity_from_unrelated_request():
    from app.services.decoys.http_decoy import HTTPDecoyServer

    categories = HTTPDecoyServer._classify_request(
        "/ping",
        "host=127.0.0.1",
    )

    assert "Sensitive File Discovery" not in categories


def test_adaptation_classifies_sensitive_path_from_current_request():
    from app.services.decoys.http_decoy import HTTPDecoyServer

    categories = HTTPDecoyServer._classify_request(
        "/.env",
        None,
    )

    assert "Sensitive File Discovery" in categories
