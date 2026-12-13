
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.db.session import get_db
from app.models import (
    Certification,
    Education,
    Experience,
    Profile,
    Project,
    Resume,
    Skill,
    SkillCategory,
)
from app.schemas.portfolio import (
    CertificationResponse,
    EducationResponse,
    ExperienceResponse,
    ProfileResponse,
    ProjectResponse,
    ResumeResponse,
    SkillCategoryResponse,
)


router = APIRouter()


@router.get("/profile", response_model=ProfileResponse)
def get_public_profile(
    db: Session = Depends(get_db),
):
    profile = db.scalar(
        select(Profile)
        .where(Profile.is_published.is_(True))
        .order_by(Profile.id.asc())
        .limit(1)
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found.",
        )

    return profile


@router.get("/education", response_model=list[EducationResponse])
def get_public_education(
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Education)
        .where(Education.is_published.is_(True))
        .order_by(
            Education.display_order.asc(),
            Education.start_date.desc(),
        )
    ).all()


@router.get("/experience", response_model=list[ExperienceResponse])
def get_public_experience(
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Experience)
        .where(Experience.is_published.is_(True))
        .order_by(
            Experience.display_order.asc(),
            Experience.start_date.desc(),
        )
    ).all()


@router.get("/skills", response_model=list[SkillCategoryResponse])
def get_public_skills(
    db: Session = Depends(get_db),
):
    categories = db.scalars(
        select(SkillCategory)
        .where(SkillCategory.is_published.is_(True))
        .options(
            selectinload(
                SkillCategory.skills.and_(
                    Skill.is_published.is_(True)
                )
            )
        )
        .order_by(
            SkillCategory.display_order.asc(),
            SkillCategory.name.asc(),
        )
    ).all()

    for category in categories:
        category.skills.sort(
            key=lambda skill: (
                skill.display_order,
                skill.name.lower(),
            )
        )

    return categories


@router.get("/projects", response_model=list[ProjectResponse])
def get_public_projects(
    featured: bool | None = None,
    db: Session = Depends(get_db),
):
    query = (
        select(Project)
        .where(Project.is_published.is_(True))
        .options(selectinload(Project.technologies))
    )

    if featured is not None:
        query = query.where(Project.is_featured.is_(featured))

    projects = db.scalars(
        query.order_by(
            Project.display_order.asc(),
            Project.created_at.desc(),
        )
    ).all()

    for project in projects:
        project.technologies.sort(
            key=lambda technology: (
                technology.display_order,
                technology.name.lower(),
            )
        )

    return projects


@router.get("/projects/{slug}", response_model=ProjectResponse)
def get_public_project(
    slug: str,
    db: Session = Depends(get_db),
):
    project = db.scalar(
        select(Project)
        .where(
            Project.slug == slug,
            Project.is_published.is_(True),
        )
        .options(selectinload(Project.technologies))
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found.",
        )

    project.technologies.sort(
        key=lambda technology: (
            technology.display_order,
            technology.name.lower(),
        )
    )

    return project


@router.get(
    "/certifications",
    response_model=list[CertificationResponse],
)
def get_public_certifications(
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Certification)
        .where(Certification.is_published.is_(True))
        .order_by(
            Certification.display_order.asc(),
            Certification.issue_date.desc().nullslast(),
        )
    ).all()


@router.get("/resume", response_model=ResumeResponse)
def get_public_resume(
    db: Session = Depends(get_db),
):
    resume = db.scalar(
        select(Resume)
        .where(Resume.is_active.is_(True))
        .order_by(Resume.updated_at.desc())
        .limit(1)
    )

    if resume is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found.",
        )

    return resume
