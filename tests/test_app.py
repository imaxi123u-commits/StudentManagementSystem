
import os

# Use a separate temporary database for testing
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from app.app import app, db, Student
import pytest


@pytest.fixture
def client():
    # Create a fresh database for each test
    with app.app_context():
        db.drop_all()
        db.create_all()

    with app.test_client() as client:
        yield client

    with app.app_context():
        db.session.remove()
        db.drop_all()


# Test 1: Add a student
def test_add_student(client):

    response = client.post("/", data={
        "name": "Ali Ahmed",
        "email": "ali@example.com",
        "department": "Software Engineering"
    }, follow_redirects=True)

    assert response.status_code == 200

    with app.app_context():
        student = Student.query.filter_by(
            email="ali@example.com"
        ).first()

        assert student is not None
        assert student.name == "Ali Ahmed"


# Test 2: View all students
def test_view_students(client):

    with app.app_context():
        student = Student(
            name="Sara Khan",
            email="sara@example.com",
            department="Computer Science"
        )

        db.session.add(student)
        db.session.commit()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Sara Khan" in response.data
    assert b"sara@example.com" in response.data


# Test 3: Update student information
def test_update_student(client):

    with app.app_context():
        student = Student(
            name="Ahmed",
            email="ahmed@example.com",
            department="IT"
        )

        db.session.add(student)
        db.session.commit()
        student_id = student.id

    response = client.post(
        f"/update/{student_id}",
        data={
            "name": "Ahmed Updated",
            "email": "ahmed@example.com",
            "department": "Software Engineering"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        updated_student = db.session.get(Student, student_id)

        assert updated_student.name == "Ahmed Updated"
        assert updated_student.department == "Software Engineering"


# Test 4: Delete a student
def test_delete_student(client):

    with app.app_context():
        student = Student(
            name="Usman",
            email="usman@example.com",
            department="Computer Science"
        )

        db.session.add(student)
        db.session.commit()
        student_id = student.id

    response = client.post(
        f"/delete/{student_id}",
        follow_redirects=True
    )

    assert response.status_code == 200

    with app.app_context():
        deleted_student = db.session.get(Student, student_id)

        assert deleted_student is None


# Test 5: Search for a student
def test_search_student(client):

    with app.app_context():
        student = Student(
            name="Hassan",
            email="hassan@example.com",
            department="Software Engineering"
        )

        db.session.add(student)
        db.session.commit()

    response = client.get("/?search=Hassan")

    assert response.status_code == 200
    assert b"Hassan" in response.data
