from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models import Skill, SkillCategory
from app.schemas.admin import (
    SkillCategoryCreate,
    SkillCategoryUpdate,
    SkillCreate,
    SkillUpdate,
)
from app.schemas.portfolio import SkillCategoryResponse, SkillResponse


router = APIRouter(
    dependencies=[Depends(get_current_admin)],
)


# -------------------------
# Shared helpers
# -------------------------

def validate_update_values(
    model,
    schema: type[BaseModel],
    changes: dict,
) -> dict:
    """Validate a complete record after applying partial changes."""
    current_values = {
        column.name: getattr(model, column.name)
        for column in model.__table__.columns
    }

    try:
        validated = schema.model_validate({
            **current_values,
            **changes,
        })
    except ValidationError as exc:
        messages = "; ".join(
            error["msg"] for error in exc.errors()
        )
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=messages,
        ) from exc

    return validated.model_dump()


def get_category_or_404(
    db: Session,
    category_id: int,
) -> SkillCategory:
    category = db.scalar(
        select(SkillCategory)
        .where(SkillCategory.id == category_id)
        .options(selectinload(SkillCategory.skills))
    )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill category not found.",
        )

    return category


def get_skill_or_404(
    db: Session,
    skill_id: int,
) -> Skill:
    skill = db.get(Skill, skill_id)

    if skill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill not found.",
        )

    return skill


def ensure_unique_category(
    db: Session,
    name: str,
    slug: str,
    exclude_id: int | None = None,
) -> None:
    query = select(SkillCategory).where(
        (SkillCategory.name == name)
        | (SkillCategory.slug == slug)
    )

    if exclude_id is not None:
        query = query.where(SkillCategory.id != exclude_id)

    if db.scalar(query.limit(1)) is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A skill category with this name or slug already exists.",
        )


def ensure_category_exists(
    db: Session,
    category_id: int,
) -> None:
    if db.get(SkillCategory, category_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Skill category not found.",
        )


def commit_or_conflict(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The operation conflicts with an existing record.",
        ) from exc


# -------------------------
# Skill Categories
# -------------------------

@router.get(
    "/skill-categories",
    response_model=list[SkillCategoryResponse],
)
def list_skill_categories(
    db: Session = Depends(get_db),
):
    categories = db.scalars(
        select(SkillCategory)
        .options(selectinload(SkillCategory.skills))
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


@router.get(
    "/skill-categories/{category_id}",
    response_model=SkillCategoryResponse,
)
def get_skill_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    category = get_category_or_404(db, category_id)

    category.skills.sort(
        key=lambda skill: (
            skill.display_order,
            skill.name.lower(),
        )
    )

    return category


@router.post(
    "/skill-categories",
    response_model=SkillCategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_skill_category(
    payload: SkillCategoryCreate,
    db: Session = Depends(get_db),
):
    values = payload.model_dump()

    ensure_unique_category(
        db,
        name=values["name"],
        slug=values["slug"],
    )

    category = SkillCategory(**values)
    db.add(category)
    commit_or_conflict(db)

    return get_category_or_404(db, category.id)


@router.patch(
    "/skill-categories/{category_id}",
    response_model=SkillCategoryResponse,
)
def update_skill_category(
    category_id: int,
    payload: SkillCategoryUpdate,
    db: Session = Depends(get_db),
):
    category = get_category_or_404(db, category_id)
    changes = payload.model_dump(exclude_unset=True)

    values = validate_update_values(
        category,
        SkillCategoryCreate,
        changes,
    )

    ensure_unique_category(
        db,
        name=values["name"],
        slug=values["slug"],
        exclude_id=category_id,
    )

    for field, value in values.items():
        setattr(category, field, value)

    commit_or_conflict(db)

    return get_category_or_404(db, category_id)


@router.delete(
    "/skill-categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_skill_category(
    category_id: int,
    db: Session = Depends(get_db),
):
    category = get_category_or_404(db, category_id)

    db.delete(category)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


# -------------------------
# Individual Skills
# -------------------------

@router.get(
    "/skills",
    response_model=list[SkillResponse],
)
def list_skills(
    category_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = select(Skill)

    if category_id is not None:
        query = query.where(Skill.category_id == category_id)

    return db.scalars(
        query.order_by(
            Skill.category_id.asc(),
            Skill.display_order.asc(),
            Skill.name.asc(),
        )
    ).all()


@router.get(
    "/skills/{skill_id}",
    response_model=SkillResponse,
)
def get_skill(
    skill_id: int,
    db: Session = Depends(get_db),
):
    return get_skill_or_404(db, skill_id)


@router.post(
    "/skills",
    response_model=SkillResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_skill(
    payload: SkillCreate,
    db: Session = Depends(get_db),
):
    values = payload.model_dump()

    ensure_category_exists(db, values["category_id"])

    skill = Skill(**values)
    db.add(skill)
    db.commit()
    db.refresh(skill)

    return skill


@router.patch(
    "/skills/{skill_id}",
    response_model=SkillResponse,
)
def update_skill(
    skill_id: int,
    payload: SkillUpdate,
    db: Session = Depends(get_db),
):
    skill = get_skill_or_404(db, skill_id)
    changes = payload.model_dump(exclude_unset=True)

    values = validate_update_values(
        skill,
        SkillCreate,
        changes,
    )

    ensure_category_exists(db, values["category_id"])

    for field, value in values.items():
        setattr(skill, field, value)

    db.commit()
    db.refresh(skill)

    return skill


@router.delete(
    "/skills/{skill_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_skill(
    skill_id: int,
    db: Session = Depends(get_db),
):
    skill = get_skill_or_404(db, skill_id)

    db.delete(skill)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
