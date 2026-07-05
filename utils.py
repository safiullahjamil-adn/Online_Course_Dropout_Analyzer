"""
utils.py
--------
Shared constants and helper (utility) functions used across the
Online Course Dropout Analyzer project.

Keeping these values and helpers in a single module avoids code
duplication and makes the project easier to maintain (Modular
Programming principle).
"""

import os
import re
from datetime import datetime

# --------------------------------------------------------------------------
# CONSTANTS
# --------------------------------------------------------------------------

# List of courses offered by the platform.
COURSES = [
    "Python Programming",
    "Data Science",
    "Machine Learning",
    "Web Development",
    "Graphic Design",
    "Digital Marketing",
    "Cyber Security",
    "UI/UX Design",
]

# Possible reasons a student may drop out of a course.
DROPOUT_REASONS = [
    "Too Difficult",
    "No Time",
    "Financial Issues",
    "Lost Interest",
    "Poor Instructor",
    "Health Issues",
    "Technical Problems",
    "Job Commitment",
]

# Instructors teaching the courses (used by the dataset generator).
INSTRUCTORS = [
    "Dr. Ahsan Raza",
    "Ms. Ayesha Khan",
    "Mr. Bilal Ahmed",
    "Dr. Sana Malik",
    "Mr. Umar Farooq",
    "Ms. Hira Siddiqui",
    "Dr. Kamran Iqbal",
    "Ms. Zainab Tariq",
]

# Payment status categories.
PAYMENT_STATUSES = ["Paid", "Pending", "Refunded"]

# Completion status categories.
COMPLETION_STATUSES = ["Completed", "In Progress", "Dropped"]

# Gender categories used in the synthetic dataset.
GENDERS = ["Male", "Female"]

# Standard file names used throughout the project.
DATA_FILE_NAME = "course_data.csv"
REPORT_FILE_NAME = "analysis_report.txt"

# Expected columns in the dataset -- used for validation when a user
# loads their own CSV file instead of the generated one.
REQUIRED_COLUMNS = [
    "Student_ID",
    "Student_Name",
    "Age",
    "Gender",
    "Course_Name",
    "Instructor",
    "Enrollment_Date",
    "Completion_Status",
    "Completion_Percentage",
    "Dropout",
    "Dropout_Reason",
    "Attendance",
    "Quiz_Average",
    "Assignment_Average",
    "Course_Duration",
    "Payment_Status",
]

# Color palette used by the Tkinter GUI (kept in one place for consistency).
COLOR_PRIMARY = "#1F4E79"      # dark blue - headers / title bar
COLOR_SECONDARY = "#2E86C1"    # medium blue - buttons
COLOR_ACCENT = "#F39C12"       # orange - highlights
COLOR_BACKGROUND = "#F4F6F7"   # light grey - background
COLOR_SUCCESS = "#27AE60"      # green - positive stats
COLOR_DANGER = "#C0392B"       # red - dropout / negative stats
COLOR_TEXT = "#2C3E50"         # dark slate - normal text
COLOR_WHITE = "#FFFFFF"


# --------------------------------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------------------------------

def resource_path(filename: str) -> str:
    """
    Return an absolute path for a file that lives in the same directory
    as this module. This ensures the application works correctly
    regardless of the current working directory it is launched from.
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_dir, filename)


def is_valid_csv_path(path: str) -> bool:
    """Check whether the given path points to an existing .csv file."""
    return bool(path) and os.path.isfile(path) and path.lower().endswith(".csv")


def safe_float(value, default: float = 0.0) -> float:
    """
    Convert a value to float safely. Returns `default` if the
    conversion fails (e.g. empty string, None, malformed text).
    """
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def safe_int(value, default: int = 0) -> int:
    """Convert a value to int safely, returning `default` on failure."""
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def percentage(part, whole) -> float:
    """
    Calculate percentage of `part` relative to `whole`, guarding
    against division-by-zero errors.
    """
    whole = safe_float(whole)
    if whole == 0:
        return 0.0
    return round((safe_float(part) / whole) * 100, 2)


def clean_text(text: str) -> str:
    """
    Normalize free-text fields by stripping whitespace and collapsing
    repeated spaces. Used to keep imported CSV data consistent.
    """
    if not isinstance(text, str):
        return str(text)
    return re.sub(r"\s+", " ", text).strip()


def timestamp_now() -> str:
    """Return the current date & time formatted for report headers."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def validate_dataframe_columns(dataframe_columns, required_columns=None) -> list:
    """
    Compare the columns present in a loaded dataframe against the
    columns required by the analyzer.

    Returns a list of column names that are missing. An empty list
    means validation passed.
    """
    required_columns = required_columns or REQUIRED_COLUMNS
    return [col for col in required_columns if col not in dataframe_columns]


def format_stat_line(label: str, value, width: int = 40) -> str:
    """
    Format a single "Label: Value" line with dotted padding so that
    exported reports look neatly aligned, e.g.:

        Total Students..........................: 450
    """
    label_str = f"{label}"
    dots_needed = max(width - len(label_str), 3)
    return f"{label_str}{'.' * dots_needed}: {value}"
