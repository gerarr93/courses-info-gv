from __future__ import annotations

from fastapi.testclient import TestClient

from tests.test_auth import auth_header


def test_create_grade_requires_authentication(client: TestClient) -> None:
    response = client.post(
        "/grades/",
        json={"authorId": 1, "courseId": "course-1", "grade": 8},
    )
    assert response.status_code == 401


def test_create_and_get_grade(client: TestClient) -> None:
    created = client.post(
        "/grades/",
        json={"authorId": 1, "courseId": "course-1", "grade": 8},
        headers=auth_header(client),
    )
    assert created.status_code == 201, created.text
    grade_id = created.json()["id"]
    assert grade_id is not None

    fetched = client.get(f"/grades/{grade_id}")
    assert fetched.status_code == 200
    body = fetched.json()
    assert body["authorId"] == 1
    assert body["courseId"] == "course-1"
    assert body["grade"] == 8


def test_list_grades_sorted_by_id(client: TestClient) -> None:
    headers = auth_header(client)
    client.post("/grades/", json={"authorId": 1, "courseId": "c1", "grade": 5}, headers=headers)
    client.post("/grades/", json={"authorId": 2, "courseId": "c2", "grade": 7}, headers=headers)

    response = client.get("/grades")
    assert response.status_code == 200
    ids = [g["id"] for g in response.json()]
    assert ids == sorted(ids)


def test_put_grade_overrides_body_id_with_path_id(client: TestClient) -> None:
    headers = auth_header(client)
    created = client.post(
        "/grades/", json={"authorId": 1, "courseId": "c1", "grade": 5}, headers=headers
    )
    grade_id = created.json()["id"]

    response = client.put(
        f"/grades/{grade_id}",
        json={"id": 9999, "authorId": 1, "courseId": "c1", "grade": 10},
        headers=headers,
    )
    assert response.status_code == 204

    updated = client.get(f"/grades/{grade_id}").json()
    assert updated["grade"] == 10
    assert updated["id"] == grade_id


def test_delete_grade(client: TestClient) -> None:
    headers = auth_header(client)
    created = client.post(
        "/grades/", json={"authorId": 1, "courseId": "c1", "grade": 5}, headers=headers
    )
    grade_id = created.json()["id"]

    assert client.delete(f"/grades/{grade_id}", headers=headers).status_code == 204
    assert client.get(f"/grades/{grade_id}").status_code == 404


def test_get_missing_grade_returns_404(client: TestClient) -> None:
    assert client.get("/grades/424242").status_code == 404


def test_delete_missing_grade_returns_404(client: TestClient) -> None:
    assert client.delete("/grades/424242", headers=auth_header(client)).status_code == 404


def test_blank_course_id_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/grades/",
        json={"authorId": 1, "courseId": "   ", "grade": 5},
        headers=auth_header(client),
    )
    assert response.status_code == 422
