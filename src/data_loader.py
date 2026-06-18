"""CSV input and output helpers for the team allocation project.

The course project avoids pandas/numpy, so this module uses only Python's
standard ``csv`` library and plain dictionaries/lists.
"""

import csv


REQUIRED_COLUMNS = [
    "Tutorial Group",
    "Student ID",
    "School",
    "Name",
    "Gender",
    "CGPA",
]


def load_students(csv_path):
    """Read student records from a CSV file and preprocess numeric fields."""
    students = []

    with open(csv_path, mode="r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        _validate_columns(reader.fieldnames)

        for row_number, row in enumerate(reader, start=2):
            student = {}
            for column in REQUIRED_COLUMNS:
                student[column] = row[column].strip()

            try:
                student["CGPA"] = float(student["CGPA"])
            except ValueError as exc:
                raise ValueError(
                    "Invalid CGPA on row {}: {!r}".format(
                        row_number, student["CGPA"]
                    )
                ) from exc

            students.append(student)

    return students


def group_by_tutorial(students):
    """Return a dictionary mapping tutorial group names to student lists."""
    tutorial_groups = {}

    for student in students:
        tutorial_group = student["Tutorial Group"]
        if tutorial_group not in tutorial_groups:
            tutorial_groups[tutorial_group] = []
        tutorial_groups[tutorial_group].append(student)

    return tutorial_groups


def write_assigned_students(students, csv_path):
    """Write assigned student records to CSV with a Team Assigned column."""
    output_columns = REQUIRED_COLUMNS + ["Team Assigned"]

    with open(csv_path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=output_columns)
        writer.writeheader()

        for student in students:
            row = {}
            for column in output_columns:
                value = student.get(column, "")
                if column == "CGPA" and isinstance(value, float):
                    value = "{:.2f}".format(value).rstrip("0").rstrip(".")
                row[column] = value
            writer.writerow(row)


def get_unique_values(students, column_name):
    """Return sorted unique values for a column."""
    return sorted({student[column_name] for student in students})


def _validate_columns(fieldnames):
    if fieldnames is None:
        raise ValueError("CSV file has no header row.")

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in fieldnames
    ]
    if missing_columns:
        raise ValueError(
            "CSV file is missing required columns: {}".format(
                ", ".join(missing_columns)
            )
        )
