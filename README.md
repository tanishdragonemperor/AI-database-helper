# AI Database helper

## Project Title
Student Success Helping Agent

## Why I Built This
After completing the Microsoft AI Agents for Beginners course, I built a simple student-support agent that demonstrates core agentic ideas using only synthetic data.

## Data Safety
This project uses 100% synthetic data. It does not include real student names, real student IDs, personal information, sensitive information, or private information.

## What the Agent Does
The agent helps analyze a synthetic student database. It can:
- Identify synthetic students who may need academic support
- Summarize average performance by course
- Recommend tutoring or advisor follow-up
- Explain how the dataset works like a database
- Show an audit log of the tools it used

This project applies those ideas:

1. Agent Goal
The goal is to help an academic advisor understand synthetic student performance.

2. Environment
The environment is a structured synthetic student database stored as a CSV file.

3. Tool Use
The app defines several tools:
- tool_get_schema
- tool_find_at_risk_students
- tool_course_summary
- tool_recommend_interventions

4. Planning
The agent has a planner that reads the user question and selects which tools to run.

5. Retrieval / RAG-Style Grounding
The answer is grounded in retrieved rows from the synthetic dataset.

6. Trustworthy AI
The app includes a synthetic-data-only guardrail and an audit log showing the tools used.

7. Database Connection
The CSV behaves like a simple database table. The agent performs filtering, sorting, grouping, and aggregation.

## Example Questions
- Which synthetic students are at risk?
- Recommend support for struggling students.
- Show course average performance.
- What columns exist in the database?
- How does this relate to databases?

## How to Run
1. Install dependencies:
   pip install -r requirements.txt

2. Start the app:
   streamlit run app.py
