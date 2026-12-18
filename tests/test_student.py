import pytest

from exceptions import InvalidStudentError, StudentNotFoundError
from models import Person, Student
import main


def test_person_details():
    person = Person("Asha", 20)
    assert person.display_details() == {"name": "Asha", "age": 20}


def test_student_inherits_person_and_overrides_details():
    student = Student("101", "Rahul", 20, "CSE")
    assert isinstance(student, Person)
    assert student.display_details() == {
        "student_id": "101",
        "name": "Rahul",
        "age": 20,
        "course": "CSE",
    }


def test_add_student(monkeypatch):
    monkeypatch.setattr(main, "students", [])
    monkeypatch.setattr(main, "persist", lambda: None)
    main.add_student("101", "Rahul", 20, "CSE")
    assert len(main.students) == 1
    assert main.students[0]["name"] == "Rahul"


def test_reject_invalid_age(monkeypatch):
    monkeypatch.setattr(main, "students", [])
    with pytest.raises(InvalidStudentError):
        main.add_student("101", "Rahul", 0, "CSE")


def test_reject_duplicate_id(monkeypatch):
    monkeypatch.setattr(main, "students", [{"student_id": "101"}])
    with pytest.raises(InvalidStudentError):
        main.add_student("101", "Asha", 20, "IT")


def test_update_student(monkeypatch):
    monkeypatch.setattr(
        main, "students",
        [{"student_id": "101", "name": "Rahul", "age": 20, "course": "CSE"}],
    )
    monkeypatch.setattr(main, "persist", lambda: None)
    result = main.update_student("101", name="Asha", age=21)
    assert result["name"] == "Asha"
    assert result["age"] == 21


def test_update_missing_student(monkeypatch):
    monkeypatch.setattr(main, "students", [])
    with pytest.raises(StudentNotFoundError):
        main.update_student("999", name="Asha")


def test_delete_student(monkeypatch):
    monkeypatch.setattr(
        main, "students",
        [{"student_id": "101", "name": "Rahul", "age": 20, "course": "CSE"}],
    )
    monkeypatch.setattr(main, "persist", lambda: None)
    main.delete_student("101")
    assert main.students == []


def test_delete_missing_student(monkeypatch):
    monkeypatch.setattr(main, "students", [])
    with pytest.raises(StudentNotFoundError):
        main.delete_student("999")
