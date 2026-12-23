
import json

from langchain_groq import ChatGroq
from app.config import GROQ_API_KEY


llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    api_key=GROQ_API_KEY
)


def build_study_plan(student, features, course, module_rows):
    """
    Build a 7-day plan using only the student's enrolled course topics.
    No course or topic names are invented.
    """

    # Remove duplicate chunks for the same module and topic.
    unique_topics = {}

    for row in module_rows:
        topic = row.get("topic")
        module_number = row.get("module_number")

        if not topic:
            continue

        key = (module_number, topic.strip().lower())

        if key not in unique_topics:
            unique_topics[key] = {
                "module_number": module_number,
                "topic": topic.strip(),
                "content_types": []
            }

        content_type = row.get("content_type")

        if (
            content_type
            and content_type not in unique_topics[key]["content_types"]
        ):
            unique_topics[key]["content_types"].append(content_type)

    topics = sorted(
        unique_topics.values(),
        key=lambda item: (
            item["module_number"]
            if item["module_number"] is not None
            else 999999
        )
    )

    # No actual course topics means no fabricated study plan.
    if not course or not topics:
        return []

    # Prefer the student's target hours. Fall back to recorded study hours.
    weekly_hours = (
        student.get("weekly_study_hours_target")
        or features.get("actual_study_hours_per_week")
    )

    try:
        daily_minutes = round(float(weekly_hours) * 60 / 7) if weekly_hours else None
    except (TypeError, ValueError):
        daily_minutes = None

    # Distribute the actual topics across the seven days.
    day_topics = [[] for _ in range(7)]

    for index, topic in enumerate(topics):
        day_index = min(index * 7 // len(topics), 6)
        day_topics[day_index].append(topic)

    plan = []

    for day_index in range(7):
        assigned_topics = day_topics[day_index]

        if assigned_topics:
            focus = "Learn the assigned course topics"
            activities = []

            for item in assigned_topics:
                topic_name = item["topic"]
                module_number = item["module_number"]
                content_types = item["content_types"]

                module_label = (
                    f"Module {module_number}: "
                    if module_number is not None
                    else ""
                )

                activities.append({
                    "topic": topic_name,
                    "module_number": module_number,
                    "content_types": content_types,
                    "task": f"Study and understand {module_label}{topic_name}."
                })

        else:
            # Revision is based only on topics actually fetched.
            focus = "Revise previously covered course topics"

            revision_topics = [
                item["topic"] for item in topics
            ]

            activities = [{
                "topic": topic,
                "module_number": None,
                "content_types": [],
                "task": f"Revise the course topic: {topic}."
            } for topic in revision_topics]

        plan.append({
            "day": day_index + 1,
            "focus": focus,
            "topics": [item["topic"] for item in assigned_topics]
                      if assigned_topics
                      else [item["topic"] for item in topics],
            "activities": activities,
            "estimated_minutes": daily_minutes
        })

    return plan


def generate_recommendations(state):
    course = state.get("course")
    modules = state.get("modules", [])
    student = state.get("student_data", {})
    features = state.get("features", {})

    study_plan = build_study_plan(
        student=student,
        features=features,
        course=course,
        module_rows=modules
    )

    # Give the LLM real course information and the structured plan.
    course_context = {
        "course": course,
        "available_topics": [
            {
                "module_number": item.get("module_number"),
                "topic": item.get("topic"),
                "content_type": item.get("content_type")
            }
            for item in modules
            if item.get("topic")
        ]
    }

    prompt = f"""
You are the LearnAI student performance and career guidance assistant.

Analyze the student's existing performance data and provide
beginner-friendly, practical recommendations.

IMPORTANT RULES:
1. Never calculate or modify the readiness score.
2. Use the readiness score and band exactly as supplied.
3. Do not invent courses, modules, topics, scores, or activities.
4. Use only the enrolled course and available topics supplied below
   when discussing course learning.
5. Do not claim that a student completed a topic unless the data
   confirms it.
6. Explain weak skills constructively and suggest improvements.
7. Keep recommendations specific and actionable.

STUDENT PERFORMANCE:
{json.dumps(state.get("performance_report", {}), default=str)}

STRONG SKILLS:
{json.dumps(state.get("strong_skills", []), default=str)}

SKILLS TO IMPROVE:
{json.dumps(state.get("weak_skills", []), default=str)}

EXISTING READINESS SCORE:
{state.get("readiness_score")}

EXISTING READINESS BAND:
{state.get("readiness_band")}

ENROLLED COURSE AND AVAILABLE COURSE TOPICS:
{json.dumps(course_context, default=str)}

GENERATED SEVEN-DAY STUDY PLAN:
{json.dumps(study_plan, default=str)}

Write the response using these sections:

1. Performance Summary
2. Strong Skills
3. Skills to Improve
4. Readiness Analysis
5. Personalized Recommendations
6. How to Follow the Seven-Day Study Plan

Do not generate a different study plan. Explain the supplied plan.
"""

    try:
        response = llm.invoke(prompt)
        content = response.content

        if isinstance(content, list):
            content = "\n".join(
                str(item.get("text", item))
                if isinstance(item, dict)
                else str(item)
                for item in content
            )

        recommendations = str(content)

    except Exception as error:
        print(f"Recommendation generation failed: {error}")
        recommendations = (
            "Your performance data was retrieved successfully, "
            "but AI recommendations could not be generated. "
            "Please try again."
        )

    study_plan_message = ""

    if not course:
        study_plan_message = (
            "No enrolled course was found for this student. "
            "Please check the students.course_id value."
        )
    elif not modules:
        study_plan_message = (
            "No course topics were found for the enrolled course. "
            "Please check the content_chunks table."
        )

    final_response = {
        "student_id": state.get("student_id"),

        # Preserve the existing score and band.
        "readiness_score": state.get("readiness_score"),
        "readiness_band": state.get("readiness_band"),

        "performance_report": state.get("performance_report", {}),
        "strong_skills": state.get("strong_skills", []),
        "weak_skills": state.get("weak_skills", []),

        "course": course,
        "study_plan": study_plan,
        "study_plan_message": study_plan_message,

        "recommendations": recommendations
    }

    return {
    "recommendations": recommendations,
    "study_plan": study_plan,
    "final_response": final_response,
    "approval_status": "pending",
    "workflow_status": "waiting_for_approval",
    "error": ""
}
