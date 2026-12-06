"""Tests for safety reporting, attachments, guardian consent alerts, and teacher scoping."""


def _register(client, email, role, full_name, **extra):
    res = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "Password123",
            "full_name": full_name,
            "role": role,
            "privacy_accepted": True,
            **extra,
        },
    )
    assert res.status_code == 201
    return res.json()


def test_guardian_linking_alerts_consent_and_teacher_scoping(test_env):
    client, _SessionLocal, _ = test_env

    child = _register(client, "c1@example.com", "child", "Kabir Sen", age_group="11_13", school_code="GREENVALLEY01")
    parent = _register(client, "p1@example.com", "parent", "Neha Sen")
    teacher_assigned = _register(client, "t1@example.com", "teacher", "Mr. Verma")
    teacher_unassigned = _register(client, "t2@example.com", "teacher", "Ms. Kapoor")
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@kidshield.local", "password": "AdminPass123"},
    ).json()

    c_hdr = {"Authorization": f"Bearer {child['access_token']}"}
    p_hdr = {"Authorization": f"Bearer {parent['access_token']}"}
    t1_hdr = {"Authorization": f"Bearer {teacher_assigned['access_token']}"}
    t2_hdr = {"Authorization": f"Bearer {teacher_unassigned['access_token']}"}
    a_hdr = {"Authorization": f"Bearer {admin_login['access_token']}"}

    # Before verification, parent cannot view child dashboard stats
    dash_before = client.get("/api/v1/parent/dashboard", headers=p_hdr).json()
    assert dash_before["children"] == []

    # Guardian link request & verify
    link_req = client.post("/api/v1/parent/link/request", json={"child_email": "c1@example.com"}, headers=p_hdr)
    assert link_req.status_code == 200
    code = link_req.json()["verification_code_preview"]

    verify = client.post(
        "/api/v1/parent/link/verify",
        json={"child_email": "c1@example.com", "verification_code": code},
        headers=p_hdr,
    )
    assert verify.status_code == 200

    # Child submits report with valid PNG magic bytes
    valid_png = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
    rep = client.post(
        "/api/v1/reports",
        data={"category": "cyberbullying", "severity_level": "high", "description": "Repeated rude chat"},
        files={"attachment": ("evidence.png", valid_png, "image/png")},
        headers=c_hdr,
    )
    assert rep.status_code == 201
    report_data = rep.json()
    assert report_data["reference_number"].startswith("KS-")
    assert report_data["attachment_count"] == 1

    # Parent receives alert
    alerts = client.get("/api/v1/parent/alerts", headers=p_hdr).json()
    assert len(alerts) >= 1
    assert alerts[0]["origin_type"] == "human_reviewed"

    # Unassigned teacher cannot see report or update status
    assert client.get("/api/v1/reports", headers=t2_hdr).json() == []
    unauth_patch = client.patch(
        f"/api/v1/reports/{report_data['id']}/status",
        json={"status": "under_review"},
        headers=t2_hdr,
    )
    assert unauth_patch.status_code == 403

    # Admin assigns teacher_assigned to child's school group
    schools = client.get("/api/v1/admin/schools", headers=a_hdr).json()
    assign = client.post(
        "/api/v1/admin/assignments",
        json={
            "teacher_id": teacher_assigned["user"]["id"],
            "student_id": child["user"]["id"],
            "school_id": schools[0]["id"],
            "group_name": "Grade 6B",
        },
        headers=a_hdr,
    )
    assert assign.status_code == 201

    # Assigned teacher can see and review report
    t1_reports = client.get("/api/v1/reports", headers=t1_hdr).json()
    assert len(t1_reports) == 1
    patched = client.patch(
        f"/api/v1/reports/{report_data['id']}/status",
        json={"status": "under_review", "review_notes": "Spoke with counselor."},
        headers=t1_hdr,
    )
    assert patched.status_code == 200
    assert patched.json()["status"] == "under_review"

    # Revoking alert_sharing consent stops new AI alerts to parent
    revoke = client.put(
        "/api/v1/privacy/consents",
        json={"child_id": child["user"]["id"], "consent_type": "alert_sharing", "granted": False},
        headers=p_hdr,
    )
    assert revoke.status_code == 200

    res_check = client.post(
        "/api/v1/analyze/text",
        json={"text": "You are a stupid idiot loser."},
        headers=c_hdr,
    )
    assert res_check.status_code == 200
    assert res_check.json()["alert_created"] is False

    # Revoking report_evidence_retention hides child's reports from parent dashboard and list
    revoke_rep = client.put(
        "/api/v1/privacy/consents",
        json={
            "child_id": child["user"]["id"],
            "consent_type": "report_evidence_retention",
            "granted": False,
        },
        headers=p_hdr,
    )
    assert revoke_rep.status_code == 200
    assert client.get("/api/v1/reports", headers=p_hdr).json() == []
    assert client.get("/api/v1/parent/dashboard", headers=p_hdr).json()["recent_reports"] == []

    # Account deletion revokes links/assignments (403 for teacher) and deletes uploaded attachment files (404 for admin)
    att_id = report_data["attachments"][0]["id"]
    del_child = client.delete("/api/v1/auth/me", headers=c_hdr)
    assert del_child.status_code == 200
    assert client.get(f"/api/v1/reports/{report_data['id']}/attachments/{att_id}", headers=t1_hdr).status_code == 403
    assert client.get(f"/api/v1/reports/{report_data['id']}/attachments/{att_id}", headers=a_hdr).status_code == 404
    assert client.get("/api/v1/parent/dashboard", headers=p_hdr).json()["children"] == []

    # Teen account can view & approve pending guardian links and manage consents
    teen = _register(client, "teen1@example.com", "teen", "Aarav Teen", age_group="13_17")
    teen_hdr = {"Authorization": f"Bearer {teen['access_token']}"}
    t_req = client.post("/api/v1/parent/link/request", json={"child_email": "teen1@example.com"}, headers=p_hdr)
    assert t_req.status_code == 200
    pending = client.get("/api/v1/privacy/pending-links", headers=teen_hdr).json()
    assert len(pending) == 1
    approved = client.post(f"/api/v1/privacy/pending-links/{pending[0]['id']}/respond?approve=true", headers=teen_hdr)
    assert approved.status_code == 200
    assert approved.json()["status"] == "verified"
    consents = client.get("/api/v1/privacy/consents", headers=teen_hdr).json()
    assert len(consents) >= 2
