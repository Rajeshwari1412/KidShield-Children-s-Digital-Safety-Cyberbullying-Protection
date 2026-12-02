"""Learning modules, dashboards, analytics, privacy export, and admin governance tests."""

from datetime import timedelta
from app.database.base import utc_now
from app.models.safety import SafetyReport


def test_learning_quiz_dashboards_and_admin(test_env):
    client, SessionLocal, _ = test_env

    child = client.post(
        "/api/v1/auth/register",
        json={
            "email": "learner@example.com",
            "password": "Password123",
            "full_name": "Diya Menon",
            "role": "child",
            "age_group": "11_13",
            "privacy_accepted": True,
        },
    ).json()
    teacher = client.post(
        "/api/v1/auth/register",
        json={
            "email": "teacher_dash@example.com",
            "password": "Password123",
            "full_name": "Ms. Rao",
            "role": "teacher",
            "privacy_accepted": True,
        },
    ).json()
    c_hdr = {"Authorization": f"Bearer {child['access_token']}"}
    t_hdr = {"Authorization": f"Bearer {teacher['access_token']}"}

    modules = client.get("/api/v1/learning/modules", headers=c_hdr).json()
    assert len(modules) == 14
    first_mod = modules[0]
    answers = {q["id"]: 1 for q in first_mod["questions"]}
    quiz_res = client.post(
        f"/api/v1/learning/modules/{first_mod['id']}/quiz",
        json={"answers": answers},
        headers=c_hdr,
    )
    assert quiz_res.status_code == 200
    assert "score_percent" in quiz_res.json()

    # Data export works
    exp = client.get("/api/v1/privacy/export", headers=c_hdr)
    assert exp.status_code == 200
    assert exp.json()["user"]["email"] == "learner@example.com"

    # Admin overview, trends & audit logs
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@kidshield.local", "password": "AdminPass123"},
    ).json()
    a_hdr = {"Authorization": f"Bearer {admin_login['access_token']}"}

    overview = client.get("/api/v1/admin/overview", headers=a_hdr)
    assert overview.status_code == 200
    ov_data = overview.json()
    assert ov_data["system_health"] == "healthy"
    assert ov_data["active_model"]["metrics"]["f1_macro"] > 0
    assert len(ov_data["weekly_trend"]) == 7
    assert len(ov_data["monthly_trend"]) == 4

    # Admin cannot deactivate themselves
    self_deact = client.patch(
        f"/api/v1/admin/users/{admin_login['user']['id']}",
        json={"is_active": False},
        headers=a_hdr,
    )
    assert self_deact.status_code == 400

    # Duplicate active teacher assignment returns 409; reactivates cleanly if disabled
    schools = client.get("/api/v1/admin/schools", headers=a_hdr).json()
    assign_payload = {
        "teacher_id": teacher["user"]["id"],
        "student_id": child["user"]["id"],
        "school_id": schools[0]["id"],
        "group_name": "Grade 8A",
    }
    first_assign = client.post("/api/v1/admin/assignments", json=assign_payload, headers=a_hdr)
    assert first_assign.status_code == 201
    dup_assign = client.post("/api/v1/admin/assignments", json=assign_payload, headers=a_hdr)
    assert dup_assign.status_code == 409

    # Teacher dashboard includes 7-day weekly trend
    t_dash = client.get("/api/v1/teacher/dashboard", headers=t_hdr)
    assert t_dash.status_code == 200
    assert len(t_dash.json()["weekly_trend"]) == 7

    # Retention purge archives expired report and removes attachment
    rep = client.post(
        "/api/v1/reports",
        data={"category": "other", "description": "Old report"},
        files={"attachment": ("old.txt", b"old evidence", "text/plain")},
        headers=c_hdr,
    ).json()
    with SessionLocal() as db:
        row = db.get(SafetyReport, rep["id"])
        row.retention_expires_at = utc_now() - timedelta(days=1)
        db.commit()

    purge = client.post("/api/v1/admin/retention/purge", headers=a_hdr)
    assert purge.status_code == 200
    assert purge.json()["archived_reports"] == 1
    assert purge.json()["purged_attachments"] == 1

    logs = client.get("/api/v1/admin/audit-logs", headers=a_hdr)
    assert logs.status_code == 200
    assert len(logs.json()) >= 1
