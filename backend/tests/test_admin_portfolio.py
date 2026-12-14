def profile_payload():
    return {
        "full_name": "Test Portfolio Admin",
        "professional_title": "Software Engineer",
        "tagline": "Building useful software.",
        "bio": "A software engineering portfolio profile.",
        "location": "Kathmandu, Nepal",
        "email": "portfolio@example.com",
        "phone": "9800000000",
        "github_url": "https://github.com/example",
        "linkedin_url": "https://linkedin.com/in/example",
        "website_url": "https://example.com",
        "is_available": True,
        "is_published": True,
    }


def education_payload():
    return {
        "institution": "Example University",
        "degree": "Bachelor's Degree",
        "field_of_study": "Software Engineering",
        "location": "Kathmandu, Nepal",
        "start_date": "2023-01-01",
        "end_date": None,
        "is_current": True,
        "grade": "In Progress",
        "description": "Software engineering studies.",
        "display_order": 1,
        "is_published": True,
    }


def experience_payload():
    return {
        "organization": "Example Organization",
        "position": "Software Developer",
        "employment_type": "Internship",
        "location": "Kathmandu, Nepal",
        "start_date": "2025-01-01",
        "end_date": None,
        "is_current": True,
        "description": "Worked on software development.",
        "display_order": 1,
        "is_published": True,
    }


# -------------------------
# Authentication
# -------------------------

def test_admin_profile_requires_authentication(client):
    response = client.get("/api/admin/portfolio/profile")
    assert response.status_code == 401


def test_admin_education_requires_authentication(client):
    response = client.get("/api/admin/portfolio/education")
    assert response.status_code == 401


def test_admin_experience_requires_authentication(client):
    response = client.get("/api/admin/portfolio/experience")
    assert response.status_code == 401


# -------------------------
# Profile CRUD
# -------------------------

def test_admin_can_create_profile(client, admin_token):
    response = client.post(
        "/api/admin/portfolio/profile",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=profile_payload(),
    )

    assert response.status_code == 201
    assert response.json()["full_name"] == "Test Portfolio Admin"
    assert response.json()["email"] == "portfolio@example.com"


def test_admin_cannot_create_duplicate_profile(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    first_response = client.post(
        "/api/admin/portfolio/profile",
        headers=headers,
        json=profile_payload(),
    )

    second_response = client.post(
        "/api/admin/portfolio/profile",
        headers=headers,
        json=profile_payload(),
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_admin_can_update_profile(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_response = client.post(
        "/api/admin/portfolio/profile",
        headers=headers,
        json=profile_payload(),
    )

    assert create_response.status_code == 201

    update_response = client.patch(
        "/api/admin/portfolio/profile",
        headers=headers,
        json={
            "professional_title": "Full-Stack Developer",
            "location": "Pokhara, Nepal",
        },
    )

    assert update_response.status_code == 200
    assert update_response.json()["professional_title"] == "Full-Stack Developer"
    assert update_response.json()["location"] == "Pokhara, Nepal"
    assert update_response.json()["full_name"] == "Test Portfolio Admin"


def test_admin_cannot_set_required_profile_field_to_null(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    client.post(
        "/api/admin/portfolio/profile",
        headers=headers,
        json=profile_payload(),
    )

    response = client.patch(
        "/api/admin/portfolio/profile",
        headers=headers,
        json={"full_name": None},
    )

    assert response.status_code == 422


def test_admin_can_delete_profile(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    client.post(
        "/api/admin/portfolio/profile",
        headers=headers,
        json=profile_payload(),
    )

    response = client.delete(
        "/api/admin/portfolio/profile",
        headers=headers,
    )

    assert response.status_code == 204

    get_response = client.get(
        "/api/admin/portfolio/profile",
        headers=headers,
    )

    assert get_response.status_code == 404


# -------------------------
# Education CRUD
# -------------------------

def test_admin_can_create_education(client, admin_token):
    response = client.post(
        "/api/admin/portfolio/education",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=education_payload(),
    )

    assert response.status_code == 201
    assert response.json()["institution"] == "Example University"
    assert response.json()["is_current"] is True


def test_admin_can_update_education(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_response = client.post(
        "/api/admin/portfolio/education",
        headers=headers,
        json=education_payload(),
    )

    record_id = create_response.json()["id"]

    response = client.patch(
        f"/api/admin/portfolio/education/{record_id}",
        headers=headers,
        json={
            "institution": "Updated University",
            "is_published": False,
        },
    )

    assert response.status_code == 200
    assert response.json()["institution"] == "Updated University"
    assert response.json()["is_published"] is False


def test_admin_cannot_create_education_with_invalid_dates(client, admin_token):
    payload = education_payload()
    payload["is_current"] = False
    payload["end_date"] = "2022-01-01"

    response = client.post(
        "/api/admin/portfolio/education",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )

    assert response.status_code == 422


def test_admin_cannot_update_education_with_invalid_dates(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_response = client.post(
        "/api/admin/portfolio/education",
        headers=headers,
        json=education_payload(),
    )

    record_id = create_response.json()["id"]

    response = client.patch(
        f"/api/admin/portfolio/education/{record_id}",
        headers=headers,
        json={
            "is_current": False,
            "end_date": "2022-01-01",
        },
    )

    assert response.status_code == 422


def test_admin_can_delete_education(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_response = client.post(
        "/api/admin/portfolio/education",
        headers=headers,
        json=education_payload(),
    )

    record_id = create_response.json()["id"]

    response = client.delete(
        f"/api/admin/portfolio/education/{record_id}",
        headers=headers,
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/admin/portfolio/education/{record_id}",
        headers=headers,
    )

    assert get_response.status_code == 404


# -------------------------
# Experience CRUD
# -------------------------

def test_admin_can_create_experience(client, admin_token):
    response = client.post(
        "/api/admin/portfolio/experience",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=experience_payload(),
    )

    assert response.status_code == 201
    assert response.json()["organization"] == "Example Organization"
    assert response.json()["is_current"] is True


def test_admin_can_update_experience(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_response = client.post(
        "/api/admin/portfolio/experience",
        headers=headers,
        json=experience_payload(),
    )

    record_id = create_response.json()["id"]

    response = client.patch(
        f"/api/admin/portfolio/experience/{record_id}",
        headers=headers,
        json={
            "position": "Backend Developer",
            "employment_type": "Full-time",
        },
    )

    assert response.status_code == 200
    assert response.json()["position"] == "Backend Developer"
    assert response.json()["employment_type"] == "Full-time"


def test_admin_cannot_create_experience_with_invalid_dates(client, admin_token):
    payload = experience_payload()
    payload["is_current"] = False
    payload["end_date"] = "2024-01-01"

    response = client.post(
        "/api/admin/portfolio/experience",
        headers={"Authorization": f"Bearer {admin_token}"},
        json=payload,
    )

    assert response.status_code == 422


def test_admin_can_delete_experience(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_response = client.post(
        "/api/admin/portfolio/experience",
        headers=headers,
        json=experience_payload(),
    )

    record_id = create_response.json()["id"]

    response = client.delete(
        f"/api/admin/portfolio/experience/{record_id}",
        headers=headers,
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/admin/portfolio/experience/{record_id}",
        headers=headers,
    )

    assert get_response.status_code == 404
