from uuid import uuid4
import os

from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langgraph.types import Command

from app.graph import agent
from app.tools.supabase_tools import supabase


app = FastAPI(
    title="LearnAI Performance Agent API",
    description="AI Student Performance and Placement Readiness Agent",
    version="2.0.0"
)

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

security = HTTPBearer()


class AnalysisRequest(BaseModel):
    student_id: str


class DecisionRequest(BaseModel):
    thread_id: str


def verify_student_access(student_id, credentials):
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

    return True


def get_run_snapshot(thread_id):
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    snapshot = agent.get_state(config)

    if not snapshot or not snapshot.values:
        raise HTTPException(
            status_code=404,
            detail="Workflow run not found or expired."
        )

    return config, snapshot


def verify_run_owner(thread_id, credentials):
    config, snapshot = get_run_snapshot(thread_id)

    student_id = snapshot.values.get("student_id")

    if not student_id:
        raise HTTPException(
            status_code=404,
            detail="Student information not found in workflow."
        )

    verify_student_access(student_id, credentials)

    return config, snapshot


@app.get("/")
def home():
    return {
        "message": "Welcome to LearnAI Performance Agent API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/analyze")
def analyze_student(
    request: AnalysisRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    verify_student_access(request.student_id, credentials)

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    try:
        agent.invoke(
            {
                "student_id": request.student_id,
                "thread_id": thread_id,
                "approval_status": "pending",
                "workflow_status": "running"
            },
            config=config
        )

        _, snapshot = get_run_snapshot(thread_id)
        state = snapshot.values

        if state.get("error"):
            raise HTTPException(
                status_code=400,
                detail=state["error"]
            )

        return {
            "status": state.get(
                "workflow_status",
                "waiting_for_approval"
            ),
            "thread_id": thread_id,
            "approval_status": state.get("approval_status", "pending"),
            "data": state.get("final_response", {})
        }

    except HTTPException:
        raise

    except Exception as error:
        print(f"ANALYSIS ERROR: {error}", flush=True)
        raise HTTPException(
            status_code=500,
            detail="Student analysis failed."
        )


@app.post("/approve")
def approve_plan(
    request: DecisionRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    config, snapshot = verify_run_owner(
        request.thread_id,
        credentials
    )

    state = snapshot.values

    if state.get("approval_status") != "pending":
        raise HTTPException(
            status_code=409,
            detail="This plan is not waiting for approval."
        )

    try:
        agent.invoke(
            Command(resume={"decision": "approve"}),
            config=config
        )

        _, updated_snapshot = get_run_snapshot(request.thread_id)
        updated_state = updated_snapshot.values

        return {
            "status": "success",
            "workflow_status": updated_state.get("workflow_status"),
            "approval_status": updated_state.get("approval_status"),
            "message": "Study plan approved for this workflow.",
            "data": updated_state.get("final_response", {})
        }

    except HTTPException:
        raise

    except Exception as error:
        print(f"APPROVAL ERROR: {error}", flush=True)
        raise HTTPException(
            status_code=500,
            detail="Unable to approve the study plan."
        )


@app.post("/cancel")
def cancel_plan(
    request: DecisionRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    config, snapshot = verify_run_owner(
        request.thread_id,
        credentials
    )

    state = snapshot.values

    if state.get("approval_status") != "pending":
        raise HTTPException(
            status_code=409,
            detail="This plan is not waiting for a decision."
        )

    try:
        agent.invoke(
            Command(resume={"decision": "cancel"}),
            config=config
        )

        _, updated_snapshot = get_run_snapshot(request.thread_id)
        updated_state = updated_snapshot.values

        return {
            "status": "success",
            "workflow_status": updated_state.get("workflow_status"),
            "approval_status": updated_state.get("approval_status"),
            "message": "Pending study plan cancelled."
        }

    except HTTPException:
        raise

    except Exception as error:
        print(f"CANCELLATION ERROR: {error}", flush=True)
        raise HTTPException(
            status_code=500,
            detail="Unable to cancel the study plan."
        )


@app.get("/runs/{thread_id}")
def get_run_status(
    thread_id: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    _, snapshot = verify_run_owner(thread_id, credentials)

    state = snapshot.values

    return {
        "thread_id": thread_id,
        "student_id": state.get("student_id"),
        "workflow_status": state.get("workflow_status"),
        "approval_status": state.get("approval_status"),
        "data": state.get("final_response", {})
    }


# Development-only endpoint
if os.getenv("ENVIRONMENT", "production").lower() == "development":

    @app.post("/analyze-local")
    def analyze_student_local(request: AnalysisRequest):
        thread_id = str(uuid4())

        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        try:
            agent.invoke(
                {
                    "student_id": request.student_id,
                    "thread_id": thread_id,
                    "approval_status": "pending",
                    "workflow_status": "running"
                },
                config=config
            )

            _, snapshot = get_run_snapshot(thread_id)
            state = snapshot.values

            return {
                "status": state.get("workflow_status"),
                "thread_id": thread_id,
                "approval_status": state.get("approval_status"),
                "data": state.get("final_response", {})
            }

        except Exception as error:
            raise HTTPException(
                status_code=500,
                detail=str(error)
            )