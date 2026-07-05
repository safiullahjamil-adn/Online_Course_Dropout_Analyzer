"""
main.py
-------
Entry point of the Online Course Dropout Analyzer application.

This module defines the CourseDropoutApp class, a Tkinter/ttk desktop
GUI that ties together the dataset generator, analysis engine, and
visualization module into a single cohesive application.

Run with:
    python main.py
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import pandas as pd

from utils import (
    COURSES,
    DROPOUT_REASONS,
    PAYMENT_STATUSES,
    COMPLETION_STATUSES,
    GENDERS,
    DATA_FILE_NAME,
    REPORT_FILE_NAME,
    COLOR_PRIMARY,
    COLOR_SECONDARY,
    COLOR_BACKGROUND,
    COLOR_SUCCESS,
    COLOR_DANGER,
    COLOR_TEXT,
    COLOR_WHITE,
    resource_path,
)
from dataset_generator import generate_dataset
from analysis import DropoutAnalyzer, DatasetError
from visualization import Visualizer


class CourseDropoutApp:
    """
    Main application class. Holds a reference to the Tkinter root
    window and builds every tab/widget of the GUI. Delegates the
    actual data work to DropoutAnalyzer and Visualizer so this class
    stays focused on presentation logic.
    """

    def __init__(self, root: tk.Tk):
        self.root = root
        self.analyzer = DropoutAnalyzer()
        self.current_file_path = None

        self._configure_root()
        self._configure_styles()
        self._build_layout()

    # ==================================================================
    # SETUP
    # ==================================================================

    def _configure_root(self):
        self.root.title("Online Course Dropout Analyzer")
        self.root.geometry("1080x680")
        self.root.minsize(950, 620)
        self.root.configure(bg=COLOR_BACKGROUND)

    def _configure_styles(self):
        style = ttk.Style()
        # "clam" theme renders custom colors more reliably across platforms.
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background=COLOR_BACKGROUND)
        style.configure(
            "Header.TFrame", background=COLOR_PRIMARY
        )
        style.configure(
            "Header.TLabel",
            background=COLOR_PRIMARY,
            foreground=COLOR_WHITE,
            font=("Segoe UI", 18, "bold"),
        )
        style.configure(
            "SubHeader.TLabel",
            background=COLOR_PRIMARY,
            foreground="#D6EAF8",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Card.TLabelframe",
            background=COLOR_WHITE,
            borderwidth=1,
            relief="solid",
        )
        style.configure(
            "Card.TLabelframe.Label",
            background=COLOR_WHITE,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 10, "bold"),
        )
        style.configure(
            "Stat.TLabel",
            background=COLOR_WHITE,
            foreground=COLOR_TEXT,
            font=("Segoe UI", 10),
        )
        style.configure(
            "StatValue.TLabel",
            background=COLOR_WHITE,
            foreground=COLOR_SECONDARY,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure(
            "Action.TButton",
            font=("Segoe UI", 10, "bold"),
            padding=8,
        )
        style.configure("TNotebook", background=COLOR_BACKGROUND)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=(14, 6))
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        style.configure("Treeview", rowheight=24, font=("Segoe UI", 9))
        style.configure("StatusBar.TLabel", background="#DDE3E6", foreground=COLOR_TEXT,
                         font=("Segoe UI", 9))

    def _build_layout(self):
        self._build_header()
        self._build_home_toolbar()
        self._build_notebook()
        self._build_status_bar()

    # ==================================================================
    # HEADER
    # ==================================================================

    def _build_header(self):
        header = ttk.Frame(self.root, style="Header.TFrame")
        header.pack(fill="x", side="top")

        title_label = ttk.Label(
            header, text="Online Course Dropout Analyzer", style="Header.TLabel"
        )
        title_label.pack(side="left", padx=20, pady=(14, 2))

        subtitle_label = ttk.Label(
            header,
            text="Student Churn Analysis for Online Learning Platforms",
            style="SubHeader.TLabel",
        )
        subtitle_label.pack(side="left", padx=6, pady=(0, 12), anchor="s")

    # ==================================================================
    # HOME TOOLBAR (Load / Analyze / Visualize / Export / Reset / Exit)
    # ==================================================================

    def _build_home_toolbar(self):
        toolbar = ttk.Frame(self.root)
        toolbar.pack(fill="x", padx=15, pady=10)

        buttons = [
            ("📂 Load Dataset", self.on_load_dataset),
            ("📊 Analyze Data", self.on_analyze_data),
            ("📈 Visualizations", self.on_open_visualizations),
            ("📄 Export Report", self.on_export_report),
            ("♻ Reset", self.on_reset),
            ("⏹ Exit", self.on_exit),
        ]
        for text, command in buttons:
            btn = ttk.Button(toolbar, text=text, style="Action.TButton", command=command)
            btn.pack(side="left", padx=5)

        # A progress bar gives visual feedback during longer operations
        # such as loading a large CSV file or generating a report.
        self.progress_bar = ttk.Progressbar(
            toolbar, mode="determinate", length=180
        )
        self.progress_bar.pack(side="right", padx=10)

    # ==================================================================
    # NOTEBOOK (TABS)
    # ==================================================================

    def _build_notebook(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        self.overview_tab = ttk.Frame(self.notebook)
        self.filter_tab = ttk.Frame(self.notebook)
        self.reasons_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.overview_tab, text="  Overview & Statistics  ")
        self.notebook.add(self.filter_tab, text="  Search & Filter  ")
        self.notebook.add(self.reasons_tab, text="  Dropout Reasons  ")

        self._build_overview_tab()
        self._build_filter_tab()
        self._build_reasons_tab()

    # ------------------------------------------------------------------
    # Overview & Statistics tab
    # ------------------------------------------------------------------

    def _build_overview_tab(self):
        container = ttk.Frame(self.overview_tab)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # Left column: key statistic "cards".
        left_frame = ttk.Frame(container)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        stats_card = ttk.LabelFrame(
            left_frame, text="Key Statistics", style="Card.TLabelframe"
        )
        stats_card.pack(fill="both", expand=True)

        self.stat_labels = {}
        stat_keys = [
            ("Total Students", "total_students"),
            ("Completed Students", "total_completed"),
            ("Dropped Students", "total_dropped"),
            ("Completion Rate", "completion_rate"),
            ("Dropout Rate", "dropout_rate"),
            ("Highest Dropout Course", "highest_dropout_course"),
            ("Lowest Dropout Course", "lowest_dropout_course"),
            ("Most Common Dropout Reason", "most_common_dropout_reason"),
            ("Average Attendance", "avg_attendance"),
            ("Average Quiz Score", "avg_quiz_average"),
            ("Average Assignment Score", "avg_assignment_average"),
        ]
        for row, (label_text, key) in enumerate(stat_keys):
            label = ttk.Label(stats_card, text=f"{label_text}:", style="Stat.TLabel")
            label.grid(row=row, column=0, sticky="w", padx=12, pady=6)

            value_label = ttk.Label(stats_card, text="--", style="StatValue.TLabel")
            value_label.grid(row=row, column=1, sticky="w", padx=12, pady=6)
            self.stat_labels[key] = value_label

        stats_card.columnconfigure(1, weight=1)

        # Right column: course-wise dropout rate table + distribution info.
        right_frame = ttk.Frame(container)
        right_frame.pack(side="left", fill="both", expand=True)

        course_card = ttk.LabelFrame(
            right_frame, text="Course-wise Dropout Rate", style="Card.TLabelframe"
        )
        course_card.pack(fill="both", expand=True, pady=(0, 10))

        columns = ("course", "students", "dropout_rate")
        self.course_tree = ttk.Treeview(
            course_card, columns=columns, show="headings", height=8
        )
        self.course_tree.heading("course", text="Course")
        self.course_tree.heading("students", text="Total Students")
        self.course_tree.heading("dropout_rate", text="Dropout Rate (%)")
        self.course_tree.column("course", width=170)
        self.course_tree.column("students", width=110, anchor="center")
        self.course_tree.column("dropout_rate", width=130, anchor="center")
        self.course_tree.pack(fill="both", expand=True, padx=8, pady=8)

        distribution_card = ttk.LabelFrame(
            right_frame, text="Gender & Payment Distribution", style="Card.TLabelframe"
        )
        distribution_card.pack(fill="both", expand=True)

        self.distribution_text = tk.Text(
            distribution_card, height=6, wrap="word", font=("Segoe UI", 9),
            bg=COLOR_WHITE, relief="flat",
        )
        self.distribution_text.pack(fill="both", expand=True, padx=8, pady=8)
        self.distribution_text.configure(state="disabled")

    # ------------------------------------------------------------------
    # Search & Filter tab
    # ------------------------------------------------------------------

    def _build_filter_tab(self):
        container = ttk.Frame(self.filter_tab)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        filter_bar = ttk.LabelFrame(container, text="Filter Criteria", style="Card.TLabelframe")
        filter_bar.pack(fill="x", pady=(0, 10))

        self.filter_vars = {}
        filter_definitions = [
            ("Course", "course", ["All"] + COURSES),
            ("Gender", "gender", ["All"] + GENDERS),
            ("Completion Status", "completion_status", ["All"] + COMPLETION_STATUSES),
            ("Dropout Reason", "dropout_reason", ["All"] + DROPOUT_REASONS + ["N/A"]),
            ("Payment Status", "payment_status", ["All"] + PAYMENT_STATUSES),
        ]

        for index, (label_text, key, options) in enumerate(filter_definitions):
            col_label = ttk.Label(filter_bar, text=label_text, style="Stat.TLabel",
                                   background=COLOR_BACKGROUND)
            col_label.grid(row=0, column=index, padx=8, pady=(8, 2), sticky="w")

            var = tk.StringVar(value="All")
            combo = ttk.Combobox(
                filter_bar, textvariable=var, values=options, state="readonly", width=17
            )
            combo.grid(row=1, column=index, padx=8, pady=(0, 8), sticky="w")
            self.filter_vars[key] = var

        apply_btn = ttk.Button(
            filter_bar, text="Apply Filter", style="Action.TButton",
            command=self.on_apply_filter,
        )
        apply_btn.grid(row=1, column=len(filter_definitions), padx=10)

        clear_btn = ttk.Button(
            filter_bar, text="Clear Filter", style="Action.TButton",
            command=self.on_clear_filter,
        )
        clear_btn.grid(row=1, column=len(filter_definitions) + 1, padx=(0, 10))

        # Results table with vertical + horizontal scrollbars.
        results_card = ttk.LabelFrame(container, text="Filtered Results", style="Card.TLabelframe")
        results_card.pack(fill="both", expand=True)

        tree_frame = ttk.Frame(results_card)
        tree_frame.pack(fill="both", expand=True, padx=8, pady=8)

        columns = (
            "Student_ID", "Student_Name", "Age", "Gender", "Course_Name",
            "Completion_Status", "Dropout", "Dropout_Reason", "Attendance",
            "Payment_Status",
        )
        self.filter_tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        for col in columns:
            self.filter_tree.heading(col, text=col.replace("_", " "))
            self.filter_tree.column(col, width=105, anchor="center")

        v_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.filter_tree.yview)
        h_scroll = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.filter_tree.xview)
        self.filter_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.filter_tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        self.filter_result_label = ttk.Label(
            results_card, text="No results yet.", style="Stat.TLabel", background=COLOR_WHITE
        )
        self.filter_result_label.pack(anchor="w", padx=8, pady=(0, 6))

    # ------------------------------------------------------------------
    # Dropout Reasons tab
    # ------------------------------------------------------------------

    def _build_reasons_tab(self):
        container = ttk.Frame(self.reasons_tab)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        reasons_card = ttk.LabelFrame(
            container, text="Dropout Reason Breakdown", style="Card.TLabelframe"
        )
        reasons_card.pack(fill="both", expand=True)

        columns = ("reason", "count", "percentage")
        self.reasons_tree = ttk.Treeview(reasons_card, columns=columns, show="headings")
        self.reasons_tree.heading("reason", text="Dropout Reason")
        self.reasons_tree.heading("count", text="Number of Students")
        self.reasons_tree.heading("percentage", text="% of Dropouts")
        self.reasons_tree.column("reason", width=220)
        self.reasons_tree.column("count", width=160, anchor="center")
        self.reasons_tree.column("percentage", width=140, anchor="center")
        self.reasons_tree.pack(fill="both", expand=True, padx=8, pady=8)

    # ==================================================================
    # STATUS BAR
    # ==================================================================

    def _build_status_bar(self):
        self.status_var = tk.StringVar(
            value="Ready. Load a dataset to begin, or click 'Load Dataset' to auto-generate one."
        )
        status_bar = ttk.Label(
            self.root, textvariable=self.status_var, style="StatusBar.TLabel",
            anchor="w", padding=(10, 4),
        )
        status_bar.pack(fill="x", side="bottom")

    def set_status(self, message: str):
        self.status_var.set(message)

    # ==================================================================
    # BUTTON HANDLERS
    # ==================================================================

    def on_load_dataset(self):
        """
        Prompt the user to choose a CSV file. If they cancel, offer to
        auto-generate a realistic dataset instead.
        """
        file_path = filedialog.askopenfilename(
            title="Select Course Dataset (CSV)",
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")],
        )

        if not file_path:
            # No file selected -- ask if they'd like an auto-generated dataset.
            generate = messagebox.askyesno(
                "No File Selected",
                "No file was selected. Would you like to auto-generate "
                "a realistic sample dataset (course_data.csv) instead?",
            )
            if not generate:
                self.set_status("Load cancelled.")
                return
            file_path = resource_path(DATA_FILE_NAME)
            try:
                self.progress_bar["value"] = 30
                self.root.update_idletasks()
                generate_dataset(output_path=file_path)
                self.progress_bar["value"] = 70
                self.root.update_idletasks()
            except Exception as exc:  # noqa: BLE001
                messagebox.showerror("Generation Error", f"Failed to generate dataset:\n{exc}")
                self.progress_bar["value"] = 0
                return

        try:
            self.progress_bar["value"] = 40
            self.root.update_idletasks()
            self.analyzer.load_data(file_path)
            self.current_file_path = file_path
            self.progress_bar["value"] = 100
            self.root.update_idletasks()
        except DatasetError as exc:
            messagebox.showerror("Dataset Error", str(exc))
            self.set_status("Failed to load dataset.")
            self.progress_bar["value"] = 0
            return
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Unexpected Error", f"Could not load file:\n{exc}")
            self.progress_bar["value"] = 0
            return

        record_count = len(self.analyzer.dataframe)
        messagebox.showinfo(
            "Dataset Loaded",
            f"Successfully loaded {record_count} student records from:\n{file_path}",
        )
        self.set_status(f"Dataset loaded: {os.path.basename(file_path)} ({record_count} records).")
        self.root.after(600, lambda: self.progress_bar.configure(value=0))

    def on_analyze_data(self):
        if not self.analyzer.has_data():
            messagebox.showwarning(
                "No Data Loaded", "Please load a dataset before running the analysis."
            )
            return

        try:
            self.progress_bar["value"] = 50
            self.root.update_idletasks()
            stats = self.analyzer.run_full_analysis()
            self.progress_bar["value"] = 100
            self.root.update_idletasks()
        except DatasetError as exc:
            messagebox.showerror("Analysis Error", str(exc))
            self.progress_bar["value"] = 0
            return

        self._refresh_overview_tab(stats)
        self._refresh_reasons_tab(stats)
        self.set_status("Analysis complete. Statistics updated below.")
        self.notebook.select(self.overview_tab)
        self.root.after(600, lambda: self.progress_bar.configure(value=0))

    def on_open_visualizations(self):
        if not self.analyzer.has_data():
            messagebox.showwarning(
                "No Data Loaded", "Please load a dataset before viewing visualizations."
            )
            return
        if not self.analyzer.statistics:
            messagebox.showwarning(
                "No Analysis Found",
                "Please click 'Analyze Data' before opening visualizations.",
            )
            return

        try:
            visualizer = Visualizer(self.analyzer.dataframe, self.analyzer.statistics)
            visualizer.plot_all()
            self.set_status("Charts opened in separate windows.")
        except DatasetError as exc:
            messagebox.showerror("Visualization Error", str(exc))
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Unexpected Error", f"Could not generate charts:\n{exc}")

    def on_export_report(self):
        if not self.analyzer.statistics:
            messagebox.showwarning(
                "No Analysis Found",
                "Please run 'Analyze Data' before exporting a report.",
            )
            return

        try:
            report_text = self.analyzer.build_report_text()
        except DatasetError as exc:
            messagebox.showerror("Export Error", str(exc))
            return

        save_path = filedialog.asksaveasfilename(
            title="Export Analysis Report",
            defaultextension=".txt",
            initialfile=REPORT_FILE_NAME,
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
        )
        if not save_path:
            self.set_status("Export cancelled.")
            return

        try:
            with open(save_path, "w", encoding="utf-8") as report_file:
                report_file.write(report_text)
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Export Error", f"Failed to save report:\n{exc}")
            return

        messagebox.showinfo("Report Exported", f"Report successfully saved to:\n{save_path}")
        self.set_status(f"Report exported to {os.path.basename(save_path)}.")

    def on_apply_filter(self):
        if not self.analyzer.has_data():
            messagebox.showwarning("No Data Loaded", "Please load a dataset first.")
            return

        criteria = {key: var.get() for key, var in self.filter_vars.items()}
        try:
            filtered_df = self.analyzer.filter_records(**criteria)
        except DatasetError as exc:
            messagebox.showerror("Filter Error", str(exc))
            return

        # Clear previous rows.
        for row in self.filter_tree.get_children():
            self.filter_tree.delete(row)

        columns = self.filter_tree["columns"]
        for _, record in filtered_df.iterrows():
            values = [record.get(col, "") for col in columns]
            self.filter_tree.insert("", "end", values=values)

        self.filter_result_label.configure(
            text=f"{len(filtered_df)} record(s) match the selected filters."
        )
        self.set_status(f"Filter applied: {len(filtered_df)} matching record(s).")

    def on_clear_filter(self):
        for var in self.filter_vars.values():
            var.set("All")
        for row in self.filter_tree.get_children():
            self.filter_tree.delete(row)
        self.filter_result_label.configure(text="No results yet.")
        self.set_status("Filters cleared.")

    def on_reset(self):
        confirm = messagebox.askyesno(
            "Reset Application",
            "This will clear the loaded dataset and all analysis results. Continue?",
        )
        if not confirm:
            return

        self.analyzer = DropoutAnalyzer()
        self.current_file_path = None

        # Reset statistic labels.
        for value_label in self.stat_labels.values():
            value_label.configure(text="--")

        # Clear treeviews.
        for row in self.course_tree.get_children():
            self.course_tree.delete(row)
        for row in self.filter_tree.get_children():
            self.filter_tree.delete(row)
        for row in self.reasons_tree.get_children():
            self.reasons_tree.delete(row)

        self.distribution_text.configure(state="normal")
        self.distribution_text.delete("1.0", tk.END)
        self.distribution_text.configure(state="disabled")

        self.filter_result_label.configure(text="No results yet.")
        self.progress_bar["value"] = 0
        self.set_status("Application reset. Load a dataset to begin again.")

    def on_exit(self):
        confirm = messagebox.askyesno("Exit Application", "Are you sure you want to exit?")
        if confirm:
            self.root.destroy()

    # ==================================================================
    # UI REFRESH HELPERS
    # ==================================================================

    def _refresh_overview_tab(self, stats: dict):
        # Update key statistic value labels.
        for key, value_label in self.stat_labels.items():
            value = stats.get(key, "--")
            if key in ("completion_rate", "dropout_rate", "avg_attendance",
                       "avg_quiz_average", "avg_assignment_average"):
                value = f"{value}%" if "rate" in key or "attendance" in key else value
            value_label.configure(text=str(value))

        # Highlight dropout rate in red / completion rate in green for clarity.
        self.stat_labels["dropout_rate"].configure(foreground=COLOR_DANGER)
        self.stat_labels["completion_rate"].configure(foreground=COLOR_SUCCESS)

        # Populate course-wise dropout rate table.
        for row in self.course_tree.get_children():
            self.course_tree.delete(row)

        course_counts = stats["course_student_count"]
        for course, rate in stats["course_dropout_rate"].items():
            total_in_course = course_counts.get(course, 0)
            self.course_tree.insert("", "end", values=(course, total_in_course, f"{rate}%"))

        # Populate gender / payment distribution summary text box.
        self.distribution_text.configure(state="normal")
        self.distribution_text.delete("1.0", tk.END)

        lines = ["Gender Distribution:"]
        for gender, count in stats["gender_distribution"].items():
            lines.append(f"   • {gender}: {count} student(s)")

        lines.append("\nPayment Status Distribution:")
        for status, count in stats["payment_distribution"].items():
            lines.append(f"   • {status}: {count} student(s)")

        self.distribution_text.insert("1.0", "\n".join(lines))
        self.distribution_text.configure(state="disabled")

    def _refresh_reasons_tab(self, stats: dict):
        for row in self.reasons_tree.get_children():
            self.reasons_tree.delete(row)

        reason_counts = stats["reason_counts"]
        total_dropped = stats["total_dropped"] or 1  # avoid ZeroDivisionError
        sorted_reasons = sorted(
            reason_counts.items(), key=lambda item: item[1], reverse=True
        )
        for reason, count in sorted_reasons:
            pct = round((count / total_dropped) * 100, 2)
            self.reasons_tree.insert("", "end", values=(reason, count, f"{pct}%"))


def main():
    """Application entry point."""
    root = tk.Tk()
    app = CourseDropoutApp(root)  # noqa: F841 - keep reference alive
    root.mainloop()


if __name__ == "__main__":
    main()
