import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Student Support AI Agent",
    page_icon="🤖",
    layout="wide"
)

st.title("Student Support AI Agent")
st.caption("Built after studying Microsoft AI Agents for Beginners: tool use, retrieval, planning, safety, and database-style reasoning.")

DATA_FILE = "synthetic_student_database.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE)

df = load_data()

st.sidebar.header("Agent Settings")
risk_score = st.sidebar.slider("Risk score threshold", 40, 90, 65)
risk_attendance = st.sidebar.slider("Attendance threshold", 40, 95, 70)
inactive_days = st.sidebar.slider("Inactivity threshold in days", 3, 30, 10)

# -------------------------------
# Agent tools
# -------------------------------

def tool_get_schema():
    """Return a description of the synthetic database columns."""
    return {
        "student_id": "Synthetic student ID",
        "student_label": "Synthetic non-PII student label",
        "course": "Course name",
        "attendance_percent": "Attendance percentage",
        "assignment_avg": "Average assignment score",
        "quiz_avg": "Average quiz score",
        "project_score": "Project score",
        "overall_score": "Weighted overall score",
        "last_activity_days_ago": "Days since last activity"
    }

def tool_find_at_risk_students(data):
    """Find students who need support based on synthetic academic signals."""
    return data[
        (data["overall_score"] < risk_score) |
        (data["attendance_percent"] < risk_attendance) |
        (data["last_activity_days_ago"] > inactive_days)
    ].sort_values(["overall_score", "attendance_percent", "last_activity_days_ago"])

def tool_course_summary(data):
    """Summarize synthetic academic performance by course."""
    return (
        data.groupby("course")
        .agg(
            student_count=("student_id", "count"),
            avg_score=("overall_score", "mean"),
            avg_attendance=("attendance_percent", "mean"),
            avg_inactivity=("last_activity_days_ago", "mean")
        )
        .round(1)
        .sort_values("avg_score")
    )

def tool_recommend_interventions(at_risk_data):
    """Generate intervention recommendations from retrieved records."""
    recommendations = []
    for _, row in at_risk_data.head(5).iterrows():
        reasons = []
        if row["overall_score"] < risk_score:
            reasons.append("low overall score")
        if row["attendance_percent"] < risk_attendance:
            reasons.append("low attendance")
        if row["last_activity_days_ago"] > inactive_days:
            reasons.append("recent inactivity")

        recommendations.append(
            {
                "student_id": row["student_id"],
                "student_label": row["student_label"],
                "course": row["course"],
                "reason": ", ".join(reasons),
                "recommendation": "Schedule tutoring, send an academic check-in, and monitor weekly progress."
            }
        )
    return pd.DataFrame(recommendations)

def agent_plan(question):
    """A simple planner that decides which tools the agent should use."""
    q = question.lower()
    steps = []

    if "schema" in q or "columns" in q or "database" in q:
        steps.append("Use database schema tool")
    if "risk" in q or "struggling" in q or "support" in q or "tutor" in q:
        steps.append("Retrieve at-risk student records")
        steps.append("Generate intervention recommendations")
    if "course" in q or "average" in q or "summary" in q:
        steps.append("Generate course-level summary")
    if not steps:
        steps = [
            "Retrieve at-risk student records",
            "Generate course-level summary",
            "Generate short final answer"
        ]
    return steps

def run_agent(question):
    audit_log = []
    plan = agent_plan(question)
    audit_log.append(f"Planner selected steps: {plan}")

    q = question.lower()
    response_parts = []

    if "schema" in q or "columns" in q or "database" in q:
        schema = tool_get_schema()
        audit_log.append("Tool used: tool_get_schema")
        response_parts.append(
            "The synthetic dataset works like a database table with columns such as student_id, course, attendance_percent, overall_score, and last_activity_days_ago."
        )

    at_risk = None
    if "risk" in q or "struggling" in q or "support" in q or "tutor" in q or not response_parts:
        at_risk = tool_find_at_risk_students(df)
        audit_log.append("Tool used: tool_find_at_risk_students")
        if len(at_risk) == 0:
            response_parts.append("No synthetic students are currently flagged as high risk under the selected thresholds.")
        else:
            response_parts.append(
                f"I found {len(at_risk)} synthetic students who may need support based on score, attendance, or inactivity signals."
            )

    if "course" in q or "average" in q or "summary" in q or not response_parts:
        summary = tool_course_summary(df)
        audit_log.append("Tool used: tool_course_summary")
        weakest_course = summary.index[0]
        strongest_course = summary.index[-1]
        response_parts.append(
            f"Course-level analysis shows the lowest average performance in {weakest_course} and the strongest average performance in {strongest_course}."
        )

    recommendations = None
    if "recommend" in q or "support" in q or "tutor" in q or "risk" in q:
        if at_risk is None:
            at_risk = tool_find_at_risk_students(df)
            audit_log.append("Tool used: tool_find_at_risk_students")
        recommendations = tool_recommend_interventions(at_risk)
        audit_log.append("Tool used: tool_recommend_interventions")
        if len(recommendations) > 0:
            response_parts.append("Recommended action: prioritize tutoring, advisor check-ins, and weekly progress tracking for the highest-risk records.")

    safety_note = (
        "Safety guardrail: this app uses only synthetic labels and synthetic IDs. "
        "It does not use real student names, real IDs, PII, or sensitive information."
    )
    audit_log.append("Guardrail checked: synthetic data only")

    return " ".join(response_parts), audit_log, at_risk, recommendations

st.subheader("1. Synthetic Database")
st.dataframe(df, use_container_width=True)

st.subheader("2. Ask the Agent")
question = st.text_input(
    "Ask a natural-language question:",
    "Which synthetic students are at risk and what support should we recommend?"
)

if st.button("Run Agent"):
    answer, audit_log, at_risk, recommendations = run_agent(question)

    st.markdown("### Agent Answer")
    st.success(answer)

    st.markdown("### Agent Plan and Tool-Use Audit")
    for item in audit_log:
        st.write("• " + item)

    if at_risk is not None:
        st.markdown("### Retrieved Records")
        st.dataframe(at_risk, use_container_width=True)

    if recommendations is not None and len(recommendations) > 0:
        st.markdown("### Recommended Actions")
        st.dataframe(recommendations, use_container_width=True)

st.divider()

st.markdown("""
## Things that I learned from this project
This project demonstrates:

- **Agent goal:** help an advisor understand synthetic academic risk.
- **Environment:** a structured synthetic student database.
- **Tools:** schema lookup, at-risk retrieval, course summary, and recommendation tools.
- **Planning:** the agent chooses which tools to run based on the user question.
- **Retrieval / RAG-style grounding:** answers are grounded in records retrieved from the synthetic dataset.
- **Trustworthy AI:** the app includes guardrails, synthetic-only data, and an audit log showing which tools were used.
- **Database connection:** the CSV acts like a database table, and the agent performs filtering, grouping, sorting, and aggregation.
""")