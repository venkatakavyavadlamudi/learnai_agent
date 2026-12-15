from typing import TypedDict, Any


class AgentState(TypedDict, total=False):
    student_id: str

    student_data: dict
    features: dict

    skills: list
    engagement: list
    practice: list
    interviews: list
    submissions: list

    performance_report: dict

    strong_skills: list
    weak_skills: list

    readiness_score: float
    readiness_band: str

    recommendations: str
    study_plan: str

    final_response: dict
    error: str