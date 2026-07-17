from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response

from app.models import Grade, GradeUpdate
from app.repositories import GradeRepository
from app.security import CurrentUser


router = APIRouter(prefix="/grades", tags=["grades"])


def get_grade_repository() -> GradeRepository:
    return GradeRepository()


@router.get("", response_model=list[Grade])
def get_grades(
    repository: Annotated[GradeRepository, Depends(get_grade_repository)],
) -> list[Grade]:
    return repository.get_all_grades()


@router.get("/{grade_id}", response_model=Grade)
def get_grade(
    grade_id: int,
    repository: Annotated[GradeRepository, Depends(get_grade_repository)],
) -> Grade:
    grade = repository.find_by_id(grade_id)
    if grade is None:
        raise HTTPException(status_code=404, detail="Resource not found")
    return grade


@router.post("/", response_model=Grade, status_code=201)
def post_grade(
    grade: Grade,
    current_user: CurrentUser,
    repository: Annotated[GradeRepository, Depends(get_grade_repository)],
) -> Grade:
    return repository.save_grade(grade)


@router.put("/{grade_id}", status_code=204)
def put_grade(
    grade_id: int,
    grade: GradeUpdate,
    current_user: CurrentUser,
    repository: Annotated[GradeRepository, Depends(get_grade_repository)],
) -> Response:
    repository.save_grade(
        Grade(
            id=grade_id,
            authorId=grade.authorId,
            courseId=grade.courseId,
            grade=grade.grade,
        )
    )
    return Response(status_code=204)


@router.delete("/{grade_id}", status_code=204)
def delete_grade(
    grade_id: int,
    current_user: CurrentUser,
    repository: Annotated[GradeRepository, Depends(get_grade_repository)],
) -> Response:
    grade = repository.find_by_id(grade_id)
    if grade is None:
        raise HTTPException(status_code=404, detail="Resource not found")
    repository.delete_grade(grade)
    return Response(status_code=204)
