import sys
from pathlib import Path
import os
import tempfile
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

fd, database_path = tempfile.mkstemp(suffix=".db")
os.close(fd)
os.environ["DATABASE_PATH"] = database_path
from app import app

def test_health_endpoint():
    response = app.test_client().get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"

def test_list_students():
    response = app.test_client().get("/students")
    assert response.status_code == 200
    assert isinstance(response.get_json(), list)

def test_add_student():
    response = app.test_client().post("/students", json={
        "name": "Test Student", "course": "DevOps",
        "email": "test@example.com", "year": 3
    })
    assert response.status_code == 201
    assert response.get_json()["name"] == "Test Student"

def test_edit_and_delete_student():
    client = app.test_client()
    created = client.post("/students", json={
        "name": "Edit Student", "course": "Cloud", 
        "email": "edit@example.com", "year": 2
    })
    student_id = created.get_json()["id"]
    updated = client.post(f"/students/{student_id}/edit", json={
        "name": "Updated Student", "course": "DevOps",
        "email": "updated@example.com", "year": 4
    })
    assert updated.status_code == 200
    assert updated.get_json()["name"] == "Updated Student"
    deleted = client.post(f"/students/{student_id}/delete", json={})
    assert deleted.status_code == 200
    assert deleted.get_json()["deleted"] is True

def test_metrics_endpoint():
    response = app.test_client().get("/metrics")
    assert response.status_code == 200
    assert b"flask_http_request_total" in response.data

def test_validation_and_search():
    client = app.test_client()
    invalid_year = client.post("/students", json={
        "name": "Invalid Student", "course": "DevOps",
        "email": "invalid@example.com", "year": 9
    })
    assert invalid_year.status_code == 400

    client.post("/students", json={
        "name": "Searchable Student", "course": "Information Security",
        "email": "searchable@example.com", "year": 2
    })
    response = client.get("/students?q=security")
    assert response.status_code == 200
    assert len(response.get_json()) == 1

def test_missing_student_returns_not_found():
    client = app.test_client()
    updated = client.put("/students/999999/edit", json={
        "name": "Missing", "course": "None",
        "email": "missing@example.com", "year": 1
    })
    assert updated.status_code == 404
