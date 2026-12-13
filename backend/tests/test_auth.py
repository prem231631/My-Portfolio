
def test_admin_login_success(client, admin):
    response = client.post(
        "/api/auth/login",
        json={
            "email": admin.email,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 1800
    assert data["admin"]["email"] == admin.email
    assert "access_token" in data


def test_admin_login_invalid_password(client, admin):
    response = client.post(
        "/api/auth/login",
        json={
            "email": admin.email,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401


def test_admin_login_unknown_email(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 401


def test_inactive_admin_cannot_login(client, admin, db):
    admin.is_active = False
    db.flush()

    response = client.post(
        "/api/auth/login",
        json={
            "email": admin.email,
            "password": "TestPassword123!",
        },
    )

    assert response.status_code == 401


def test_get_current_admin(client, admin_token, admin):
    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {admin_token}",
        },
    )

    assert response.status_code == 200
    assert response.json()["email"] == admin.email


def test_get_current_admin_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 403


def test_logout_invalidates_token(client, admin_token):
    headers = {
        "Authorization": f"Bearer {admin_token}",
    }

    logout_response = client.post(
        "/api/auth/logout",
        headers=headers,
    )

    assert logout_response.status_code == 200

    me_response = client.get(
        "/api/auth/me",
        headers=headers,
    )

    assert me_response.status_code == 401
