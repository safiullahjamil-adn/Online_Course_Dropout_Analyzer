"""
analysis.py
-----------
Contains the DropoutAnalyzer class, which is responsible for loading
student enrollment data and computing statistics related to course
dropout patterns.

This module demonstrates several intermediate Python / data-analysis
concepts:
    - Object-Oriented Programming (a class encapsulating state + behaviour)
    - Pandas for tabular data manipulation
    - NumPy for numeric aggregation
    - List comprehensions & dictionary operations
    - Lambda functions for sorting
    - Custom exception handling
"""

from typing import Optional

import numpy as np
import pandas as pd

from utils import (
    validate_dataframe_columns,
    percentage,
    format_stat_line,
    timestamp_now,
)


class DatasetError(Exception):
    """Raised when the loaded dataset is missing, empty, or malformed."""
    pass


class DropoutAnalyzer:
    """
    Encapsulates all logic needed to analyze a student dropout dataset.

    Typical usage:
        analyzer = DropoutAnalyzer()
        analyzer.load_data("course_data.csv")
        stats = analyzer.run_full_analysis()
    """

    def __init__(self):
        self.dataframe: Optional[pd.DataFrame] = None
        self.file_path: Optional[str] = None
        self.statistics: dict = {}

    # ------------------------------------------------------------------
    # DATA LOADING
    # ------------------------------------------------------------------

    def load_data(self, file_path: str) -> pd.DataFrame:
        """
        Load a CSV file into a pandas DataFrame, performing validation
        along the way. Raises DatasetError on any problem so the GUI
        layer can show a friendly message box.
        """
        try:
            dataframe = pd.read_csv(file_path)
        except FileNotFoundError:
            raise DatasetError(f"The file '{file_path}' could not be found.")
        except pd.errors.EmptyDataError:
            raise DatasetError("The selected CSV file is empty.")
        except pd.errors.ParserError:
            raise DatasetError("The selected file is not a valid CSV file.")
        except Exception as exc:  # noqa: BLE001 - surface any other issue
            raise DatasetError(f"Unexpected error while reading file: {exc}")

        if dataframe.empty:
            raise DatasetError("The dataset contains no records to analyze.")

        missing_columns = validate_dataframe_columns(dataframe.columns)
        if missing_columns:
            raise DatasetError(
                "The CSV file is missing required column(s): "
                + ", ".join(missing_columns)
            )

        # Clean up numeric columns: coerce bad/blank values to NaN, then
        # fill with 0 so downstream statistics don't break.
        numeric_columns = [
            "Age", "Completion_Percentage", "Attendance",
            "Quiz_Average", "Assignment_Average",
        ]
        for column in numeric_columns:
            dataframe[column] = pd.to_numeric(dataframe[column], errors="coerce")
            dataframe[column] = dataframe[column].fillna(0)

        # Normalize the Dropout column to a consistent Yes/No format.
        dataframe["Dropout"] = (
            dataframe["Dropout"].astype(str).str.strip().str.title()
        )

        self.dataframe = dataframe
        self.file_path = file_path
        return dataframe

    def has_data(self) -> bool:
        """Return True if a dataset has been successfully loaded."""
        return self.dataframe is not None and not self.dataframe.empty

    # ------------------------------------------------------------------
    # CORE ANALYSIS
    # ------------------------------------------------------------------

    def run_full_analysis(self) -> dict:
        """
        Compute every required statistic and store the result in
        self.statistics (also returned to the caller). Raises
        DatasetError if no data has been loaded yet.
        """
        if not self.has_data():
            raise DatasetError("No dataset loaded. Please load data first.")

        df = self.dataframe
        total_students = len(df)

        dropped_df = df[df["Dropout"] == "Yes"]
        completed_df = df[df["Completion_Status"] == "Completed"]

        total_dropped = len(dropped_df)
        total_completed = len(completed_df)

        dropout_rate = percentage(total_dropped, total_students)
        completion_rate = percentage(total_completed, total_students)

        # Course-wise dropout rate using groupby + lambda-based sorting.
        course_dropout_rate = self._course_wise_dropout_rate(df)

        highest_dropout_course, highest_rate = self._extreme_course(
            course_dropout_rate, find_max=True
        )
        lowest_dropout_course, lowest_rate = self._extreme_course(
            course_dropout_rate, find_max=False
        )

        # Most common dropout reason (excluding "N/A" for non-dropouts).
        reason_counts = (
            dropped_df["Dropout_Reason"].value_counts().to_dict()
            if not dropped_df.empty
            else {}
        )
        most_common_reason = (
            max(reason_counts, key=lambda reason: reason_counts[reason])
            if reason_counts
            else "N/A"
        )

        # Averages computed with NumPy for demonstration of numeric ops.
        avg_attendance = round(float(np.mean(df["Attendance"])), 2) if total_students else 0
        avg_quiz = round(float(np.mean(df["Quiz_Average"])), 2) if total_students else 0
        avg_assignment = round(float(np.mean(df["Assignment_Average"])), 2) if total_students else 0

        gender_distribution = df["Gender"].value_counts().to_dict()
        course_student_count = df["Course_Name"].value_counts().to_dict()
        payment_distribution = df["Payment_Status"].value_counts().to_dict()

        self.statistics = {
            "total_students": total_students,
            "total_completed": total_completed,
            "total_dropped": total_dropped,
            "completion_rate": completion_rate,
            "dropout_rate": dropout_rate,
            "highest_dropout_course": highest_dropout_course,
            "highest_dropout_rate": highest_rate,
            "lowest_dropout_course": lowest_dropout_course,
            "lowest_dropout_rate": lowest_rate,
            "most_common_dropout_reason": most_common_reason,
            "reason_counts": reason_counts,
            "avg_attendance": avg_attendance,
            "avg_quiz_average": avg_quiz,
            "avg_assignment_average": avg_assignment,
            "gender_distribution": gender_distribution,
            "course_student_count": course_student_count,
            "payment_distribution": payment_distribution,
            "course_dropout_rate": course_dropout_rate,
        }
        return self.statistics

    # ------------------------------------------------------------------
    # INTERNAL HELPERS
    # ------------------------------------------------------------------

    @staticmethod
    def _course_wise_dropout_rate(df: pd.DataFrame) -> dict:
        """
        Compute the dropout percentage for every course, returned as a
        dictionary sorted from highest to lowest dropout rate.
        """
        rates = {}
        for course_name, group in df.groupby("Course_Name"):
            dropped_in_course = len(group[group["Dropout"] == "Yes"])
            rates[course_name] = percentage(dropped_in_course, len(group))

        # Sort dictionary by value (descending) using a lambda function.
        sorted_rates = dict(
            sorted(rates.items(), key=lambda item: item[1], reverse=True)
        )
        return sorted_rates

    @staticmethod
    def _extreme_course(course_rates: dict, find_max: bool = True):
        """Return the (course_name, rate) tuple with the highest or lowest rate."""
        if not course_rates:
            return "N/A", 0.0
        selector = max if find_max else min
        course_name = selector(course_rates, key=lambda c: course_rates[c])
        return course_name, course_rates[course_name]

    # ------------------------------------------------------------------
    # FILTERING (used by the Search/Filter tab in the GUI)
    # ------------------------------------------------------------------

    def filter_records(
        self,
        course: str = "All",
        gender: str = "All",
        completion_status: str = "All",
        dropout_reason: str = "All",
        payment_status: str = "All",
    ) -> pd.DataFrame:
        """
        Return a filtered copy of the dataset based on the given
        criteria. Any parameter left as "All" is ignored.
        """
        if not self.has_data():
            raise DatasetError("No dataset loaded. Please load data first.")

        filtered = self.dataframe.copy()

        # A small mapping keeps this readable instead of five separate
        # near-identical if-blocks.
        filters = {
            "Course_Name": course,
            "Gender": gender,
            "Completion_Status": completion_status,
            "Dropout_Reason": dropout_reason,
            "Payment_Status": payment_status,
        }
        for column, value in filters.items():
            if value and value != "All":
                filtered = filtered[filtered[column] == value]

        return filtered

    # ------------------------------------------------------------------
    # REPORT GENERATION
    # ------------------------------------------------------------------

    def build_report_text(self) -> str:
        """
        Build the full text content of analysis_report.txt using the
        statistics already computed by run_full_analysis().
        """
        if not self.statistics:
            raise DatasetError("Please run the analysis before exporting a report.")

        stats = self.statistics
        lines = []
        lines.append("=" * 60)
        lines.append("   ONLINE COURSE DROPOUT ANALYZER - ANALYSIS REPORT")
        lines.append("=" * 60)
        lines.append(f"Generated On: {timestamp_now()}")
        lines.append("-" * 60)

        lines.append("\nOVERALL STATISTICS")
        lines.append("-" * 60)
        lines.append(format_stat_line("Total Students", stats["total_students"]))
        lines.append(format_stat_line("Completed Students", stats["total_completed"]))
        lines.append(format_stat_line("Dropped Students", stats["total_dropped"]))
        lines.append(format_stat_line("Completion Rate", f"{stats['completion_rate']}%"))
        lines.append(format_stat_line("Dropout Rate", f"{stats['dropout_rate']}%"))
        lines.append(format_stat_line("Average Attendance", f"{stats['avg_attendance']}%"))
        lines.append(format_stat_line("Average Quiz Score", stats["avg_quiz_average"]))
        lines.append(format_stat_line("Average Assignment Score", stats["avg_assignment_average"]))

        lines.append("\nCOURSE RANKINGS (BY DROPOUT RATE)")
        lines.append("-" * 60)
        for rank, (course, rate) in enumerate(stats["course_dropout_rate"].items(), start=1):
            lines.append(f"{rank}. {course}: {rate}% dropout rate")

        lines.append(
            f"\nHighest Dropout Course: {stats['highest_dropout_course']} "
            f"({stats['highest_dropout_rate']}%)"
        )
        lines.append(
            f"Lowest Dropout Course: {stats['lowest_dropout_course']} "
            f"({stats['lowest_dropout_rate']}%)"
        )

        lines.append("\nDROPOUT REASONS BREAKDOWN")
        lines.append("-" * 60)
        if stats["reason_counts"]:
            sorted_reasons = sorted(
                stats["reason_counts"].items(), key=lambda item: item[1], reverse=True
            )
            for reason, count in sorted_reasons:
                lines.append(f"{reason}: {count} student(s)")
        else:
            lines.append("No dropout records found.")
        lines.append(f"\nMost Common Dropout Reason: {stats['most_common_dropout_reason']}")

        lines.append("\nGENDER DISTRIBUTION")
        lines.append("-" * 60)
        for gender, count in stats["gender_distribution"].items():
            lines.append(f"{gender}: {count} student(s)")

        lines.append("\nCOURSE-WISE ENROLLMENT")
        lines.append("-" * 60)
        for course, count in stats["course_student_count"].items():
            lines.append(f"{course}: {count} student(s)")

        lines.append("\nPAYMENT STATUS DISTRIBUTION")
        lines.append("-" * 60)
        for status, count in stats["payment_distribution"].items():
            lines.append(f"{status}: {count} student(s)")

        lines.append("\nRECOMMENDATIONS")
        lines.append("-" * 60)
        lines.extend(self._generate_recommendations(stats))

        lines.append("\n" + "=" * 60)
        lines.append("End of Report")
        lines.append("=" * 60)

        return "\n".join(lines)

    @staticmethod
    def _generate_recommendations(stats: dict) -> list:
        """
        Produce a short list of human-readable recommendations based
        on the computed statistics. This demonstrates conditional
        logic driven by data rather than hard-coded text.
        """
        recommendations = []

        if stats["dropout_rate"] > 30:
            recommendations.append(
                "- Overall dropout rate is high (>30%). Consider reviewing "
                "course pacing and student support services."
            )
        else:
            recommendations.append(
                "- Overall dropout rate is within an acceptable range, but "
                "continued monitoring is recommended."
            )

        if stats["highest_dropout_course"] != "N/A":
            recommendations.append(
                f"- '{stats['highest_dropout_course']}' has the highest dropout "
                "rate; consider instructor support or curriculum redesign for this course."
            )

        reason = stats["most_common_dropout_reason"]
        reason_advice = {
            "Too Difficult": "Introduce beginner-friendly modules or extra tutoring sessions.",
            "No Time": "Offer flexible, self-paced scheduling options.",
            "Financial Issues": "Consider offering installment payment plans or scholarships.",
            "Lost Interest": "Improve course engagement through interactive content.",
            "Poor Instructor": "Provide instructor training or gather student feedback regularly.",
            "Health Issues": "Allow course pause/resume options for students with health issues.",
            "Technical Problems": "Improve platform reliability and provide technical support.",
            "Job Commitment": "Offer evening/weekend batches for working students.",
        }
        if reason in reason_advice:
            recommendations.append(f"- Since '{reason}' is the most common dropout reason: "
                                    f"{reason_advice[reason]}")

        if stats["avg_attendance"] < 70:
            recommendations.append(
                "- Average attendance is below 70%. Consider attendance "
                "incentives or reminder notifications."
            )

        return recommendations
