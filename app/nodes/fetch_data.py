from app.tools.supabase_tools import get_student_data


def fetch_student_data(state):

    print("Fetching student data...")

    try:
        student_id = state["student_id"]

        data = get_student_data(student_id)

        features = data["features"]

        # Read the existing score and band.
        # Do not calculate a new readiness score.
        readiness_score = features.get(
            "readiness_score"
        )

        readiness_band = features.get(
            "readiness_band"
        )

        return {
            "student_data": data["student_data"],
            "features": features,
            "skills": data["skills"],
            "engagement": data["engagement"],
            "practice": data["practice"],
            "interviews": data["interviews"],
            "submissions": data["submissions"],
            "readiness_score": readiness_score,
            "readiness_band": readiness_band,
            "error": ""
        }

    except Exception as error:

        return {
            "error": str(error)
        }