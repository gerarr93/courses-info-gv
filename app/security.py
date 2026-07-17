from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Annotated

import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt

from app.models import UserPublic
from app.repositories import UserRepository


# ---------------------------------------------------------------------------
# Configuration (override via environment variables in production)
# ---------------------------------------------------------------------------

SECRET_KEY = os.getenv(
    "COURSE_INFO_SECRET_KEY",
    "CHANGE_ME_super_secret_dev_key_do_not_use_in_prod",
)
ALGORITHM = os.getenv("COURSE_INFO_JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("COURSE_INFO_ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)

# tokenUrl points Swagger UI's "Authorize" button to the login endpoint.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


# ---------------------------------------------------------------------------
# Password hashing (bcrypt used directly to avoid passlib/bcrypt issues)
# ---------------------------------------------------------------------------


def hash_password(plain_password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"), hashed_password.encode("utf-8")
        )
    except ValueError:
        return False


# ---------------------------------------------------------------------------
# JWT helpers
# ---------------------------------------------------------------------------


def create_access_token(
    subject: str, expires_delta: timedelta | None = None
) -> str:
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode = {"sub": subject, "exp": expire}
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


# ---------------------------------------------------------------------------
# Authentication use cases
# ---------------------------------------------------------------------------


def authenticate_user(username: str, password: str) -> UserPublic | None:
    row = UserRepository().find_by_username(username)
    if row is None:
        return None
    if not verify_password(password, row["hashed_password"]):
        return None
    return UserPublic(id=row["id"], username=row["username"], full_name=row["full_name"])


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
) -> UserPublic:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    row = UserRepository().find_by_username(username)
    if row is None:
        raise credentials_exception
    return UserPublic(id=row["id"], username=row["username"], full_name=row["full_name"])


# Reusable dependency type: put on any endpoint to require a valid JWT.
CurrentUser = Annotated[UserPublic, Depends(get_current_user)]
