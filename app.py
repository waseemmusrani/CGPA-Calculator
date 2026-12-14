        st.rerun()
with reset_col:
    if st.button("Reset courses", use_container_width=True):
        st.session_state.courses = []
        st.rerun()

st.divider()

if st.button("🧮 Calculate GPA & CGPA", type="primary", use_container_width=True):
    if not st.session_state.courses:
        st.error("Please add at least one course.")
    elif previous_credits > 0 and previous_cgpa == 0:
        st.error("Enter your previous CGPA, or set previous credit hours to 0.")
    else:
        semester_credits = sum(c["credits"] for c in st.session_state.courses)
        semester_quality_points = sum(
            c["credits"] * grade_scale[c["grade"]]
            for c in st.session_state.courses
        )

        semester_gpa = (
            semester_quality_points / semester_credits
            if semester_credits > 0 else 0.0
        )

        total_credits = previous_credits + semester_credits
        total_quality_points = (
            previous_cgpa * previous_credits + semester_quality_points
        )
        cumulative_cgpa = (
            total_quality_points / total_credits
            if total_credits > 0 else 0.0
        )

        st.session_state.results = {
            "semester_credits": semester_credits,
            "semester_quality_points": semester_quality_points,
            "semester_gpa": semester_gpa,
            "total_credits": total_credits,
            "cumulative_cgpa": cumulative_cgpa,
        }

if "results" in st.session_state:
    result = st.session_state.results

    st.subheader("📊 Your results")
    metric1, metric2, metric3, metric4 = st.columns(4)
    metric1.metric("Semester GPA", f"{result['semester_gpa']:.2f} / 4.00")
    metric2.metric("Overall CGPA", f"{result['cumulative_cgpa']:.2f} / 4.00")
    metric3.metric("Semester credits", f"{result['semester_credits']:g}")
    metric4.metric("Total credits", f"{result['total_credits']:g}")

    st.progress(min(max(result["cumulative_cgpa"] / 4.0, 0.0), 1.0))
    st.caption(
        f"Semester quality points: {result['semester_quality_points']:.2f}"
    )

    st.markdown("#### Course-wise breakdown")
    table_rows = []
    for course in st.session_state.courses:
        grade_points = grade_scale[course["grade"]]
        table_rows.append({
            "Course": course["name"],
            "Credit hours": course["credits"],
            "Grade": course["grade"],
            "Grade points": f"{grade_points:.2f}",
            "Quality points": f"{course['credits'] * grade_points:.2f}",
        })
    st.dataframe(table_rows, use_container_width=True, hide_index=True)

    st.markdown("#### 📘 Result summary")
    if result["cumulative_cgpa"] >= 3.5:
        st.success("Strong academic result. Keep maintaining your study routine.")
    elif result["cumulative_cgpa"] >= 3.0:
        st.info("Good progress. Consistent preparation can help improve your CGPA.")
    elif result["cumulative_cgpa"] >= 2.0:
        st.info("You are making progress. Focus on courses with lower grades.")
    else:
        st.warning("Review your course performance and consult your academic advisor.")

    st.write(
        f"**Student:** {student_name or 'Not provided'}  \n"
        f"**Roll number:** {roll_number or 'Not provided'}  \n"
        f"**Program:** {program or 'Not provided'}"
    )

st.divider()
st.caption(
    "This calculator works locally and does not use Groq, an API key, or an AI service. "
    "Results depend on the grade-point scale entered. Verify official results and "
    "university grading rules with FUUAST."
)
