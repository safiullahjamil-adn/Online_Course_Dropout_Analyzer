# Online Course Dropout Analyzer

A desktop application built with **Python** and **Tkinter** that analyzes
online course enrollment data to identify dropout patterns, common
dropout reasons, and course-wise student churn — helping educational
institutes make data-informed decisions to improve student retention.

---

## 📋 Project Description

Online learning platforms often struggle with high student dropout
rates, but rarely have an easy way to *see* where and why students are
leaving. **Online Course Dropout Analyzer** solves this by loading
student enrollment records (from a CSV file) and producing:

- Clear, categorized statistics (completion rate, dropout rate, etc.)
- Course-by-course dropout comparisons
- A breakdown of the most common dropout reasons
- Interactive charts for visual analysis
- A searchable/filterable student record table
- An exportable, ready-to-share text report with recommendations

The project is a **student-churn analysis tool**, and was built as an
**Intermediate-level Python project** demonstrating Object-Oriented
Programming, file handling, data analysis with Pandas/NumPy, chart
generation with Matplotlib, and a polished Tkinter GUI.

---

## ✨ Features

- **Home screen toolbar** — Load Dataset, Analyze Data, Visualizations,
  Export Report, Reset, and Exit, all in one click.
- **Automatic dataset generation** — if no CSV is supplied, a realistic
  synthetic dataset of 400–500 student records is generated automatically.
- **Full statistical analysis**, including:
  - Total / Completed / Dropped student counts
  - Completion rate & Dropout rate
  - Highest & Lowest dropout courses
  - Most common dropout reason
  - Average attendance, quiz score, and assignment score
  - Gender distribution
  - Course-wise student count
  - Payment status distribution
- **Six interactive Matplotlib charts**, each opening in its own window:
  1. Bar Chart — Dropout Rate by Course
  2. Pie Chart — Dropout Reasons
  3. Bar Chart — Course Enrollment
  4. Pie Chart — Completion vs Dropout
  5. Histogram — Attendance Distribution
  6. Line Chart — Completion Percentage Trend
- **Search & Filter tab** — filter student records by Course, Gender,
  Completion Status, Dropout Reason, and Payment Status, displayed in a
  scrollable Treeview table.
- **Dropout Reasons tab** — ranked breakdown of every dropout reason
  with count and percentage.
- **Exportable analysis report** (`analysis_report.txt`) containing all
  statistics, course rankings, dropout reasons, and data-driven
  recommendations.
- **Robust error handling** for missing files, invalid/empty CSVs,
  malformed values, and out-of-order actions (e.g. visualizing before
  analyzing).
- **Modern, professional GUI** built entirely with `ttk` widgets —
  Frames, Labels, Buttons, Treeview, Scrollbars, Combobox, Notebook
  tabs, a Progress Bar, and a Status Bar.

---

## 🛠 Technologies Used

| Technology   | Purpose                                  |
|--------------|-------------------------------------------|
| Python 3     | Core programming language                |
| Tkinter/ttk  | Desktop GUI framework                    |
| Pandas       | Data loading, cleaning, and analysis     |
| NumPy        | Numeric computations (averages, etc.)    |
| Matplotlib   | Chart / graph generation                 |
| CSV module   | Synthetic dataset generation             |

---

## 📁 Folder Structure

```
Online_Course_Dropout_Analyzer/
│
├── main.py                # Tkinter GUI application (entry point)
├── dataset_generator.py   # Generates a realistic synthetic dataset
├── analysis.py            # DropoutAnalyzer class (statistics engine)
├── visualization.py       # Visualizer class (Matplotlib charts)
├── utils.py                # Shared constants & helper functions
├── course_data.csv        # Sample generated dataset (~450 records)
├── analysis_report.txt    # Sample exported analysis report
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation (this file)
└── screenshots/           # Application screenshots
```

---

## ⚙️ Installation

1. **Ensure Python 3.9+ is installed** on your system (Windows/macOS/Linux).
   Tkinter ships with the standard Python installer on Windows, so no
   extra installation is normally required for the GUI.

2. **Clone or download** this project folder to your computer.

3. **Install the required libraries** using pip:

   ```bash
   pip install -r requirements.txt
   ```

### Required Libraries

```
pandas
numpy
matplotlib
```

---

## ▶️ How to Run

1. Open a terminal / command prompt inside the project folder.
2. Run the application:

   ```bash
   python main.py
   ```

3. On the Home toolbar:
   - Click **Load Dataset** to select an existing CSV file, or choose
     "Yes" when prompted to auto-generate a realistic sample dataset.
   - Click **Analyze Data** to compute all statistics.
   - Click **Visualizations** to open all six charts in separate windows.
   - Use the **Search & Filter** tab to explore specific student records.
   - Click **Export Report** to save `analysis_report.txt` anywhere on
     your computer.
   - Click **Reset** to clear all data and start over, or **Exit** to
     close the application.

> 💡 You can also regenerate the sample dataset independently by running:
> ```bash
> python dataset_generator.py
> ```

---

## 🖼 Screenshots

Screenshots of the running application (Home screen, Overview tab,
Search & Filter tab, and sample charts) are provided in the
`screenshots/` folder.

---

## 🚀 Future Improvements

- Add support for exporting the analysis report as PDF or Excel.
- Add a login/role system for admins vs. instructors.
- Support database connectivity (SQLite/MySQL) instead of CSV-only input.
- Add predictive analytics (e.g. a simple ML model to predict dropout risk).
- Allow multi-dataset comparison (e.g. semester-over-semester trends).
- Add dark mode / theme switching to the GUI.

---

## 🤖 How AI Was Used

AI (an LLM assistant) was used strictly as a **learning and debugging
aid** during this project — for example, to understand specific Tkinter
widget behaviors, clarify Pandas/NumPy syntax, and help debug errors
encountered while coding. The overall project design, feature planning,
data analysis logic, and understanding of how each module works were
done independently, and the author is able to explain and defend every
part of the code during a viva/demonstration.

---

## 📄 License

This project was created for academic/educational purposes.
