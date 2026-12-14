from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel, ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.db.session import get_db
from app.models import Education, Experience, Profile
from app.schemas.admin import (
    EducationCreate,
    EducationUpdate,
    ExperienceCreate,
    ExperienceUpdate,
    ProfileCreate,
    ProfileUpdate,
)
from app.schemas.portfolio import (
    EducationResponse,
    ExperienceResponse,
    ProfileResponse,
)


router = APIRouter(
    dependencies=[Depends(get_current_admin)],
)


def validated_update_values(
    model,
    schema: type[BaseModel],
    changes: dict,
) -> dict:
    """Validate the complete record after applying partial changes."""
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

    values = validated.model_dump()

    for field in (
        "github_url",
        "linkedin_url",
        "website_url",
        "profile_image_url",
    ):
        if field in values and values[field] is not None:
            values[field] = str(values[field])

    return values

def create_values(payload: BaseModel) -> dict:
    values = payload.model_dump()

    for field in (
        "github_url",
        "linkedin_url",
        "website_url",
        "profile_image_url",
    ):
        if field in values and values[field] is not None:
            values[field] = str(values[field])

    return values


def get_record_or_404(db: Session, model, record_id: int, label: str):
    record = db.get(model, record_id)

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{label} not found.",
        )

    return record


# -------------------------
# Profile
# -------------------------

@router.get("/profile", response_model=ProfileResponse)
def get_admin_profile(db: Session = Depends(get_db)):
    profile = db.scalar(
        select(Profile).order_by(Profile.id.asc()).limit(1)
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found.",
        )

    return profile


@router.post(
    "/profile",
    response_model=ProfileResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_profile(
    payload: ProfileCreate,
    db: Session = Depends(get_db),
):
    existing = db.scalar(select(Profile).limit(1))

    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A profile already exists. Update the existing profile.",
        )

    profile = Profile(**create_values(payload))

    db.add(profile)
    db.commit()
    db.refresh(profile)

    return profile


@router.patch("/profile", response_model=ProfileResponse)
def update_profile(
    payload: ProfileUpdate,
    db: Session = Depends(get_db),
):
    profile = db.scalar(
        select(Profile).order_by(Profile.id.asc()).limit(1)
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found.",
        )

    changes = payload.model_dump(exclude_unset=True)
    values = validated_update_values(
        profile,
        ProfileCreate,
        changes,
    )

    for field, value in values.items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return profile


@router.delete("/profile", status_code=status.HTTP_204_NO_CONTENT)
def delete_profile(db: Session = Depends(get_db)):
    profile = db.scalar(
        select(Profile).order_by(Profile.id.asc()).limit(1)
    )

    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found.",
        )

    db.delete(profile)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


# -------------------------
# Education
# -------------------------

@router.get("/education", response_model=list[EducationResponse])
def list_education(db: Session = Depends(get_db)):
    return db.scalars(
        select(Education).order_by(
            Education.display_order.asc(),
            Education.start_date.desc(),
        )
    ).all()


@router.get("/education/{record_id}", response_model=EducationResponse)
def get_education(
    record_id: int,
    db: Session = Depends(get_db),
):
    return get_record_or_404(db, Education, record_id, "Education")


@router.post(
    "/education",
    response_model=EducationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_education(
    payload: EducationCreate,
    db: Session = Depends(get_db),
):
    education = Education(**payload.model_dump())

    db.add(education)
    db.commit()
    db.refresh(education)

    return education


@router.patch("/education/{record_id}", response_model=EducationResponse)
def update_education(
    record_id: int,
    payload: EducationUpdate,
    db: Session = Depends(get_db),
):
    education = get_record_or_404(
        db, Education, record_id, "Education"
    )

    values = validated_update_values(
        education,
        EducationCreate,
        payload.model_dump(exclude_unset=True),
    )

    for field, value in values.items():
        setattr(education, field, value)

    db.commit()
    db.refresh(education)

    return education


@router.delete(
    "/education/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_education(
    record_id: int,
    db: Session = Depends(get_db),
):
    education = get_record_or_404(
        db, Education, record_id, "Education"
    )

    db.delete(education)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


# -------------------------
# Experience
# -------------------------

@router.get("/experience", response_model=list[ExperienceResponse])
def list_experience(db: Session = Depends(get_db)):
    return db.scalars(
        select(Experience).order_by(
            Experience.display_order.asc(),
            Experience.start_date.desc(),
        )
    ).all()


@router.get("/experience/{record_id}", response_model=ExperienceResponse)
def get_experience(
    record_id: int,
    db: Session = Depends(get_db),
):
    return get_record_or_404(db, Experience, record_id, "Experience")


@router.post(
    "/experience",
    response_model=ExperienceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_experience(
    payload: ExperienceCreate,
    db: Session = Depends(get_db),
):
    experience = Experience(**payload.model_dump())

    db.add(experience)
    db.commit()
    db.refresh(experience)

    return experience


@router.patch("/experience/{record_id}", response_model=ExperienceResponse)
def update_experience(
    record_id: int,
    payload: ExperienceUpdate,
    db: Session = Depends(get_db),
):
    experience = get_record_or_404(
        db, Experience, record_id, "Experience"
    )

    values = validated_update_values(
        experience,
        ExperienceCreate,
        payload.model_dump(exclude_unset=True),
    )

    for field, value in values.items():
        setattr(experience, field, value)

    db.commit()
    db.refresh(experience)

    return experience


@router.delete(
    "/experience/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_experience(
    record_id: int,
    db: Session = Depends(get_db),
):
    experience = get_record_or_404(
        db, Experience, record_id, "Experience"
    )

    db.delete(experience)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
