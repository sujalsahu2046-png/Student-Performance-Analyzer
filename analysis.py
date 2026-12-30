
import pandas as pd

SUBJECTS = ["Math", "Science", "English", "Computer"]

REQUIRED_COLUMNS = [
    "Student_ID", "Name", "Gender", "Department",
    "Attendance", "Math", "Science", "English", "Computer"
]


def load_data(file_path="data/students.csv"):
    return pd.read_csv(file_path)


def clean_data(df):
    df = df.copy()

    df.columns = df.columns.str.strip()

    missing_columns = [
        col for col in REQUIRED_COLUMNS if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df = df.drop_duplicates(subset="Student_ID")
    df = df.dropna(subset=["Student_ID", "Name", "Department"])

    numeric_columns = ["Attendance"] + SUBJECTS

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df[col] = df[col].fillna(df[col].median())

    df = df.dropna(subset=numeric_columns)

    df["Name"] = df["Name"].astype(str).str.strip()
    df["Department"] = df["Department"].astype(str).str.strip()

    for col in SUBJECTS + ["Attendance"]:
        df[col] = df[col].clip(0, 100)

    return df.reset_index(drop=True)


def assign_grade(avg):
    if avg >= 90:
        return "A+"
    elif avg >= 80:
        return "A"
    elif avg >= 70:
        return "B"
    elif avg >= 60:
        return "C"
    elif avg >= 50:
        return "D"
    else:
        return "F"


def calculate_performance(df):
    df = df.copy()

    df["Total_Marks"] = df[SUBJECTS].sum(axis=1)
    df["Average_Marks"] = df[SUBJECTS].mean(axis=1)
    df["Grade"] = df["Average_Marks"].apply(assign_grade)

    return df


def get_summary(df):
    return {
        "total_students": len(df),
        "average_marks": round(df["Average_Marks"].mean(), 2),
        "highest_marks": round(df["Average_Marks"].max(), 2),
        "lowest_marks": round(df["Average_Marks"].min(), 2),
        "average_attendance": round(df["Attendance"].mean(), 2)
    }


def get_subject_average(df):
    return df[SUBJECTS].mean().round(2)


def get_department_average(df):
    return df.groupby("Department")["Average_Marks"].mean().round(2)
