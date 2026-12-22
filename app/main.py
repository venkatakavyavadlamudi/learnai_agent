from fastapi import (
    FastAPI,
    HTTPException,
    Depends
)

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from fastapi.middleware.cors import CORSMiddleware

from pydantic import BaseModel

from app.graph import agent

from app.tools.supabase_tools import supabase

import os


# Create FastAPI application
app = FastAPI(
    title="LearnAI Performance Agent API",
    description=(
        "AI Student Performance and "
        "Placement Readiness Agent"
    ),
    version="1.0.0"
)


# Frontend URL
FRONTEND_ORIGINS = os.getenv(
    "FRONTEND_ORIGINS",
    "https://learnai-student-learning-career-success.ai.studio"
)

ALLOWED_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in FRONTEND_ORIGINS.split(",")
    if origin.strip()
]

ALLOWED_ORIGINS.extend([
    "https://ais-dev-zut3kp2pbofdqmkl2ggytx-918124674064.asia-southeast1.run.app",
    "https://aistudio.google.com"
])

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS + [
        "http://localhost:3000",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"]
)

# Authentication
security = HTTPBearer()


# Request model
class AnalysisRequest(BaseModel):

    student_id: str


# Verify logged-in user and student ownership

def verify_student_access(student_id, credentials):
    # Extract the Supabase access token
    token = credentials.credentials

    # Stage 1: Verify the user's Supabase session
    try:
        auth_response = supabase.auth.get_user(token)
        user = getattr(auth_response, "user", None)

        if not user:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired access token."
            )

    except HTTPException:
        raise

    except Exception as e:
        print(
            f"SUPABASE_AUTH_GET_USER_FAILED: "
            f"{type(e).__name__}: {e!r}",
            flush=True
        )
        raise HTTPException(
            status_code=503,
            detail="Unable to verify your Supabase session. Please try again."
        )

    # Stage 2: Verify student record ownership
    try:
        result = (
            supabase.table("students")
            .select("student_id")
            .eq("user_id", user.id)
            .eq("student_id", student_id)
            .limit(1)
            .execute()
        )

        if not result.data:
            raise HTTPException(
                status_code=403,
                detail="You are not authorized to access this student record."
            )

        return True

    except HTTPException:
        raise

    except Exception as e:
        print(
            f"SUPABASE_STUDENT_OWNERSHIP_CHECK_FAILED: "
            f"{type(e).__name__}: {e!r}",
            flush=True
        )
        raise HTTPException(
            status_code=503,
            detail="Unable to verify student record ownership. Please try again."
        )


# Home endpoint
@app.get("/")
def home():

    return {
        "message": (
            "Welcome to LearnAI "
            "Performance Agent API"
        ),
        "status": "running"
    }


# Health check
@app.get("/health")
def health():

    return {
        "status": "healthy"
    }
# Local testing endpoint - enabled only in development
if os.getenv("ENVIRONMENT", "production").lower() == "development":

    @app.post("/analyze-local")
    def analyze_student_local(request: AnalysisRequest):

        try:
            result = agent.invoke({
                "student_id": request.student_id
            })

            if result.get("error"):
                raise HTTPException(
                    status_code=400,
                    detail=result["error"]
                )

            return {
                "status": "success",
                "data": result.get("final_response", {})
            }

        except HTTPException:
            raise

        except Exception as error:
            raise HTTPException(
                status_code=500,
                detail=str(error)
            )

# Analyze student
@app.post("/analyze")
def analyze_student(
    request: AnalysisRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    # Verify that this user can access this student ID.
    verify_student_access(
        request.student_id,
        credentials
    )

    # Initial agent state
    initial_state = {
        "student_id": request.student_id
    }

    try:

        # Execute LangGraph agent
        result = agent.invoke(initial_state)

        if result.get("error"):

            raise HTTPException(
                status_code=400,
                detail=result["error"]
            )

        return {
            "status": "success",
            "data": result.get("final_response", {})
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
