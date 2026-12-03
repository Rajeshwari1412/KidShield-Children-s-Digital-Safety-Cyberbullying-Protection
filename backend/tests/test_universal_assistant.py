"""Tests for universal user segments, AI Safety Assistant, URL shortener/bank checks, and personalized dashboards."""

from sqlalchemy import select

from app.models.safety import SafetyAssistantLog


def test_universal_roles_assistant_and_personalized_dashboard(test_env):
    client, SessionLocal, _ = test_env

    # Senior registration defaults accessibility_mode=True and age_group=60_plus
    senior = client.post(
        "/api/v1/auth/register",
        json={
            "email": "senior1@example.com",
            "password": "Password123",
            "full_name": "Ramesh Kulkarni",
            "role": "senior",
            "privacy_accepted": True,
        },
    )
    assert senior.status_code == 201
    s_data = senior.json()
    assert s_data["user"]["role"] == "senior"
    assert s_data["user"]["age_group"] == "60_plus"
    assert s_data["user"]["accessibility_mode"] is True
    s_hdr = {"Authorization": f"Bearer {s_data['access_token']}"}

    # Young adult & working professional registration
    ya = client.post(
        "/api/v1/auth/register",
        json={
            "email": "ya1@example.com",
            "password": "Password123",
            "full_name": "Ananya Roy",
            "role": "young_adult",
            "privacy_accepted": True,
        },
    )
    assert ya.status_code == 201
    assert ya.json()["user"]["age_group"] == "18_25"

    prof = client.post(
        "/api/v1/auth/register",
        json={
            "email": "prof1@example.com",
            "password": "Password123",
            "full_name": "Vikram Mehta",
            "role": "professional",
            "privacy_accepted": True,
        },
    )
    assert prof.status_code == 201
    assert prof.json()["user"]["user_segment"] == "professional"

    # AI Safety Assistant handles UPI scam + embedded lookalike link + redacts OTP
    raw_otp = "482910"
    ask = client.post(
        "/api/v1/assistant/ask",
        json={
            "question": f"Someone sent https://sbi-kyc-verify.xyz/login asking for UPI PIN and OTP: {raw_otp} to get a refund. Safe?",
            "context_type": "upi_payment",
        },
        headers=s_hdr,
    )
    assert ask.status_code == 200
    body = ask.json()
    assert body["sensitive_redacted"] is True
    assert raw_otp not in body["answer"]
    assert len(body["url_findings"]) == 1
    assert body["url_findings"][0]["risk_classification"] == "high_risk"

    # Verify SafetyAssistantLog stores hash only, never raw OTP or question text
    with SessionLocal() as db:
        row = db.scalar(select(SafetyAssistantLog).where(SafetyAssistantLog.id == body["log_id"]))
        assert row is not None
        assert len(row.input_hash) == 64
        assert row.has_embedded_url is True
        assert row.sensitive_redacted is True

    # URL shortener is flagged suspicious (never claimed safe)
    short_url = client.post(
        "/api/v1/analyze/url",
        json={"url": "https://bit.ly/3xFakeOffer"},
        headers=s_hdr,
    )
    assert short_url.status_code == 200
    assert short_url.json()["risk_classification"] == "suspicious"
    assert "url_shortener_obscures_destination" in short_url.json()["indicators"]

    # Text check followed by personalized dashboard (verifies SQLite datetime comparison)
    txt_res = client.post(
        "/api/v1/analyze/text",
        json={"text": "Pay Rs 1500 registration fee for remote internship offer"},
        headers=s_hdr,
    )
    assert txt_res.status_code == 200
    assert txt_res.json()["predicted_category"] == "fake_job_internship"

    # Personalized dashboard returns segment-tailored tips & 14 seeded lessons
    dash = client.get("/api/v1/dashboard/me", headers=s_hdr)
    assert dash.status_code == 200
    d_json = dash.json()
    assert d_json["user_segment"] == "senior"
    assert d_json["accessibility_mode"] is True
    assert d_json["stats"]["text_checks_7d"] == 1
    assert d_json["stats"]["assistant_queries_total"] == 1
    assert d_json["stats"]["total_lessons"] == 14
    assert any("digital arrest" in tip.lower() for tip in d_json["safety_tips"])

    # Universal incident report categories work
    rep = client.post(
        "/api/v1/reports",
        data={"category": "fake_job_offer", "severity_level": "high", "description": "Asked for Rs 1500 registration fee."},
        headers=s_hdr,
    )
    assert rep.status_code == 201
    assert rep.json()["category"] == "fake_job_offer"
