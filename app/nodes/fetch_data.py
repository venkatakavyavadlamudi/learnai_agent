
from app.tools.supabase_tools import get_student_data


def fetch_student_data(state):
    try:
        student_id = state["student_id"]

        data = get_student_data(student_id)

        features = data["features"]

        return {
            "student_data": data["student_data"],
            "features": features,

            "course": data["course"],
            "modules": data["modules"],

            "skills": data["skills"],
            "engagement": data["engagement"],
            "practice": data["practice"],
            "interviews": data["interviews"],
            "submissions": data["submissions"],

            # Use the existing values. Do not calculate a new score.
            "readiness_score": features.get("readiness_score"),
            "readiness_band": features.get("readiness_band"),

            "error": ""
        }

    except Exception as error:
        return {
            "error": str(error)
        }
