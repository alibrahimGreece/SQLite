"""
Requirements:
- Create database "students" with 3 tables: student, registered_courses, grades
- student: unique student_id, name, age
- registered_courses: (student_id, course_id) pairs (what a student is registered in)
- grades: (student_id, course_id, grade) for completed courses

Queries:
- Get the maximum grade a student has obtained along with the corresponding course and his ID
- Get the average grade of a student
"""

import sqlite3
from typing import Optional, Tuple, List, Any


DB_PATH = "students.db"


def get_conn(db_path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def create_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        DROP TABLE IF EXISTS grades;
        DROP TABLE IF EXISTS registered_courses;
        DROP TABLE IF EXISTS student;

        CREATE TABLE student (
            student_id INTEGER PRIMARY KEY,       -- unique by definition
            name       TEXT    NOT NULL,
            age        INTEGER NOT NULL CHECK(age >= 0)
        );

        -- A student can register in many courses; same course can have many students
        CREATE TABLE registered_courses (
            student_id INTEGER NOT NULL,
            course_id  TEXT    NOT NULL,
            PRIMARY KEY (student_id, course_id),
            FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
        );

        -- Grades for completed courses
        CREATE TABLE grades (
            student_id INTEGER NOT NULL,
            course_id  TEXT    NOT NULL,
            grade      REAL    NOT NULL CHECK(grade >= 0),
            PRIMARY KEY (student_id, course_id),
            FOREIGN KEY (student_id) REFERENCES student(student_id) ON DELETE CASCADE
        );
        """
    )
    conn.commit()


def seed_example_data(conn: sqlite3.Connection) -> None:
    """Optional: sample data to test queries."""
    students = [
        (1, "Ali", 20),
        (2, "Sara", 21),
    ]
    registered = [
        (1, "CS101"),
        (1, "CS102"),
        (1, "MATH201"),
        (2, "CS101"),
        (2, "ENG150"),
    ]
    grades = [
        (1, "CS101", 84),
        (1, "CS102", 91),
        (1, "MATH201", 91),  # tie example
        (2, "CS101", 77),
        (2, "ENG150", 88),
    ]

    conn.executemany("INSERT INTO student(student_id, name, age) VALUES (?, ?, ?);", students)
    conn.executemany("INSERT INTO registered_courses(student_id, course_id) VALUES (?, ?);", registered)
    conn.executemany("INSERT INTO grades(student_id, course_id, grade) VALUES (?, ?, ?);", grades)
    conn.commit()


def get_max_grade_with_course(
    conn: sqlite3.Connection, student_id: int
) -> List[Tuple[int, str, float]]:
    """
    Returns a list because there can be ties (multiple courses with same max grade).
    Each row: (student_id, course_id, max_grade)
    """
    cur = conn.execute(
        """
        SELECT g.student_id, g.course_id, g.grade
        FROM grades g
        WHERE g.student_id = ?
          AND g.grade = (SELECT MAX(grade) FROM grades WHERE student_id = ?)
        ORDER BY g.course_id;
        """,
        (student_id, student_id),
    )
    return cur.fetchall()


def get_average_grade(conn: sqlite3.Connection, student_id: int) -> Optional[float]:
    """Returns None if the student has no grades."""
    cur = conn.execute(
        "SELECT AVG(grade) FROM grades WHERE student_id = ?;",
        (student_id,),
    )
    (avg_val,) = cur.fetchone()
    return avg_val  # None if no rows


def main() -> None:
    with get_conn() as conn:
        create_schema(conn)
        seed_example_data(conn)

        sid = 1

        max_rows = get_max_grade_with_course(conn, sid)
        avg_grade = get_average_grade(conn, sid)

        print(f"Student {sid} max grade(s):")
        for student_id, course_id, grade in max_rows:
            print(f"  student_id={student_id}, course_id={course_id}, max_grade={grade}")

        print(f"\nStudent {sid} average grade: {avg_grade if avg_grade is not None else 'N/A'}")


if __name__ == "__main__":
    main()