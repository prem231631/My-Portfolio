from datetime import date

from app.models import (
    Certification,
    Education,
    Experience,
    Profile,
    Project,
    ProjectTechnology,
    Resume,
    Skill,
    SkillCategory,
)


def test_get_public_profile(client, db):
    profile = Profile(
        full_name="Test Developer",
        professional_title="Software Engineer",
        bio="A test portfolio profile.",
        email="developer@example.com",
        is_published=True,
    )

    db.add(profile)
    db.flush()

    response = client.get("/api/portfolio/profile")

    assert response.status_code == 200
    assert response.json()["full_name"] == "Test Developer"


def test_unpublished_profile_not_returned(client, db):
    db.add(
        Profile(
            full_name="Hidden Developer",
            professional_title="Software Engineer",
            bio="Unpublished profile.",
            email="hidden@example.com",
            is_published=False,
        )
    )
    db.flush()

    response = client.get("/api/portfolio/profile")

    assert response.status_code == 404


def test_get_public_education(client, db):
    db.add_all([
        Education(
            institution="Test University",
            degree="Bachelor",
            start_date=date(2023, 1, 1),
            is_published=True,
        ),
        Education(
            institution="Hidden University",
            degree="Master",
            start_date=date(2024, 1, 1),
            is_published=False,
        ),
    ])
    db.flush()

    response = client.get("/api/portfolio/education")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["institution"] == "Test University"


def test_get_public_experience(client, db):
    db.add_all([
        Experience(
            organization="Test Company",
            position="Developer",
            start_date=date(2024, 1, 1),
            is_published=True,
        ),
        Experience(
            organization="Hidden Company",
            position="Intern",
            start_date=date(2023, 1, 1),
            is_published=False,
        ),
    ])
    db.flush()

    response = client.get("/api/portfolio/experience")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["organization"] == "Test Company"


def test_get_public_skills_with_categories(client, db):
    category = SkillCategory(
        name="Programming",
        slug="programming",
        is_published=True,
    )

    hidden_category = SkillCategory(
        name="Hidden Category",
        slug="hidden-category",
        is_published=False,
    )

    db.add_all([category, hidden_category])
    db.flush()

    db.add_all([
        Skill(
            category_id=category.id,
            name="Python",
            is_published=True,
        ),
        Skill(
            category_id=category.id,
            name="Hidden Skill",
            is_published=False,
        ),
        Skill(
            category_id=hidden_category.id,
            name="Hidden Category Skill",
            is_published=True,
        ),
    ])
    db.flush()

    response = client.get("/api/portfolio/skills")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["name"] == "Programming"
    assert len(data[0]["skills"]) == 1
    assert data[0]["skills"][0]["name"] == "Python"


def test_get_public_projects_with_technologies(client, db):
    project = Project(
        title="Test Project",
        slug="test-project",
        short_description="A test project.",
        description="Detailed project description.",
        is_published=True,
        is_featured=True,
    )

    db.add(project)
    db.flush()

    db.add(
        ProjectTechnology(
            project_id=project.id,
            name="FastAPI",
        )
    )
    db.flush()

    response = client.get("/api/portfolio/projects")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "Test Project"
    assert data[0]["technologies"][0]["name"] == "FastAPI"


def test_featured_projects_filter(client, db):
    db.add_all([
        Project(
            title="Featured Project",
            slug="featured-project",
            short_description="Featured project.",
            description="Featured description.",
            is_featured=True,
            is_published=True,
        ),
        Project(
            title="Regular Project",
            slug="regular-project",
            short_description="Regular project.",
            description="Regular description.",
            is_featured=False,
            is_published=True,
        ),
    ])
    db.flush()

    response = client.get(
        "/api/portfolio/projects?featured=true"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["slug"] == "featured-project"


def test_unpublished_projects_not_returned(client, db):
    db.add(
        Project(
            title="Hidden Project",
            slug="hidden-project",
            short_description="Hidden project.",
            description="Hidden description.",
            is_published=False,
        )
    )
    db.flush()

    response = client.get("/api/portfolio/projects")

    assert response.status_code == 200
    assert response.json() == []


def test_get_project_by_slug(client, db):
    db.add(
        Project(
            title="TaskForge",
            slug="taskforge",
            short_description="A task management application.",
            description="A detailed task management application.",
            is_published=True,
        )
    )
    db.flush()

    response = client.get("/api/portfolio/projects/taskforge")

    assert response.status_code == 200
    assert response.json()["title"] == "TaskForge"


def test_unpublished_project_slug_returns_404(client, db):
    db.add(
        Project(
            title="Hidden Project",
            slug="hidden-project",
            short_description="Hidden project.",
            description="Hidden description.",
            is_published=False,
        )
    )
    db.flush()

    response = client.get(
        "/api/portfolio/projects/hidden-project"
    )

    assert response.status_code == 404


def test_nonexistent_project_slug_returns_404(client):
    response = client.get(
        "/api/portfolio/projects/does-not-exist"
    )

    assert response.status_code == 404


def test_get_public_certifications(client, db):
    db.add_all([
        Certification(
            title="AWS Cloud Foundations",
            issuer="Amazon Web Services",
            issue_date=date(2025, 1, 1),
            is_published=True,
        ),
        Certification(
            title="Hidden Certification",
            issuer="Test Issuer",
            is_published=False,
        ),
    ])
    db.flush()

    response = client.get("/api/portfolio/certifications")

    assert response.status_code == 200

    data = response.json()

    assert len(data) == 1
    assert data[0]["title"] == "AWS Cloud Foundations"


def test_get_active_resume(client, db):
    db.add(
        Resume(
            title="Curriculum Vitae",
            file_url="https://example.com/resume.pdf",
            original_filename="resume.pdf",
            mime_type="application/pdf",
            file_size=1024,
            is_active=True,
        )
    )
    db.flush()

    response = client.get("/api/portfolio/resume")

    assert response.status_code == 200
    assert response.json()["original_filename"] == "resume.pdf"
    assert response.json()["mime_type"] == "application/pdf"


def test_inactive_resume_not_returned(client, db):
    db.add(
        Resume(
            title="Old CV",
            file_url="https://example.com/old-resume.pdf",
            original_filename="old-resume.pdf",
            mime_type="application/pdf",
            file_size=1024,
            is_active=False,
        )
    )
    db.flush()

    response = client.get("/api/portfolio/resume")

    assert response.status_code == 404
