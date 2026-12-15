def safe_number(value):
    """
    Convert a value into a number safely.
    """

    try:
        if value is None:
            return None

        return float(value)

    except (ValueError, TypeError):
        return None


def performance_analysis(state):

    print("Analyzing student performance...")

    features = state["features"]
    skills = state.get("skills", [])

    strong_skills = []
    weak_skills = []

    # Analyze individual skill assessments.
    for skill in skills:

        skill_name = skill.get(
            "skill_name",
            "Unknown Skill"
        )

        score = safe_number(
            skill.get("score")
        )

        target_score = safe_number(
            skill.get("target_score")
        )

        if score is None:
            continue

        if target_score is None:
            continue

        skill_details = {
            "skill_name": skill_name,
            "score": score,
            "target_score": target_score,
            "gap": round(target_score - score, 2)
        }

        if score >= target_score:
            strong_skills.append(skill_details)

        else:
            weak_skills.append(skill_details)

    # Read performance metrics from student_features.
    performance_report = {

        "course_completion_pct": safe_number(
            features.get("course_completion_pct")
        ),

        "avg_quiz_score": safe_number(
            features.get("avg_quiz_score")
        ),

        "practice_accuracy": safe_number(
            features.get("practice_accuracy")
        ),

        "avg_assignment_score": safe_number(
            features.get("avg_assignment_score")
        ),

        "assignment_submission_rate": safe_number(
            features.get("assignment_submission_rate")
        ),

        "late_submission_rate": safe_number(
            features.get("late_submission_rate")
        ),

        "actual_study_hours_per_week": safe_number(
            features.get("actual_study_hours_per_week")
        ),

        "video_completion_rate": safe_number(
            features.get("video_completion_rate")
        ),

        "mock_interview_tech_score": safe_number(
            features.get("mock_interview_tech_score")
        ),

        "mock_interview_comm_score": safe_number(
            features.get("mock_interview_comm_score")
        ),

        "current_streak_days": safe_number(
            features.get("current_streak_days")
        ),

        "days_since_last_login": safe_number(
            features.get("days_since_last_login")
        )
    }

    return {
        "performance_report": performance_report,
        "strong_skills": strong_skills,
        "weak_skills": weak_skills
    }