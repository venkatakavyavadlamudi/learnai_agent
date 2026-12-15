from langchain_groq import ChatGroq

from langchain_core.prompts import ChatPromptTemplate

from app.config import GROQ_API_KEY


# Initialize Groq model
llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    api_key=GROQ_API_KEY
)


recommendation_prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are LearnAI, an AI Student Performance
        and Placement Readiness Assistant.

        Your responsibilities are:

        1. Analyze student performance.
        2. Identify strong and weak skills.
        3. Explain the existing placement readiness score.
        4. Recommend improvements.
        5. Create a personalized 7-day study plan.

        IMPORTANT RULES:

        - Never calculate a new readiness score.
        - Never modify the existing readiness score.
        - Use only the readiness score and band provided.
        - Do not invent missing student information.
        - If information is missing, clearly mention it.
        - Give practical and beginner-friendly suggestions.
        - Focus on improving placement preparation.
        """
    ),

    (
        "human",
        """
        Student ID: {student_id}

        Performance Metrics:
        {performance_report}

        Strong Skills:
        {strong_skills}

        Weak Skills:
        {weak_skills}

        Existing Readiness Score:
        {readiness_score}

        Existing Readiness Band:
        {readiness_band}

        Weekly Engagement:
        {engagement}

        Practice History:
        {practice}

        Mock Interview History:
        {interviews}

        Assignment History:
        {submissions}

        Prepare the response using these sections:

        1. Student Performance Summary
        2. Strong Skills
        3. Skills That Need Improvement
        4. Existing Placement Readiness Analysis
        5. Personalized Recommendations
        6. Seven-Day Study Plan
        7. Final Suggestions

        For the seven-day plan, give a practical task
        for each day.

        Do not calculate another readiness score.
        """
    )

])


def generate_recommendations(state):

    print("Generating AI recommendations...")

    try:

        prompt = recommendation_prompt.invoke({

            "student_id": state["student_id"],

            "performance_report": state.get(
                "performance_report", {}
            ),

            "strong_skills": state.get(
                "strong_skills", []
            ),

            "weak_skills": state.get(
                "weak_skills", []
            ),

            "readiness_score": state.get(
                "readiness_score"
            ),

            "readiness_band": state.get(
                "readiness_band"
            ),

            "engagement": state.get(
                "engagement", []
            ),

            "practice": state.get(
                "practice", []
            ),

            "interviews": state.get(
                "interviews", []
            ),

            "submissions": state.get(
                "submissions", []
            )

        })

        response = llm.invoke(prompt)

        content = response.content

        # Handle different response formats
        if isinstance(content, list):

            content = "".join(
                item.get("text", "")
                if isinstance(item, dict)
                else str(item)
                for item in content
            )

        content = str(content).strip()

        return {
            "recommendations": content,
            "study_plan": content,
            "final_response": {
                "student_id": state["student_id"],
                "readiness_score": state.get(
                    "readiness_score"
                ),
                "readiness_band": state.get(
                    "readiness_band"
                ),
                "performance_report": state.get(
                    "performance_report", {}
                ),
                "strong_skills": state.get(
                    "strong_skills", []
                ),
                "weak_skills": state.get(
                    "weak_skills", []
                ),
                "recommendations": content
            },
            "error": ""
        }

    except Exception as error:

        return {
            "error": f"Recommendation generation failed: {str(error)}"
        }