from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.core.security import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        raise unauthorized

    try:
        payload = decode_access_token(credentials.credentials)
        admin_id = int(payload.get("sub", ""))
        token_version = payload.get("ver")

        if not isinstance(token_version, int):
            raise unauthorized

    except (InvalidTokenError, ValueError, TypeError):
        raise unauthorized

    admin = db.scalar(
        select(User).where(User.id == admin_id)
    )

    if (
        admin is None
        or not admin.is_active
        or admin.token_version != token_version
    ):
        raise unauthorized

    return admin
