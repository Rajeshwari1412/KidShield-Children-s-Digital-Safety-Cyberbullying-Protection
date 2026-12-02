"""Authentication, RBAC, session rotation, password reset, and account lifecycle tests."""


def test_register_login_refresh_logout_and_reset(test_env):
    client, _session_maker, _app = test_env

    # Cannot register directly as admin
    bad_reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "sneaky@example.com",
            "password": "Password123",
            "full_name": "Sneaky Admin",
            "role": "admin",
            "privacy_accepted": True,
        },
    )
    assert bad_reg.status_code == 422

    # Weak password rejected
    weak = client.post(
        "/api/v1/auth/register",
        json={
            "email": "kid@example.com",
            "password": "short",
            "full_name": "Riya Patel",
            "role": "child",
            "age_group": "11_13",
            "privacy_accepted": True,
        },
    )
    assert weak.status_code == 400

    # Valid child registration
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "kid@example.com",
            "password": "SafePassword123",
            "full_name": "Riya Patel",
            "role": "child",
            "age_group": "11_13",
            "display_alias": "RiyaStar",
            "school_code": "GREENVALLEY01",
            "privacy_accepted": True,
        },
    )
    assert reg.status_code == 201
    tokens = reg.json()
    assert tokens["user"]["role"] == "child"
    assert tokens["user"]["display_alias"] == "RiyaStar"

    # Refresh rotates token
    refreshed = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refreshed.status_code == 200
    new_tokens = refreshed.json()
    assert new_tokens["refresh_token"] != tokens["refresh_token"]

    # Old refresh token cannot be reused
    reused = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert reused.status_code == 401

    # Logout revokes current refresh token
    out = client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {new_tokens['access_token']}"},
        json={"refresh_token": new_tokens["refresh_token"]},
    )
    assert out.status_code == 200
    after_logout = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": new_tokens["refresh_token"]},
    )
    assert after_logout.status_code == 401

    # Password reset flow
    req_reset = client.post("/api/v1/auth/password-reset/request", json={"email": "kid@example.com"})
    assert req_reset.status_code == 200
    reset_token = req_reset.json()["reset_token_preview"]

    confirm = client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": reset_token, "new_password": "NewSafePassword456"},
    )
    assert confirm.status_code == 200

    login_new = client.post(
        "/api/v1/auth/login",
        json={"email": "kid@example.com", "password": "NewSafePassword456"},
    )
    assert login_new.status_code == 200

    # Account deletion anonymizes PII
    del_res = client.delete(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {login_new.json()['access_token']}"},
    )
    assert del_res.status_code == 200
    login_after_del = client.post(
        "/api/v1/auth/login",
        json={"email": "kid@example.com", "password": "NewSafePassword456"},
    )
    assert login_after_del.status_code == 401
