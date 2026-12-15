from supabase import create_client

from app.config import (
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)


# Create Supabase client
supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)


def get_student_data(student_id: str):
    """
    Fetch all available information for one student.
    """

    # 1. Fetch basic student information
    student_result = (
        supabase.table("students")
        .select("*")
        .eq("student_id", student_id)
        .limit(1)
        .execute()
    )

    student_data = (
        student_result.data[0]
        if student_result.data
        else None
    )

    # 2. Fetch existing student features
    feature_result = (
        supabase.table("student_features")
        .select("*")
        .eq("student_id", student_id)
        .limit(1)
        .execute()
    )

    features = (
        feature_result.data[0]
        if feature_result.data
        else None
    )

    # These two records are essential for this agent.
    if not student_data:
        raise ValueError(
            f"Student {student_id} was not found."
        )

    if not features:
        raise ValueError(
            f"Performance features for {student_id} were not found."
        )

    # 3. Fetch other student-related records.
    # These tables are optional, so missing records do not stop analysis.

    def fetch_optional_table(table_name, limit=100):
        try:
            result = (
                supabase.table(table_name)
                .select("*")
                .eq("student_id", student_id)
                .limit(limit)
                .execute()
            )

            return result.data or []

        except Exception as error:
            print(
                f"Could not fetch {table_name}: {error}"
            )
            return []

    skills = fetch_optional_table(
        "skill_assessments"
    )

    engagement = fetch_optional_table(
        "weekly_engagement",
        limit=20
    )

    practice = fetch_optional_table(
        "practice_sessions",
        limit=20
    )

    interviews = fetch_optional_table(
        "mock_interviews",
        limit=10
    )

    submissions = fetch_optional_table(
        "submissions",
        limit=50
    )

    return {
        "student_data": student_data,
        "features": features,
        "skills": skills,
        "engagement": engagement,
        "practice": practice,
        "interviews": interviews,
        "submissions": submissions
    }