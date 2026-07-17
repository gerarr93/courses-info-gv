"""Reproducible end-to-end smoke test for the Course Info API.

Run the server first, then this script:

    uvicorn app.main:app --reload
    python smoke_test.py

It exercises the JWT login and the full Grades CRUD, printing each step so the
output can be used as evidence of functioning. Uses only the standard library.
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "http://127.0.0.1:8000"


def request(method: str, path: str, *, token: str | None = None, json_body=None, form=None):
    url = f"{BASE_URL}{path}"
    data = None
    headers = {}
    if json_body is not None:
        data = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"
    elif form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = f"Bearer {token}"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as response:
            body = response.read().decode()
            payload = json.loads(body) if body else None
            return response.status, payload
    except urllib.error.HTTPError as error:
        body = error.read().decode()
        payload = json.loads(body) if body else None
        return error.code, payload


def main() -> int:
    print("1) Login as default admin ...")
    status, payload = request("POST", "/auth/login", form={"username": "admin", "password": "admin123"})
    assert status == 200, (status, payload)
    token = payload["access_token"]
    print(f"   -> 200, token: {token[:40]}...")

    print("2) POST /grades WITHOUT token (expect 401) ...")
    status, _ = request("POST", "/grades/", json_body={"authorId": 1, "courseId": "c1", "grade": 9})
    assert status == 401, status
    print("   -> 401 OK (protected)")

    print("3) POST /grades WITH token (expect 201) ...")
    status, grade = request("POST", "/grades/", token=token, json_body={"authorId": 1, "courseId": "c1", "grade": 9})
    assert status == 201, (status, grade)
    grade_id = grade["id"]
    print(f"   -> 201, created {grade}")

    print("4) GET /grades ...")
    status, grades = request("GET", "/grades")
    assert status == 200, status
    print(f"   -> 200, {grades}")

    print("5) PUT /grades/{id} (update grade to 10) ...")
    status, _ = request("PUT", f"/grades/{grade_id}", token=token, json_body={"authorId": 1, "courseId": "c1", "grade": 10})
    assert status == 204, status
    _, updated = request("GET", f"/grades/{grade_id}")
    assert updated["grade"] == 10
    print(f"   -> 204, now {updated}")

    print("6) DELETE /grades/{id} then GET (expect 404) ...")
    status, _ = request("DELETE", f"/grades/{grade_id}", token=token)
    assert status == 204, status
    status, _ = request("GET", f"/grades/{grade_id}")
    assert status == 404, status
    print("   -> deleted, GET now 404 OK")

    print("\nAll smoke tests passed.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AssertionError as exc:
        print(f"SMOKE TEST FAILED: {exc}")
        sys.exit(1)
    except urllib.error.URLError:
        print("Could not reach the server. Is it running on http://127.0.0.1:8000 ?")
        sys.exit(1)
