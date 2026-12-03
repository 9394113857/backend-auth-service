# =====================================================
# 🟦 AUTH SERVICE – INTEGRATION TESTS (PYTEST)
# =====================================================


# --------------------------------------------
# REGISTER SUCCESS
# --------------------------------------------
def test_register_user(client):
    res = client.post("/api/v1/auth/angularUser/register", json={
        "email": "user@test.com",
        "password": "12345",
        "role": "user"
    })

    assert res.status_code == 201


# --------------------------------------------
# DUPLICATE EMAIL TEST
# --------------------------------------------
def test_duplicate_register(client):
    payload = {
        "email": "dup@test.com",
        "password": "12345",
        "role": "user"
    }

    client.post("/api/v1/auth/angularUser/register", json=payload)
    res = client.post("/api/v1/auth/angularUser/register", json=payload)

    assert res.status_code == 400


# --------------------------------------------
# LOGIN SUCCESS
# --------------------------------------------
def test_login_user(client):
    client.post("/api/v1/auth/angularUser/register", json={
        "email": "login@test.com",
        "password": "12345",
        "role": "user"
    })

    res = client.post("/api/v1/auth/angularUser/login", json={
        "email": "login@test.com",
        "password": "12345"
    })

    assert res.status_code == 200
    assert "access_token" in res.json


# --------------------------------------------
# INVALID LOGIN
# --------------------------------------------
def test_invalid_login(client):
    res = client.post("/api/v1/auth/angularUser/login", json={
        "email": "wrong@test.com",
        "password": "wrong"
    })

    assert res.status_code == 401


# --------------------------------------------
# PROFILE WITHOUT TOKEN
# --------------------------------------------
def test_profile_requires_auth(client):
    res = client.get("/api/v1/auth/profile")
    assert res.status_code == 401


# --------------------------------------------
# PROFILE WITH TOKEN
# --------------------------------------------
def test_profile_with_token(client):
    client.post("/api/v1/auth/angularUser/register", json={
        "email": "profile@test.com",
        "password": "12345",
        "role": "user"
    })

    login = client.post("/api/v1/auth/angularUser/login", json={
        "email": "profile@test.com",
        "password": "12345"
    })

    token = login.json["access_token"]

    res = client.get(
        "/api/v1/auth/profile",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert res.status_code == 200


# --------------------------------------------
# LOGOUT TEST
# --------------------------------------------
def test_logout(client):
    client.post("/api/v1/auth/angularUser/register", json={
        "email": "logout@test.com",
        "password": "12345",
        "role": "user"
    })

    login = client.post("/api/v1/auth/angularUser/login", json={
        "email": "logout@test.com",
        "password": "12345"
    })

    access_token = login.json["access_token"]
    refresh_token = login.json["refresh_token"]

    res = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token},
        headers={"Authorization": f"Bearer {access_token}"}
    )

    assert res.status_code == 200

    # Logout must revoke both token types, not only clear browser storage.
    profile = client.get(
        "/api/v1/auth/profile",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    assert profile.status_code == 401

    refreshed = client.post(
        "/api/v1/auth/refresh",
        headers={"Authorization": f"Bearer {refresh_token}"}
    )
    assert refreshed.status_code == 401