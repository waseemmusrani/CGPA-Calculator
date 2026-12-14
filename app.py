import streamlit as st

st.set_page_config(
    page_title="FUUAST CGPA Calculator",
    page_icon="🎓",
    layout="wide",
)

# Editable starter scale. Confirm the official scale with FUUAST.
DEFAULT_SCALE = {
    "A": 4.00,
    "B+": 3.50,
    "B": 3.00,
    "C+": 2.50,
    "C": 2.00,
    "D": 1.50,
    "F": 0.00,
}
st.markdown(
    """
    <style>
    .stApp {background-color: #f7f9fc;}
    .hero {
        padding: 1.5rem 1.7rem;
        border-radius: 16px;
        background: linear-gradient(120deg, #063b32, #087f5b);
        color: white;
        margin-bottom: 1.2rem;
    }
    .hero h1 {color: white; margin: 0 0 .35rem 0;}
    .hero p {color: #e7fff5; margin: 0;}
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e7edf2;
        padding: 14px;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>🎓 FUUAST CGPA Calculator</h1>
      <p>Calculate semester GPA and cumulative CGPA — no API key or internet-based AI required.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("⚙️ Grading scale")
    st.caption("Edit grade points to match your department's official grading policy.")
    st.warning(
        "These are starter values, not verified official FUUAST grading rules. "
        "Confirm the current scale with your department."
    )
    grade_scale = {}
    for grade, points in DEFAULT_SCALE.items():
        grade_scale[grade] = st.number_input(
            f"{grade} grade points",
            min_value=0.0,
            max_value=4.0,
            value=float(points),
            step=0.1,
            key=f"scale_{grade}",
        )

st.subheader("1. Student information")
name_col, roll_col, program_col = st.columns(3)
with name_col:
    student_name = st.text_input("Student name (optional)")
with roll_col:
    roll_number = st.text_input("Roll number (optional)")
with program_col:
    program = st.text_input("Degree / department", placeholder="e.g. BS Computer Science")

st.subheader("2. Previous academic record")
prev_col1, prev_col2 = st.columns(2)
with prev_col1:
    previous_cgpa = st.number_input(
        "Previous CGPA",
        min_value=0.0,
        max_value=4.0,
        value=0.0,
        step=0.01,
        help="For a first semester, leave this at 0.",
    )
with prev_col2:
    previous_credits = st.number_input(
        "Previously completed credit hours",
        min_value=0.0,
        max_value=300.0,
        value=0.0,
