
from supabase import create_client
from app.config import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

supabase = create_client(
    SUPABASE_URL,
    SUPABASE_SERVICE_ROLE_KEY
)

def fetch_optional_table(table_name, student_id, limit=100):
    """Fetch optional student-specific records without failing the whole request."""
    try:
        response = (
            supabase.table(table_name)
            .select("*")
            .eq("student_id", student_id)
            .limit(limit)
            .execute()
        )
        return response.data or []
    except Exception as error:
        print(f"Optional table {table_name} could not be fetched: {error}")
        return []


def get_student_data(student_id):
    # 1. Fetch the student record
    student_response = (
        supabase.table("students")
        .select("*")
        .eq("student_id", student_id)
        .limit(1)
        .execute()
    )

    if not student_response.data:
        raise ValueError(f"Student record not found for ID: {student_id}")

    student = student_response.data[0]

    # 2. Fetch existing performance features
    features_response = (
        supabase.table("student_features")
        .select("*")
        .eq("student_id", student_id)
        .limit(1)
        .execute()
    )

    if not features_response.data:
        raise ValueError(f"Performance features not found for student: {student_id}")

    features = features_response.data[0]

    # 3. Get the student's enrolled course using students.course_id
    course = None
    modules = []

    course_id = student.get("course_id")

    if course_id:
        course_response = (
            supabase.table("courses")
            .select("*")
            .eq("course_id", course_id)
            .limit(1)
            .execute()
        )

        if course_response.data:
            course = course_response.data[0]

        # 4. Fetch only content belonging to this course
        content_response = (
            supabase.table("content_chunks")
            .select(
                "chunk_id, course_id, module_number, topic, content_type"
            )
            .eq("course_id", course_id)
            .order("module_number")
            .execute()
        )

        modules = content_response.data or []

    # 5. Fetch the student's existing learning and performance history
    skills = fetch_optional_table(
        "skill_assessments", student_id, limit=100
    )

    engagement = fetch_optional_table(
        "weekly_engagement", student_id, limit=20
    )

    practice = fetch_optional_table(
        "practice_sessions", student_id, limit=20
    )

    interviews = fetch_optional_table(
        "mock_interviews", student_id, limit=10
    )

    submissions = fetch_optional_table(
        "submissions", student_id, limit=50
    )

    return {
        "student_data": student,
        "features": features,
        "course": course,
        "modules": modules,
        "skills": skills,
        "engagement": engagement,
        "practice": practice,
        "interviews": interviews,
        "submissions": submissions
    }
