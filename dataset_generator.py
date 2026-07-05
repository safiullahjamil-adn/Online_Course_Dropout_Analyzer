"""
dataset_generator.py
---------------------
Generates a realistic synthetic dataset (course_data.csv) that mimics
enrollment records for an online learning platform.

The dataset is intentionally designed so that certain courses
(e.g. "Machine Learning", "Cyber Security") have a higher dropout
rate than others, which gives the analysis module meaningful patterns
to discover -- similar to real-world student-churn data.

This module can be run directly:

    python dataset_generator.py

which will (re)create course_data.csv in the project folder.
"""

import csv
import random
from datetime import datetime, timedelta

from utils import (
    COURSES,
    DROPOUT_REASONS,
    INSTRUCTORS,
    PAYMENT_STATUSES,
    GENDERS,
    DATA_FILE_NAME,
    resource_path,
)

# A fixed seed keeps the generated dataset reproducible between runs,
# which is useful for grading / demonstration purposes.
random.seed(42)

# Pools of first and last names used to build plausible student names.
FIRST_NAMES = [
    "Ahmed", "Ali", "Sara", "Fatima", "Hassan", "Ayesha", "Bilal", "Zainab",
    "Usman", "Mariam", "Hamza", "Amna", "Omar", "Nida", "Talha", "Iqra",
    "Zeeshan", "Sana", "Faisal", "Hina", "Danish", "Rabia", "Waleed", "Noor",
    "Kashif", "Areeba", "Shahzad", "Maham", "Rizwan", "Komal", "Adeel",
    "Sadia", "Junaid", "Laiba", "Naveed", "Farah", "Imran", "Sidra",
    "Salman", "Mehak",
]

LAST_NAMES = [
    "Khan", "Ahmed", "Raza", "Malik", "Siddiqui", "Farooq", "Iqbal",
    "Tariq", "Hussain", "Sheikh", "Butt", "Chaudhry", "Abbasi", "Qureshi",
    "Baig", "Ansari", "Mirza", "Javed", "Rashid", "Yousaf",
]

# Courses that are considered "harder" get a higher dropout probability,
# which makes the generated data realistic and analytically interesting.
COURSE_DIFFICULTY_WEIGHT = {
    "Python Programming": 0.28,
    "Data Science": 0.38,
    "Machine Learning": 0.50,
    "Web Development": 0.30,
    "Graphic Design": 0.20,
    "Digital Marketing": 0.22,
    "Cyber Security": 0.45,
    "UI/UX Design": 0.24,
}

# Each course has a typical duration range (in weeks).
COURSE_DURATION_WEEKS = {
    "Python Programming": (6, 10),
    "Data Science": (10, 16),
    "Machine Learning": (12, 20),
    "Web Development": (8, 14),
    "Graphic Design": (6, 10),
    "Digital Marketing": (4, 8),
    "Cyber Security": (10, 16),
    "UI/UX Design": (6, 10),
}


def _random_name() -> str:
    """Build a random full name from the first/last name pools."""
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def _random_enrollment_date() -> datetime:
    """Pick a random enrollment date within the last 18 months."""
    days_back = random.randint(30, 540)
    return datetime.now() - timedelta(days=days_back)


def _generate_single_record(student_id: int) -> dict:
    """
    Build one synthetic student record. The record's fields are
    correlated in realistic ways:
      - Dropped students have lower attendance/quiz/assignment scores.
      - Harder courses have a higher chance of dropout.
      - Completion percentage depends on whether the student dropped.
    """
    course = random.choice(COURSES)
    dropout_probability = COURSE_DIFFICULTY_WEIGHT[course]
    did_dropout = random.random() < dropout_probability

    enrollment_date = _random_enrollment_date()
    min_weeks, max_weeks = COURSE_DURATION_WEEKS[course]
    duration_weeks = random.randint(min_weeks, max_weeks)

    if did_dropout:
        completion_status = "Dropped"
        completion_percentage = round(random.uniform(5, 60), 1)
        attendance = round(random.uniform(20, 65), 1)
        quiz_avg = round(random.uniform(30, 65), 1)
        assignment_avg = round(random.uniform(25, 65), 1)
        dropout_flag = "Yes"
        dropout_reason = random.choice(DROPOUT_REASONS)
        payment_status = random.choices(
            PAYMENT_STATUSES, weights=[0.55, 0.25, 0.20]
        )[0]
    else:
        # Non-dropout students are either "Completed" or still "In Progress".
        completion_status = random.choices(
            ["Completed", "In Progress"], weights=[0.75, 0.25]
        )[0]
        if completion_status == "Completed":
            completion_percentage = 100.0
        else:
            completion_percentage = round(random.uniform(60, 99), 1)
        attendance = round(random.uniform(70, 100), 1)
        quiz_avg = round(random.uniform(65, 100), 1)
        assignment_avg = round(random.uniform(65, 100), 1)
        dropout_flag = "No"
        dropout_reason = "N/A"
        payment_status = random.choices(
            PAYMENT_STATUSES, weights=[0.85, 0.10, 0.05]
        )[0]

    record = {
        "Student_ID": f"STU{student_id:04d}",
        "Student_Name": _random_name(),
        "Age": random.randint(18, 40),
        "Gender": random.choice(GENDERS),
        "Course_Name": course,
        "Instructor": random.choice(INSTRUCTORS),
        "Enrollment_Date": enrollment_date.strftime("%Y-%m-%d"),
        "Completion_Status": completion_status,
        "Completion_Percentage": completion_percentage,
        "Dropout": dropout_flag,
        "Dropout_Reason": dropout_reason,
        "Attendance": attendance,
        "Quiz_Average": quiz_avg,
        "Assignment_Average": assignment_avg,
        "Course_Duration": f"{duration_weeks} Weeks",
        "Payment_Status": payment_status,
    }
    return record


def generate_dataset(num_records: int = 450, output_path: str = None) -> str:
    """
    Generate `num_records` synthetic student records and write them to
    a CSV file. Returns the path of the file that was written.
    """
    if output_path is None:
        output_path = resource_path(DATA_FILE_NAME)

    fieldnames = [
        "Student_ID", "Student_Name", "Age", "Gender", "Course_Name",
        "Instructor", "Enrollment_Date", "Completion_Status",
        "Completion_Percentage", "Dropout", "Dropout_Reason",
        "Attendance", "Quiz_Average", "Assignment_Average",
        "Course_Duration", "Payment_Status",
    ]

    records = [_generate_single_record(i + 1) for i in range(num_records)]

    with open(output_path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    return output_path


if __name__ == "__main__":
    # Allow standalone execution: `python dataset_generator.py`
    path = generate_dataset(random.randint(400, 500))
    print(f"Dataset generated successfully at: {path}")
