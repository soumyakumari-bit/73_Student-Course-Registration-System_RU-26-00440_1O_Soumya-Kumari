import json
import os

DATA_FILE = "registrations.txt"

COURSE_DATA = {
    "CS101": ("Programming", 2),
    "MA101": ("Mathematics", 30),
    "PH101": ("Physics", 30),
}


class Student:
    def __init__(self, student_id, name):
        self.student_id = student_id
        self.name = name
        self.courses = []

    def add_course(self, course_code):
        if course_code not in self.courses:
            self.courses.append(course_code)

    def drop_course(self, course_code):
        if course_code in self.courses:
            self.courses.remove(course_code)


class Course:
    def __init__(self, course_code, course_name, capacity):
        self.course_code = course_code
        self.course_name = course_name
        self.capacity = capacity
        self.students = []

    def seats_left(self):
        return self.capacity - len(self.students)

    def is_full(self):
        return len(self.students) >= self.capacity

    def add_student(self, student_id):
        if student_id not in self.students and not self.is_full():
            self.students.append(student_id)
            return True
        return False

    def remove_student(self, student_id):
        if student_id in self.students:
            self.students.remove(student_id)
            return True
        return False


class RegistrationSystem:
    def __init__(self, filename=DATA_FILE):
        self.filename = filename

        self.students = {}

        self.courses = {
            code: Course(code, name, capacity)
            for code, (name, capacity) in COURSE_DATA.items()
        }

        self.load_data()

    def load_data(self):
        if not os.path.exists(self.filename):
            return

        try:
            with open(self.filename, "r") as file:
                data = json.load(file)

            for record in data.get("students", []):
                student = Student(
                    record["student_id"],
                    record["name"]
                )

                self.students[student.student_id] = student

            for record in data.get("registrations", []):
                student_id = record["student_id"]
                course_code = record["course_code"]

                if student_id not in self.students:
                    continue

                if course_code not in self.courses:
                    continue

                student = self.students[student_id]
                course = self.courses[course_code]

                if (
                    course_code not in student.courses
                    and len(student.courses) < 3
                    and not course.is_full()
                ):
                    student.add_course(course_code)
                    course.add_student(student_id)

        except (json.JSONDecodeError, KeyError, TypeError):
            print("Warning: Saved data could not be read.")

    def save_data(self):
        data = {
            "students": [
                {
                    "student_id": student.student_id,
                    "name": student.name
                }
                for student in self.students.values()
            ],

            "registrations": [
                {
                    "student_id": student.student_id,
                    "course_code": course_code
                }
                for student in self.students.values()
                for course_code in student.courses
            ]
        }

        with open(self.filename, "w") as file:
            json.dump(data, file, indent=4)

    def register(self, student_id, name, course_code):
        student_id = student_id.strip().upper()
        name = name.strip()
        course_code = course_code.strip().upper()

        if not student_id or not name or not course_code:
            return "Fields cannot be empty."

        if course_code not in self.courses:
            return f"Course {course_code} does not exist."

        course = self.courses[course_code]

        if student_id in self.students:
            student = self.students[student_id]

            if course_code in student.courses:
                return (
                    f"Student {student_id} is already "
                    f"registered in {course_code}."
                )
        else:
            student = Student(student_id, name)

        if len(student.courses) >= 3:
            return (
                f"Student {student_id} cannot register "
                "for more than 3 courses."
            )

        if course.is_full():
            return f"Course {course_code} is full."

        if student_id not in self.students:
            self.students[student_id] = student

        student.add_course(course_code)
        course.add_student(student_id)

        self.save_data()

        return (
            f"Registered: {student.name} ({student.student_id}) "
            f"in {course.course_code} - {course.course_name}.\n"
            f"Seats left: {course.seats_left()}"
        )

    def drop_course(self, student_id, course_code):
        student_id = student_id.strip().upper()
        course_code = course_code.strip().upper()

        if student_id not in self.students:
            return f"Student {student_id} does not exist."

        if course_code not in self.courses:
            return f"Course {course_code} does not exist."

        student = self.students[student_id]
        course = self.courses[course_code]

        if course_code not in student.courses:
            return (
                f"Student {student_id} is not "
                f"registered in {course_code}."
            )

        student.drop_course(course_code)
        course.remove_student(student_id)

        self.save_data()

        return (
            f"{student.name} ({student.student_id}) "
            f"dropped {course_code}. "
            f"Seats left: {course.seats_left()}"
        )

    def view_student(self, student_id):
        student_id = student_id.strip().upper()

        if student_id not in self.students:
            return f"Student {student_id} does not exist."

        student = self.students[student_id]

        if not student.courses:
            return (
                f"{student.name} ({student.student_id}) "
                "has no registered courses."
            )

        details = [
            f"{code} - {self.courses[code].course_name}"
            for code in student.courses
        ]

        return (
            f"{student.name} ({student.student_id}) "
            "registered courses: "
            + ", ".join(details)
        )

    def view_courses(self):
        result = ["Course List:"]

        for course in self.courses.values():
            result.append(
                f"{course.course_code} - {course.course_name} | "
                f"Capacity: {course.capacity} | "
                f"Enrolled: {len(course.students)} | "
                f"Seats left: {course.seats_left()}"
            )

        return "\n".join(result)


def main():
    system = RegistrationSystem()

    while True:
        print("\n===== Student Course Registration System =====")
        print("1. Register")
        print("2. Drop course")
        print("3. View student")
        print("4. View course list")
        print("5. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            student_id = input("Student ID: ")
            name = input("Name: ")
            course_code = input("Course: ")

            print(system.register(student_id, name, course_code))

        elif choice == "2":
            student_id = input("Student ID: ")
            course_code = input("Course: ")

            print(system.drop_course(student_id, course_code))

        elif choice == "3":
            student_id = input("Student ID: ")

            print(system.view_student(student_id))

        elif choice == "4":
            print(system.view_courses())

        elif choice == "5":
            system.save_data()
            print("Data saved. Goodbye!")
            break

        else:
            print("Invalid menu choice. Please select 1-5.")


if __name__ == "__main__":
    main()