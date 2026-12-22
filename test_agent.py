
from app.graph import agent
import json

STUDENT_ID = "S00001"

print("\n========== LEARNAI PERFORMANCE AGENT ==========\n")

try:
    result = agent.invoke({
        "student_id": STUDENT_ID
    })

    print("\n--- ERROR ---")
    print(result.get("error"))

    print("\n--- READINESS SCORE ---")
    print(result.get("readiness_score"))

    print("\n--- READINESS BAND ---")
    print(result.get("readiness_band"))

    print("\n--- PERFORMANCE REPORT ---")
    print(json.dumps(
        result.get("performance_report"),
        indent=4,
        default=str
    ))

    print("\n--- STRONG SKILLS ---")
    print(json.dumps(result.get("strong_skills"), indent=4))

    print("\n--- WEAK SKILLS ---")
    print(json.dumps(result.get("weak_skills"), indent=4))

    print("\n--- SEVEN-DAY STUDY PLAN ---")
    print(json.dumps(result.get("study_plan"), indent=4))

    print("\n--- AI RECOMMENDATIONS ---")
    print(result.get("recommendations"))

    print("\n--- FINAL RESPONSE ---")
    print(json.dumps(
        result.get("final_response"),
        indent=4,
        default=str
    ))

except Exception as error:
    print("\nAGENT TEST FAILED:")
    print(repr(error))
