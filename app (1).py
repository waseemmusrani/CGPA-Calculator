import os
import streamlit as st
from groq import Groq

# ------------------------------------------------------------
# FUUAST AI-Powered CGPA Calculator
# Run locally: streamlit run app.py
# Google Colab: install requirements.txt, then run Streamlit
# through a tunnel (e.g. Cloudflare Tunnel or ngrok).
# ------------------------------------------------------------

st.set_page_config(
    page_title="FUUAST CGPA Calculator",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .main {background: #f7f9fc;}
      .hero {
        padding: 1.5rem 1.7rem; border-radius: 18px;
        background: linear-gradient(120deg, #063b32, #087f5b);
        color: white; margin-bottom: 1.2rem;
      }
      .hero h1 {color: white; margin: 0 0 .35rem 0;}
      .hero p {color: #e7fff5; margin: 0;}
      div[data-testid="stMetric"] {
        background: white; border: 1px solid #e7edf2;
        padding: 15px; border-radius: 12px;
      }
      .note {color: #536273; font-size: .9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

DEFAULT_SCALE = {
    "A": 4.00, "A-": 3.70, "B+": 3.30, "B": 3.00,
    "B-": 2.70, "C+": 2.30, "C": 2.00, "C-": 1.70,
    "D+": 1.30, "D": 1.00, "F": 0.00,
}

st.markdown(
    """
    <div class="hero">
      <h1>🎓 FUUAST CGPA Calculator</h1>
      <p>Calculate semester GPA and cumulative CGPA, then get an AI-powered academic summary.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("⚙️ Calculator settings")
    st.caption("Set the grade-point values used by your department.")
    st.warning(
        "The grade scale below is an editable starter scale, not a claim of "
        "official FUUAST policy. Confirm the current scale with your department "
        "or transcript and adjust it here."
    )
    grade_scale = {}
    for grade, default_points in DEFAULT_SCALE.items():
        grade_scale[grade] = st.number_input(
            f"{grade} grade points",
            min_value=0.0,
            max_value=4.0,
            value=float(default_points),
            step=0.1,
            key=f"scale_{grade}",
        )
    st.divider()
    groq_key = st.text_input(
        "Groq API key",
        type="password",
        value=os.getenv("GROQ_API_KEY", ""),
        help="You can also set GROQ_API_KEY as an environment variable.",
    )
    model = st.text_input("Groq model", value="llama-3.3-70b-versatile")

st.subheader("1. Student information")
col1, col2, col3 = st.columns(3)
with col1:
    student_name = st.text_input("Student name (optional)")
with col2:
    student_id = st.text_input("Roll number (optional)")
with col3:
    program = st.text_input("Degree / department", placeholder="e.g. BS Computer Science")

st.subheader("2. Previous academic record (optional)")
p1, p2 = st.columns(2)
with p1:
    previous_cgpa = st.number_input(
        "Previous CGPA", min_value=0.0, max_value=4.0,
        value=0.0, step=0.01, help="Enter 0 if this is your first semester."
    )
with p2:
    previous_credits = st.number_input(
        "Previously completed credit hours", min_value=0.0,
        max_value=300.0, value=0.0, step=1.0
    )

st.subheader("3. Current semester courses")
st.caption("Add each course's credit hours and earned letter grade.")
if "courses" not in st.session_state:
    st.session_state.courses = [
        {"course": "Course 1", "credits": 3.0, "grade": "A"},
        {"course": "Course 2", "credits": 3.0, "grade": "B+"},
        {"course": "Course 3", "credits": 3.0, "grade": "B"},
    ]

grade_options = list(grade_scale.keys())
updated_courses = []
for i, course in enumerate(st.session_state.courses):
    with st.container(border=True):
        c1, c2, c3, c4 = st.columns([3, 1.3, 1.5, 0.7])
        with c1:
            course_name = st.text_input(
                "Course name", value=course["course"], key=f"course_name_{i}"
            )
        with c2:
            credits = st.number_input(
                "Credit hours", min_value=0.5, max_value=10.0,
                value=float(course["credits"]), step=0.5, key=f"credits_{i}"
            )
        with c3:
            old_grade = course["grade"] if course["grade"] in grade_options else "A"
            grade = st.selectbox(
                "Grade", options=grade_options,
                index=grade_options.index(old_grade), key=f"grade_{i}"
            )
        with c4:
            st.write("")
            st.write("")
            remove = st.button("✕", key=f"remove_{i}", help="Remove this course")
        if not remove:
            updated_courses.append(
                {"course": course_name.strip() or f"Course {i+1}",
                 "credits": credits, "grade": grade}
            )

st.session_state.courses = updated_courses
add_col, clear_col = st.columns([1, 5])
with add_col:
    if st.button("➕ Add course", use_container_width=True):
        st.session_state.courses.append(
            {"course": f"Course {len(st.session_state.courses)+1}",
             "credits": 3.0, "grade": "A"}
        )
        st.rerun()
with clear_col:
    if st.button("Reset courses"):
        st.session_state.courses = []
        st.rerun()

def calculate_results(courses, scale, old_cgpa, old_credits):
    total_credits = sum(c["credits"] for c in courses)
    quality_points = sum(c["credits"] * scale[c["grade"]] for c in courses)
    semester_gpa = quality_points / total_credits if total_credits else 0.0
    if old_credits > 0:
        cumulative_quality_points = old_cgpa * old_credits + quality_points
        cumulative_credits = old_credits + total_credits
        cgpa = cumulative_quality_points / cumulative_credits if cumulative_credits else 0.0
    else:
        cumulative_credits = total_credits
        cgpa = semester_gpa
    return total_credits, quality_points, semester_gpa, cumulative_credits, cgpa

valid_previous = previous_credits == 0 or previous_cgpa > 0
if previous_credits > 0 and previous_cgpa == 0:
    st.info("If you have completed previous credit hours, enter your actual previous CGPA.")

if st.button("🧮 Calculate GPA & CGPA", type="primary", use_container_width=True):
    if not st.session_state.courses:
        st.error("Please add at least one course.")
    elif any(c["credits"] <= 0 for c in st.session_state.courses):
        st.error("Every course must have credit hours greater than zero.")
    elif previous_credits > 0 and not valid_previous:
        st.error("Please enter your previous CGPA.")
    else:
        total_credits, quality_points, semester_gpa, cumulative_credits, cgpa = calculate_results(
            st.session_state.courses, grade_scale, previous_cgpa, previous_credits
        )
        st.session_state.results = {
            "total_credits": total_credits,
            "quality_points": quality_points,
            "semester_gpa": semester_gpa,
            "cumulative_credits": cumulative_credits,
            "cgpa": cgpa,
        }

if "results" in st.session_state:
    result = st.session_state.results
    st.divider()
    st.subheader("📊 Your academic results")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Semester GPA", f"{result['semester_gpa']:.2f} / 4.00")
    m2.metric("Overall CGPA", f"{result['cgpa']:.2f} / 4.00")
    m3.metric("Semester credits", f"{result['total_credits']:g}")
    m4.metric("Total completed credits", f"{result['cumulative_credits']:g}")

    st.progress(min(max(result["cgpa"] / 4.0, 0.0), 1.0))
    st.caption(f"Quality points this semester: {result['quality_points']:.2f}")

    st.markdown("#### Course breakdown")
    display_rows = []
    for c in st.session_state.courses:
        gp = grade_scale[c["grade"]]
        display_rows.append({
            "Course": c["course"],
            "Credit hours": c["credits"],
            "Grade": c["grade"],
            "Grade points": f"{gp:.2f}",
            "Quality points": f"{c['credits'] * gp:.2f}",
        })
    st.dataframe(display_rows, use_container_width=True, hide_index=True)

    st.markdown("#### 🤖 AI academic assistant")
    st.caption("Groq explains your results and suggests practical study improvements. It does not change the calculated GPA.")
    if st.button("Generate AI analysis", type="secondary"):
        if not groq_key:
            st.error("Add your Groq API key in the sidebar to use AI analysis.")
        else:
            try:
                client = Groq(api_key=groq_key)
                course_summary = "\n".join(
                    f"- {c['course']}: {c['credits']} credit hours, grade {c['grade']} "
                    f"({grade_scale[c['grade']]:.2f} grade points)"
                    for c in st.session_state.courses
                )
                prompt = f"""
You are a supportive academic assistant for a FUUAST student.
Analyze the following calculated academic results in clear, simple English.
Do not invent university rules, scholarship eligibility, probation thresholds,
or official FUUAST policies. Do not guarantee future grades. Give 3 practical,
specific study suggestions and explain the difference between semester GPA
and cumulative CGPA briefly.

Student: {student_name or 'Not provided'}
Roll number: {student_id or 'Not provided'}
Program: {program or 'Not provided'}
Semester GPA: {result['semester_gpa']:.2f}/4.00
Overall CGPA: {result['cgpa']:.2f}/4.00
Semester credits: {result['total_credits']}
Cumulative credits: {result['cumulative_credits']}
Courses:
{course_summary}
"""
                with st.spinner("Generating your academic analysis..."):
                    response = client.chat.completions.create(
                        model=model,
                        messages=[
                            {"role": "system", "content": "You provide accurate, encouraging academic guidance."},
                            {"role": "user", "content": prompt},
                        ],
                        temperature=0.4,
                        max_tokens=700,
                    )
                st.markdown(response.choices[0].message.content)
            except Exception as exc:
                st.error(f"Could not generate AI analysis: {exc}")

st.divider()
st.markdown(
    '<p class="note">Note: This tool provides an estimate based on the grade-point scale you select. '
    'Always verify your official GPA/CGPA and grading rules with FUUAST.</p>',
    unsafe_allow_html=True,
)
