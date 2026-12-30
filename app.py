
import streamlit as st
import pandas as pd
import plotly.express as px

from analysis import (
    load_data,
    clean_data,
    calculate_performance,
    get_summary,
    get_subject_average,
    get_department_average
)

# Page configuration
st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="🎓",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
[data-testid="stMetric"] {
    background-color: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
h1 {
    color: #183153;
}
</style>
""", unsafe_allow_html=True)

# Header
st.title("🎓 Student Performance Analyzer")
st.caption("HCL Data Engineering Project | Academic Analytics Dashboard")

st.divider()

# Dataset loading
st.sidebar.header("Dataset Settings")

uploaded_file = st.sidebar.file_uploader(
    "Upload Student CSV Dataset",
    type=["csv"]
)

try:
    if uploaded_file is not None:
        raw_data = pd.read_csv(uploaded_file)
    else:
        raw_data = load_data()

    original_count = len(raw_data)

    df = clean_data(raw_data)
    df = calculate_performance(df)

except Exception as e:
    st.error(f"Unable to load dataset: {e}")
    st.stop()

# Filters
st.sidebar.subheader("Filters")

departments = ["All"] + sorted(
    df["Department"].dropna().unique().tolist()
)

selected_department = st.sidebar.selectbox(
    "Select Department",
    departments
)

if selected_department != "All":
    df = df[df["Department"] == selected_department]

genders = ["All"] + sorted(
    df["Gender"].dropna().unique().tolist()
)

selected_gender = st.sidebar.selectbox(
    "Select Gender",
    genders
)

if selected_gender != "All":
    df = df[df["Gender"] == selected_gender]

if df.empty:
    st.warning("No students found for the selected filters.")
    st.stop()

# Summary metrics
summary = get_summary(df)

st.subheader("📊 Performance Overview")

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Students", summary["total_students"])
c2.metric("Average Marks", f'{summary["average_marks"]:.2f}')
c3.metric("Highest Average", f'{summary["highest_marks"]:.2f}')
c4.metric("Lowest Average", f'{summary["lowest_marks"]:.2f}')
c5.metric("Attendance", f'{summary["average_attendance"]:.1f}%')

st.divider()

# Subject performance
st.subheader("📚 Subject-wise Performance")

subject_avg = get_subject_average(df)

fig1 = px.bar(
    x=subject_avg.index,
    y=subject_avg.values,
    text=subject_avg.values.round(2),
    title="Average Marks by Subject",
    labels={"x": "Subject", "y": "Average Marks"},
    color=subject_avg.values,
    color_continuous_scale="Blues"
)

fig1.update_layout(yaxis_range=[0, 100])
st.plotly_chart(fig1, use_container_width=True)

# Two-column charts
left, right = st.columns(2)

with left:
    st.subheader("🏢 Department Performance")

    dept_avg = get_department_average(df)

    fig2 = px.bar(
        x=dept_avg.index,
        y=dept_avg.values,
        title="Average Marks by Department",
        labels={"x": "Department", "y": "Average Marks"},
        color=dept_avg.values,
        color_continuous_scale="Viridis"
    )

    st.plotly_chart(fig2, use_container_width=True)

with right:
    st.subheader("🏆 Grade Distribution")

    grade_order = ["A+", "A", "B", "C", "D", "F"]

    grade_counts = (
        df["Grade"]
        .value_counts()
        .reindex(grade_order, fill_value=0)
        .reset_index()
    )

    grade_counts.columns = ["Grade", "Students"]

    fig3 = px.pie(
        grade_counts,
        names="Grade",
        values="Students",
        title="Student Grade Distribution",
        hole=0.4
    )

    st.plotly_chart(fig3, use_container_width=True)

# Attendance analysis
st.subheader("📈 Attendance Analysis")

fig4 = px.scatter(
    df,
    x="Attendance",
    y="Average_Marks",
    color="Department",
    hover_name="Name",
    title="Attendance vs Academic Performance",
    labels={
        "Attendance": "Attendance (%)",
        "Average_Marks": "Average Marks"
    }
)

st.plotly_chart(fig4, use_container_width=True)

# Top performers
st.subheader("🥇 Top Performing Students")

top_students = df.sort_values(
    "Average_Marks", ascending=False
).head(5)

st.dataframe(
    top_students[
        ["Student_ID", "Name", "Department",
         "Average_Marks", "Grade"]
    ],
    use_container_width=True,
    hide_index=True
)

# Complete dataset
st.subheader("📋 Student Records")

st.dataframe(df, use_container_width=True, hide_index=True)

# Download processed dataset
csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    "⬇️ Download Analyzed Dataset",
    data=csv_data,
    file_name="student_performance_report.csv",
    mime="text/csv"
)

# Footer
st.divider()

st.caption(
    "Developed as an academic project for "
    "Fundamentals of Data Engineering | HCL"
)
