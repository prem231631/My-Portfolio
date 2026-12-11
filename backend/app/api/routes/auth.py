
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.config import settings
from app.core.limiter import limiter
from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import AdminLogin, AdminResponse, TokenResponse


router = APIRouter()


@router.post("/login", response_model=TokenResponse)
@limiter.limit("5/minute")
def login(
    request: Request,
    credentials: AdminLogin,
    db: Session = Depends(get_db),
):
    admin = db.scalar(
        select(User).where(
            User.email == credentials.email.lower()
        )
    )

    if (
        admin is None
        or not verify_password(
            credentials.password,
            admin.password_hash,
        )
        or not admin.is_active
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    admin.last_login_at = datetime.now(timezone.utc)

    access_token = create_access_token(
        subject=str(admin.id),
        token_version=admin.token_version,
    )

    db.commit()
    db.refresh(admin)

    return TokenResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        admin=AdminResponse.model_validate(admin),
    )


@router.get("/me", response_model=AdminResponse)
def get_admin_profile(
    current_admin: User = Depends(get_current_admin),
):
    return current_admin


@router.post("/logout")
def logout(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    current_admin.token_version += 1
    db.commit()

    return {
        "message": "Successfully logged out."
    }
