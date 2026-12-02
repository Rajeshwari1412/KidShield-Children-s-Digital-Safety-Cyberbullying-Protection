"""Text safety analysis and SSRF-hardened URL analyzer tests."""

from sqlalchemy import select
from app.models.safety import SafetyAnalysis, UrlAnalysis


def test_text_analysis_minimizes_storage_and_explains_calmly(test_env):
    client, SessionLocal, _ = test_env
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "child1@example.com",
            "password": "Password123",
            "full_name": "Arjun Nair",
            "role": "child",
            "age_group": "7_10",
            "privacy_accepted": True,
        },
    ).json()
    headers = {"Authorization": f"Bearer {reg['access_token']}"}

    secret_phrase = "Nobody likes you. Don't come to school tomorrow."
    res = client.post("/api/v1/analyze/text", json={"text": secret_phrase}, headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body["predicted_category"] == "threatening_language"
    assert body["risk_level"] in {"high", "urgent_human_review"}
    assert body["requires_human_review"] is True
    assert len(body["suggested_actions"]) >= 3

    # Verify raw message text is NOT persisted in SafetyAnalysis
    with SessionLocal() as db:
        row = db.scalar(select(SafetyAnalysis).where(SafetyAnalysis.id == body["analysis_id"]))
        assert row is not None
        assert secret_phrase not in str(row.indicators_json)
        assert len(row.input_hash) == 64


def test_url_analyzer_ssrf_and_phishing_and_query_stripping(test_env):
    client, SessionLocal, _ = test_env
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "child2@example.com",
            "password": "Password123",
            "full_name": "Meera Rao",
            "role": "child",
            "age_group": "11_13",
            "privacy_accepted": True,
        },
    ).json()
    headers = {"Authorization": f"Bearer {reg['access_token']}"}

    # SSRF / internal targets blocked (including IPv4-mapped IPv6 & decimal IP)
    for target in (
        "http://127.0.0.1:8000/admin",
        "http://localhost:5432/",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/internal",
        "http://[::ffff:127.0.0.1]/admin",
        "http://[::ffff:169.254.169.254]/latest/meta-data/",
        "http://2130706433/",
        "javascript:alert(1)",
    ):
        r = client.post("/api/v1/analyze/url", json={"url": target}, headers=headers)
        assert r.status_code == 200
        assert r.json()["risk_classification"] == "high_risk"

    # Lookalike phishing URL strips sensitive query params in storage
    phish = client.post(
        "/api/v1/analyze/url",
        json={"url": "https://r0blox-login.xyz/claim?session=supersecret123"},
        headers=headers,
    )
    assert phish.status_code == 200
    assert phish.json()["risk_classification"] == "high_risk"

    with SessionLocal() as db:
        u_row = db.scalar(select(UrlAnalysis).where(UrlAnalysis.id == phish.json()["analysis_id"]))
        assert u_row is not None
        assert "supersecret123" not in u_row.sanitized_path_summary

    # Unverified HTTPS public domain never falsely claims safe
    unknown = client.post(
        "/api/v1/analyze/url",
        json={"url": "https://example.org/math-notes"},
        headers=headers,
    )
    assert unknown.status_code == 200
    assert unknown.json()["risk_classification"] == "unknown"
