import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

import pytest

from app import create_app
from models import Student, db


@pytest.fixture
def client():
    app = create_app(
        {
            "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
            "TESTING": True,
        }
    )
    with app.test_client() as test_client:
        yield test_client
    with app.app_context():
        db.session.remove()
        db.drop_all()


def test_index_page_loads(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Student Management System" in response.data


def test_add_student(client):
    response = client.post(
        "/add",
        data={"name": "Ali Khan", "roll_no": "01-131232-001", "course": "BSE"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Ali Khan" in response.data


def test_view_all_students(client):
    client.post("/add", data={"name": "Student A", "roll_no": "RA1", "course": "CS"})
    client.post("/add", data={"name": "Student B", "roll_no": "RB1", "course": "SE"})
    response = client.get("/")
    assert b"Student A" in response.data
    assert b"Student B" in response.data


def test_update_student(client):
    client.post("/add", data={"name": "Sara", "roll_no": "RS1", "course": "SE"})
    with client.application.app_context():
        student = Student.query.filter_by(roll_no="RS1").first()
        student_id = student.id

    response = client.post(
        f"/update/{student_id}",
        data={"name": "Sara Ahmed", "roll_no": "RS1", "course": "SE"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Sara Ahmed" in response.data


def test_delete_student(client):
    client.post("/add", data={"name": "Temp Student", "roll_no": "RT1", "course": "IT"})
    with client.application.app_context():
        student = Student.query.filter_by(roll_no="RT1").first()
        student_id = student.id

    response = client.post(f"/delete/{student_id}", follow_redirects=True)
    assert response.status_code == 200
    assert b"Temp Student" not in response.data


def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "ok"
