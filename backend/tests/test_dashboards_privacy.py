"""Learning modules, dashboards, analytics, privacy export, and admin governance tests."""


def test_learning_quiz_dashboards_and_admin(test_env):
    client, _, _ = test_env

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
    c_hdr = {"Authorization": f"Bearer {child['access_token']}"}

    modules = client.get("/api/v1/learning/modules", headers=c_hdr).json()
    assert len(modules) == 8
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

    # Admin overview & audit logs
    admin_login = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@kidshield.local", "password": "AdminPass123"},
    ).json()
    a_hdr = {"Authorization": f"Bearer {admin_login['access_token']}"}

    overview = client.get("/api/v1/admin/overview", headers=a_hdr)
    assert overview.status_code == 200
    assert overview.json()["system_health"] == "healthy"
    assert overview.json()["active_model"]["metrics"]["f1_macro"] > 0

    logs = client.get("/api/v1/admin/audit-logs", headers=a_hdr)
    assert logs.status_code == 200
    assert len(logs.json()) >= 1
