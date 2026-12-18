from exceptions import InvalidStudentError, StudentNotFoundError
from models import Student
from storage import load_json, save_csv, save_json


students = load_json()


def persist():
    save_json(students)
    save_csv(students)


def add_student(student_id, name, age, course):
    if not str(student_id).strip() or not name.strip() or not course.strip():
        raise InvalidStudentError("Student ID, name and course are required.")
    if not isinstance(age, int) or age <= 0:
        raise InvalidStudentError("Age must be a positive integer.")
    if any(item["student_id"] == student_id for item in students):
        raise InvalidStudentError("Student ID already exists.")

    student = Student(student_id, name.strip(), age, course.strip())
    students.append(student.display_details())
    persist()
    return student


def display_students():
    return students


def update_student(student_id, name=None, age=None, course=None):
    for item in students:
        if item["student_id"] == student_id:
            if name is not None:
                if not name.strip():
                    raise InvalidStudentError("Name cannot be empty.")
                item["name"] = name.strip()
            if age is not None:
                if not isinstance(age, int) or age <= 0:
                    raise InvalidStudentError("Age must be a positive integer.")
                item["age"] = age
            if course is not None:
                if not course.strip():
                    raise InvalidStudentError("Course cannot be empty.")
                item["course"] = course.strip()
            persist()
            return item
    raise StudentNotFoundError("Student not found.")


def delete_student(student_id):
    for item in students:
        if item["student_id"] == student_id:
            students.remove(item)
            persist()
            return
    raise StudentNotFoundError("Student not found.")


if __name__ == "__main__":
    print("Student Management System")
    print("1. Add student")
    print("2. View students")
    print("3. Update student")
    print("4. Delete student")
    print("5. Exit")

    while True:
        choice = input("\nEnter your choice: ").strip()
        try:
            if choice == "1":
                sid = input("Student ID: ").strip()
                name = input("Name: ")
                age = int(input("Age: "))
                course = input("Course: ")
                add_student(sid, name, age, course)
                print("Student added successfully.")
            elif choice == "2":
                records = display_students()
                print(records if records else "No student records found.")
            elif choice == "3":
                sid = input("Student ID to update: ").strip()
                name = input("New name (Enter to skip): ")
                age_text = input("New age (Enter to skip): ")
                course = input("New course (Enter to skip): ")
                update_student(
                    sid,
                    name=name if name else None,
                    age=int(age_text) if age_text else None,
                    course=course if course else None,
                )
                print("Student updated successfully.")
            elif choice == "4":
                sid = input("Student ID to delete: ").strip()
                delete_student(sid)
                print("Student deleted successfully.")
            elif choice == "5":
                print("Goodbye!")
                break
            else:
                print("Please enter a number from 1 to 5.")
        except (ValueError, InvalidStudentError, StudentNotFoundError) as error:
            print(f"Error: {error}")
