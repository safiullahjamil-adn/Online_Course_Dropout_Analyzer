"""
visualization.py
-----------------
Contains the Visualizer class, responsible for generating all
matplotlib charts used by the Online Course Dropout Analyzer.

Each chart is opened in its own separate matplotlib window, as
required by the project specification. Charts are built directly
from the statistics dictionary produced by analysis.DropoutAnalyzer
and/or the raw pandas DataFrame.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analysis import DatasetError


class Visualizer:
    """
    Encapsulates chart-drawing logic. Keeping this separate from the
    GUI (main.py) and the analysis (analysis.py) modules follows the
    Single Responsibility Principle and keeps the codebase modular.
    """

    # A consistent color palette used across every chart for a
    # professional, cohesive look.
    PALETTE = [
        "#2E86C1", "#F39C12", "#C0392B", "#27AE60", "#8E44AD",
        "#16A085", "#D35400", "#2C3E50",
    ]

    def __init__(self, dataframe: pd.DataFrame, statistics: dict):
        if dataframe is None or dataframe.empty:
            raise DatasetError("No dataset available for visualization.")
        if not statistics:
            raise DatasetError("Please run the analysis before viewing charts.")

        self.df = dataframe
        self.stats = statistics

    # ------------------------------------------------------------------
    # CHART 1: Bar Chart - Dropout Rate by Course
    # ------------------------------------------------------------------
    def plot_dropout_rate_by_course(self):
        rates = self.stats["course_dropout_rate"]
        courses = list(rates.keys())
        values = list(rates.values())

        fig, ax = plt.subplots(figsize=(9, 6))
        bars = ax.bar(courses, values, color=self.PALETTE[: len(courses)])
        ax.set_title("Dropout Rate by Course", fontsize=14, fontweight="bold")
        ax.set_xlabel("Course")
        ax.set_ylabel("Dropout Rate (%)")
        ax.set_ylim(0, max(values) + 15 if values else 10)
        plt.xticks(rotation=30, ha="right")

        # Annotate each bar with its percentage value.
        for bar, value in zip(bars, values):
            ax.annotate(
                f"{value}%",
                xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                fontsize=9,
            )

        fig.tight_layout()
        plt.show(block=False)

    # ------------------------------------------------------------------
    # CHART 2: Pie Chart - Dropout Reasons
    # ------------------------------------------------------------------
    def plot_dropout_reasons(self):
        reason_counts = self.stats["reason_counts"]
        if not reason_counts:
            raise DatasetError("There are no dropout records to visualize.")

        labels = list(reason_counts.keys())
        sizes = list(reason_counts.values())

        fig, ax = plt.subplots(figsize=(8, 7))
        ax.pie(
            sizes,
            labels=labels,
            autopct="%1.1f%%",
            colors=self.PALETTE[: len(labels)],
            startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 1},
        )
        ax.set_title("Dropout Reasons Distribution", fontsize=14, fontweight="bold")
        fig.tight_layout()
        plt.show(block=False)

    # ------------------------------------------------------------------
    # CHART 3: Bar Chart - Course Enrollment
    # ------------------------------------------------------------------
    def plot_course_enrollment(self):
        counts = self.stats["course_student_count"]
        courses = list(counts.keys())
        values = list(counts.values())

        fig, ax = plt.subplots(figsize=(9, 6))
        bars = ax.barh(courses, values, color=self.PALETTE[: len(courses)])
        ax.set_title("Course Enrollment (Total Students)", fontsize=14, fontweight="bold")
        ax.set_xlabel("Number of Students")
        ax.invert_yaxis()  # Highest enrollment at the top.

        for bar, value in zip(bars, values):
            ax.annotate(
                str(value),
                xy=(bar.get_width(), bar.get_y() + bar.get_height() / 2),
                xytext=(4, 0),
                textcoords="offset points",
                va="center",
                fontsize=9,
            )

        fig.tight_layout()
        plt.show(block=False)

    # ------------------------------------------------------------------
    # CHART 4: Pie Chart - Completion vs Dropout
    # ------------------------------------------------------------------
    def plot_completion_vs_dropout(self):
        total_completed = self.stats["total_completed"]
        total_dropped = self.stats["total_dropped"]
        total_students = self.stats["total_students"]
        in_progress = max(total_students - total_completed - total_dropped, 0)

        labels = ["Completed", "Dropped", "In Progress"]
        sizes = [total_completed, total_dropped, in_progress]
        colors = ["#27AE60", "#C0392B", "#F39C12"]

        fig, ax = plt.subplots(figsize=(7, 7))
        ax.pie(
            sizes,
            labels=labels,
            autopct="%1.1f%%",
            colors=colors,
            startangle=90,
            wedgeprops={"edgecolor": "white", "linewidth": 1},
        )
        ax.set_title("Completion vs Dropout Overview", fontsize=14, fontweight="bold")
        fig.tight_layout()
        plt.show(block=False)

    # ------------------------------------------------------------------
    # CHART 5: Histogram - Attendance Distribution
    # ------------------------------------------------------------------
    def plot_attendance_distribution(self):
        attendance_values = self.df["Attendance"].astype(float)

        fig, ax = plt.subplots(figsize=(9, 6))
        ax.hist(
            attendance_values,
            bins=20,
            color="#2E86C1",
            edgecolor="white",
        )
        ax.axvline(
            float(np.mean(attendance_values)),
            color="#C0392B",
            linestyle="--",
            linewidth=2,
            label=f"Average: {np.mean(attendance_values):.1f}%",
        )
        ax.set_title("Student Attendance Distribution", fontsize=14, fontweight="bold")
        ax.set_xlabel("Attendance (%)")
        ax.set_ylabel("Number of Students")
        ax.legend()
        fig.tight_layout()
        plt.show(block=False)

    # ------------------------------------------------------------------
    # CHART 6: Line Chart - Completion Percentage (trend across students)
    # ------------------------------------------------------------------
    def plot_completion_percentage_trend(self):
        # Sort by enrollment date to show a meaningful trend over time,
        # then compute a rolling average of completion percentage.
        df_sorted = self.df.copy()
        try:
            df_sorted["Enrollment_Date"] = pd.to_datetime(
                df_sorted["Enrollment_Date"], errors="coerce"
            )
            df_sorted = df_sorted.sort_values("Enrollment_Date")
        except Exception:
            pass  # If dates are malformed, fall back to original order.

        completion_values = df_sorted["Completion_Percentage"].astype(float).reset_index(drop=True)
        rolling_avg = completion_values.rolling(window=15, min_periods=1).mean()

        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(
            completion_values.index,
            completion_values.values,
            color="#BDC3C7",
            alpha=0.6,
            label="Individual Students",
        )
        ax.plot(
            rolling_avg.index,
            rolling_avg.values,
            color="#2E86C1",
            linewidth=2.5,
            label="Rolling Average (15 students)",
        )
        ax.set_title("Completion Percentage Trend", fontsize=14, fontweight="bold")
        ax.set_xlabel("Students (ordered by enrollment date)")
        ax.set_ylabel("Completion Percentage (%)")
        ax.legend()
        fig.tight_layout()
        plt.show(block=False)

    # ------------------------------------------------------------------
    # Convenience method to draw all charts at once.
    # ------------------------------------------------------------------
    def plot_all(self):
        """Render every chart in its own window."""
        self.plot_dropout_rate_by_course()
        self.plot_dropout_reasons()
        self.plot_course_enrollment()
        self.plot_completion_vs_dropout()
        self.plot_attendance_distribution()
        self.plot_completion_percentage_trend()
