from __future__ import annotations

import os
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import Response
import yaml

from app.database import init_database
from app.repositories import UserRepository
from app.routers import auth, authors, courses, grades
from app.security import hash_password


DEFAULT_ADMIN_USERNAME = os.getenv("COURSE_INFO_ADMIN_USERNAME", "admin")
DEFAULT_ADMIN_PASSWORD = os.getenv("COURSE_INFO_ADMIN_PASSWORD", "admin123")


def seed_default_admin() -> None:
    """Create a default admin user on first run so the API can be tested
    immediately. Does nothing if any user already exists."""
    users = UserRepository()
    if users.count_users() == 0:
        users.create_user(
            username=DEFAULT_ADMIN_USERNAME,
            hashed_password=hash_password(DEFAULT_ADMIN_PASSWORD),
            full_name="Default Administrator",
        )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_database()
    seed_default_admin()
    yield


app = FastAPI(title="Course Info API", lifespan=lifespan)
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(authors.router)
app.include_router(grades.router)


@app.get("/openapi.yml", include_in_schema=False)
def openapi_yaml() -> Response:
    return Response(
        content=yaml.safe_dump(app.openapi(), sort_keys=False),
        media_type="application/yaml",
    )
