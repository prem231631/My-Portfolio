def category_payload():
    return {
        "name": "Backend",
        "slug": "backend",
        "description": "Backend development technologies.",
        "display_order": 1,
        "is_published": True,
    }


def skill_payload(category_id):
    return {
        "category_id": category_id,
        "name": "FastAPI",
        "proficiency": "Advanced",
        "display_order": 1,
        "is_published": True,
    }


def create_category(client, headers, payload=None):
    response = client.post(
        "/api/admin/portfolio/skill-categories",
        headers=headers,
        json=payload or category_payload(),
    )
    assert response.status_code == 201
    return response.json()


# -------------------------
# Authentication
# -------------------------

def test_admin_skill_categories_require_authentication(client):
    response = client.get(
        "/api/admin/portfolio/skill-categories"
    )
    assert response.status_code == 401


def test_admin_skills_require_authentication(client):
    response = client.get(
        "/api/admin/portfolio/skills"
    )
    assert response.status_code == 401


# -------------------------
# Skill Category CRUD
# -------------------------

def test_admin_can_create_skill_category(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    response = client.post(
        "/api/admin/portfolio/skill-categories",
        headers=headers,
        json=category_payload(),
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Backend"
    assert response.json()["slug"] == "backend"
    assert response.json()["skills"] == []


def test_admin_cannot_create_duplicate_skill_category(
    client,
    admin_token,
):
    headers = {"Authorization": f"Bearer {admin_token}"}

    first = client.post(
        "/api/admin/portfolio/skill-categories",
        headers=headers,
        json=category_payload(),
    )

    second = client.post(
        "/api/admin/portfolio/skill-categories",
        headers=headers,
        json=category_payload(),
    )

    assert first.status_code == 201
    assert second.status_code == 409


def test_admin_can_list_skill_categories(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_category(client, headers)

    response = client.get(
        "/api/admin/portfolio/skill-categories",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Backend"


def test_admin_can_get_skill_category(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    response = client.get(
        f"/api/admin/portfolio/skill-categories/{category['id']}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["id"] == category["id"]


def test_admin_can_update_skill_category(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    response = client.patch(
        f"/api/admin/portfolio/skill-categories/{category['id']}",
        headers=headers,
        json={
            "name": "Backend Development",
            "is_published": False,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Backend Development"
    assert response.json()["is_published"] is False


def test_admin_cannot_update_category_with_duplicate_slug(
    client,
    admin_token,
):
    headers = {"Authorization": f"Bearer {admin_token}"}

    create_category(client, headers)

    second_payload = {
        "name": "Frontend",
        "slug": "frontend",
        "description": None,
        "display_order": 2,
        "is_published": True,
    }
    second = create_category(client, headers, second_payload)

    response = client.patch(
        f"/api/admin/portfolio/skill-categories/{second['id']}",
        headers=headers,
        json={"slug": "backend"},
    )

    assert response.status_code == 409


def test_admin_can_delete_skill_category(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    response = client.delete(
        f"/api/admin/portfolio/skill-categories/{category['id']}",
        headers=headers,
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/admin/portfolio/skill-categories/{category['id']}",
        headers=headers,
    )

    assert get_response.status_code == 404


# -------------------------
# Individual Skill CRUD
# -------------------------

def test_admin_can_create_skill(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    response = client.post(
        "/api/admin/portfolio/skills",
        headers=headers,
        json=skill_payload(category["id"]),
    )

    assert response.status_code == 201
    assert response.json()["name"] == "FastAPI"
    assert response.json()["category_id"] == category["id"]


def test_admin_cannot_create_skill_with_missing_category(
    client,
    admin_token,
):
    headers = {"Authorization": f"Bearer {admin_token}"}

    response = client.post(
        "/api/admin/portfolio/skills",
        headers=headers,
        json=skill_payload(999999),
    )

    assert response.status_code == 404


def test_admin_can_list_and_filter_skills(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    client.post(
        "/api/admin/portfolio/skills",
        headers=headers,
        json=skill_payload(category["id"]),
    )

    response = client.get(
        f"/api/admin/portfolio/skills?category_id={category['id']}",
        headers=headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "FastAPI"


def test_admin_can_get_skill(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    created = client.post(
        "/api/admin/portfolio/skills",
        headers=headers,
        json=skill_payload(category["id"]),
    )

    skill_id = created.json()["id"]

    response = client.get(
        f"/api/admin/portfolio/skills/{skill_id}",
        headers=headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "FastAPI"


def test_admin_can_update_skill(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    created = client.post(
        "/api/admin/portfolio/skills",
        headers=headers,
        json=skill_payload(category["id"]),
    )

    skill_id = created.json()["id"]

    response = client.patch(
        f"/api/admin/portfolio/skills/{skill_id}",
        headers=headers,
        json={
            "name": "Advanced FastAPI",
            "proficiency": "Expert",
            "is_published": False,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Advanced FastAPI"
    assert response.json()["proficiency"] == "Expert"
    assert response.json()["is_published"] is False


def test_admin_can_delete_skill(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    created = client.post(
        "/api/admin/portfolio/skills",
        headers=headers,
        json=skill_payload(category["id"]),
    )

    skill_id = created.json()["id"]

    response = client.delete(
        f"/api/admin/portfolio/skills/{skill_id}",
        headers=headers,
    )

    assert response.status_code == 204

    get_response = client.get(
        f"/api/admin/portfolio/skills/{skill_id}",
        headers=headers,
    )

    assert get_response.status_code == 404


def test_admin_can_delete_category_with_its_skills(
    client,
    admin_token,
):
    headers = {"Authorization": f"Bearer {admin_token}"}
    category = create_category(client, headers)

    created = client.post(
        "/api/admin/portfolio/skills",
        headers=headers,
        json=skill_payload(category["id"]),
    )

    skill_id = created.json()["id"]

    response = client.delete(
        f"/api/admin/portfolio/skill-categories/{category['id']}",
        headers=headers,
    )

    assert response.status_code == 204

    skill_response = client.get(
        f"/api/admin/portfolio/skills/{skill_id}",
        headers=headers,
    )

    assert skill_response.status_code == 404
