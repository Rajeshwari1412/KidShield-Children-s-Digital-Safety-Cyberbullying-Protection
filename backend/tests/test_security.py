"""Security tests: unauthenticated access, IDOR, SQLi strings, fake uploads, and headers."""


def test_security_controls_and_upload_validation(test_env):
    client, _, _ = test_env

    # Unauthenticated endpoints return 401
    for path in ("/api/v1/auth/me", "/api/v1/reports", "/api/v1/parent/dashboard", "/api/v1/admin/overview"):
        assert client.get(path).status_code == 401

    child_a = client.post(
        "/api/v1/auth/register",
        json={
            "email": "a@example.com",
            "password": "Password123",
            "full_name": "Child A",
            "role": "child",
            "age_group": "11_13",
            "privacy_accepted": True,
        },
    ).json()
    child_b = client.post(
        "/api/v1/auth/register",
        json={
            "email": "b@example.com",
            "password": "Password123",
            "full_name": "Child B",
            "role": "child",
            "age_group": "11_13",
            "privacy_accepted": True,
        },
    ).json()
    hdr_a = {"Authorization": f"Bearer {child_a['access_token']}"}
    hdr_b = {"Authorization": f"Bearer {child_b['access_token']}"}

    # Security response headers present and /health reports database connected
    health = client.get("/health")
    assert health.status_code == 200
    assert health.json()["database"] == "connected"
    assert health.headers.get("X-Content-Type-Options") == "nosniff"
    assert health.headers.get("X-Frame-Options") == "DENY"

    # Zero-width-only input returns 400 cleanly instead of 500
    zw_text = client.post("/api/v1/analyze/text", json={"text": "\u200b\u200b"}, headers=hdr_a)
    assert zw_text.status_code == 400
    zw_ask = client.post("/api/v1/assistant/ask", json={"question": "\u200b\u200b"}, headers=hdr_a)
    assert zw_ask.status_code == 400

    # Validation error returns readable string detail
    bad_val = client.post("/api/v1/auth/register", json={"email": "bad"}, headers=hdr_a)
    assert bad_val.status_code == 422
    assert isinstance(bad_val.json()["detail"], str)

    # Malicious file upload rejected (executable or spoofed PNG magic bytes)
    bad_ext = client.post(
        "/api/v1/reports",
        data={"category": "other"},
        files={"attachment": ("payload.exe", b"MZ\x90\x00", "application/octet-stream")},
        headers=hdr_a,
    )
    assert bad_ext.status_code == 400

    spoofed_png = client.post(
        "/api/v1/reports",
        data={"category": "other"},
        files={"attachment": ("fake.png", b"<script>alert(1)</script>", "image/png")},
        headers=hdr_a,
    )
    assert spoofed_png.status_code == 400

    # Child A submits valid report; Child B cannot read or download it
    rep = client.post(
        "/api/v1/reports",
        data={"category": "cyberbullying", "description": "Private incident"},
        files={"attachment": ("note.txt", b"safe evidence text", "text/plain")},
        headers=hdr_a,
    ).json()
    assert client.get("/api/v1/reports", headers=hdr_b).json() == []
    assert client.get(f"/api/v1/reports/{rep['id']}", headers=hdr_a).status_code == 200
    assert client.get(f"/api/v1/reports/{rep['id']}", headers=hdr_b).status_code == 403
    att_id = rep["attachments"][0]["id"]
    dl_b = client.get(f"/api/v1/reports/{rep['id']}/attachments/{att_id}", headers=hdr_b)
    assert dl_b.status_code == 403

    # Child cannot access parent, teacher, or admin routes
    assert client.get("/api/v1/parent/dashboard", headers=hdr_a).status_code == 403
    assert client.get("/api/v1/teacher/dashboard", headers=hdr_a).status_code == 403
    assert client.get("/api/v1/admin/overview", headers=hdr_a).status_code == 403

    # SQL injection attempt in login does not bypass auth
    sqli = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@kidshield.local", "password": "' OR '1'='1"},
    )
    assert sqli.status_code == 401
