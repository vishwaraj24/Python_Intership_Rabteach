class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def display_details(self):
        return {"name": self.name, "age": self.age}


class Student(Person):
    def __init__(self, student_id, name, age, course):
        super().__init__(name, age)
        self.student_id = student_id
        self.course = course

    def display_details(self):
        # Overriding the parent method demonstrates polymorphism.
        return {
            "student_id": self.student_id,
            "name": self.name,
            "age": self.age,
            "course": self.course,
        }
