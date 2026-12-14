
import streamlit as st

st.set_page_config(
    page_title="FUUAST CGPA Calculator",
    page_icon="🎓",
    layout="wide"
)

# FUUAST Grading System
DEFAULT_SCALE = {
    "A": 4.00,
    "B+": 3.50,
    "B": 3.00,
    "C+": 2.50,
    "C": 2.00,
    "D": 1.50,
    "F": 0.00
}

st.title("🎓 FUUAST CGPA Calculator")
st.write("Calculate your Semester GPA and Overall CGPA easily.")

# Sidebar grading settings
with st.sidebar:
    st.header("Grading System")
    st.info("You can edit grade points if required.")

    grade_scale = {}

    for grade, points in DEFAULT_SCALE.items():
        grade_scale[grade] = st.number_input(
            f"{grade} Grade Points",
            min_value=0.0,
            max_value=4.0,
            value=float(points),
            step=0.1
        )

# Student Information
st.header("1. Student Information")

col1, col2, col3 = st.columns(3)

with col1:
    student_name = st.text_input("Student Name")

with col2:
    roll_number = st.text_input("Roll Number")

with col3:
    program = st.text_input("Degree / Department")

# Previous Record
st.header("2. Previous Academic Record")

col1, col2 = st.columns(2)

with col1:
    previous_cgpa = st.number_input(
        "Previous CGPA",
        min_value=0.0,
        max_value=4.0,
        value=0.0,
        step=0.01
    )

with col2:
    previous_credits = st.number_input(
        "Previously Completed Credit Hours",
        min_value=0.0,
        max_value=300.0,
        value=0.0,
        step=1.0
    )

# Course Management
st.header("3. Current Semester Courses")

if "courses" not in st.session_state:
    st.session_state.courses = [
        {"name": "Course 1", "credits": 3.0, "grade": "A"},
        {"name": "Course 2", "credits": 3.0, "grade": "B+"},
        {"name": "Course 3", "credits": 3.0, "grade": "B"}
    ]

updated_courses = []

for i, course in enumerate(st.session_state.courses):

    st.subheader(f"Course {i + 1}")

    col1, col2, col3, col4 = st.columns([3, 1.5, 1.5, 0.7])

    with col1:
        name = st.text_input(
            "Course Name",
            value=course["name"],
            key=f"name_{i}"
        )

    with col2:
        credits = st.number_input(
            "Credit Hours",
            min_value=0.5,
            max_value=10.0,
            value=float(course["credits"]),
            step=0.5,
            key=f"credits_{i}"
        )

    with col3:
        grade = st.selectbox(
            "Grade",
            options=list(DEFAULT_SCALE.keys()),
            index=list(DEFAULT_SCALE.keys()).index(course["grade"]),
            key=f"grade_{i}"
        )

    with col4:
        st.write("")
        st.write("")
        remove = st.button("❌", key=f"remove_{i}")

    if not remove:
        updated_courses.append({
            "name": name,
            "credits": credits,
            "grade": grade
        })

st.session_state.courses = updated_courses

col1, col2 = st.columns(2)

with col1:
    if st.button("➕ Add Course"):
        st.session_state.courses.append({
            "name": f"Course {len(st.session_state.courses) + 1}",
            "credits": 3.0,
            "grade": "A"
        })
        st.rerun()

with col2:
    if st.button("Reset Courses"):
        st.session_state.courses = []
        st.rerun()

# GPA and CGPA Calculation
st.divider()

if st.button("🧮 Calculate GPA & CGPA", type="primary"):

    courses = st.session_state.courses

    if not courses:
        st.error("Please add at least one course.")

    elif previous_credits > 0 and previous_cgpa == 0:
        st.error("Please enter your previous CGPA.")

    else:

        total_semester_credits = sum(
            c["credits"] for c in courses
        )

        total_quality_points = sum(
            c["credits"] * grade_scale[c["grade"]]
            for c in courses
        )

        semester_gpa = (
            total_quality_points / total_semester_credits
            if total_semester_credits > 0 else 0
        )

        total_credits = previous_credits + total_semester_credits

        cumulative_quality_points = (
            previous_cgpa * previous_credits
            + total_quality_points
        )

        cgpa = (
            cumulative_quality_points / total_credits
            if total_credits > 0 else 0
        )

        st.session_state.results = {
            "semester_gpa": semester_gpa,
            "cgpa": cgpa,
            "semester_credits": total_semester_credits,
            "total_credits": total_credits,
            "quality_points": total_quality_points
        }

# Display Results
if "results" in st.session_state:

    result = st.session_state.results

    st.divider()
    st.header("📊 Your Academic Results")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Semester GPA",
        f"{result['semester_gpa']:.2f} / 4.00"
    )

    col2.metric(
        "Overall CGPA",
        f"{result['cgpa']:.2f} / 4.00"
    )

    col3.metric(
        "Semester Credits",
        result["semester_credits"]
    )

    col4.metric(
        "Total Credits",
        result["total_credits"]
    )

    st.progress(
        min(result["cgpa"] / 4.0, 1.0)
    )

    st.subheader("Course-wise Results")

    table_data = []

    for course in st.session_state.courses:

        points = grade_scale[course["grade"]]

        table_data.append({
            "Course": course["name"],
            "Credit Hours": course["credits"],
            "Grade": course["grade"],
            "Grade Points": points,
            "Quality Points": course["credits"] * points
        })

    st.dataframe(
        table_data,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Student Information")

    st.write(f"**Name:** {student_name or 'Not Provided'}")
    st.write(f"**Roll Number:** {roll_number or 'Not Provided'}")
    st.write(f"**Program:** {program or 'Not Provided'}")

    if result["cgpa"] >= 3.5:
        st.success("Excellent Academic Performance! 🎉")

    elif result["cgpa"] >= 3.0:
        st.success("Good Academic Performance!")

    elif result["cgpa"] >= 2.0:
        st.info("Keep working hard to improve your CGPA.")

    else:
        st.warning("Focus more on your studies.")

st.divider()

st.caption(
    "FUUAST CGPA Calculator | API-Free Version | "
    "Verify grade-point values with official university policy."
)
