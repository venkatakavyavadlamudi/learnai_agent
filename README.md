# LearnAI – AI Performance & Placement Readiness Agent

An AI-powered student performance analysis and placement-readiness assistant built using Python, FastAPI, LangChain, LangGraph, Groq LLM, and Supabase.

The LearnAI Performance Agent analyzes a student's existing academic performance, identifies skill gaps, generates personalized improvement recommendations, and creates a seven-day study plan based on the student's enrolled course.

The agent uses a LangGraph workflow with student-data retrieval, performance analysis, recommendation generation, and an approval checkpoint.

---

## 1. Project Overview

The AI Performance & Placement Readiness Agent is a module of the LearnAI – AI Student Learning & Career Success Platform.

Its purpose is to help students understand their academic progress, identify areas that require improvement, and prepare for technical interviews and placement opportunities.

The agent retrieves existing student information from Supabase and processes it through a structured AI workflow.

### Main objectives

- Analyze individual student performance.
- Identify strong and weak technical skills.
- Retrieve the existing placement-readiness score.
- Generate personalized learning recommendations.
- Create a seven-day study plan.
- Provide an approval-controlled workflow.
- Protect student information through authentication and ownership validation.

## 2. Features

### 2.1 Student Data Retrieval

The agent retrieves student information from Supabase, including:

- Student profile and enrollment details.
- Existing academic performance metrics.
- Enrolled course and course modules.
- Skill assessment scores.
- Weekly engagement history.
- Practice session information.
- Mock interview performance.
- Assignment submission history.

### 2.2 Performance Analysis

The performance analysis node evaluates:

- Course completion.
- Quiz performance.
- Assignment performance.
- Practice accuracy.
- Weekly study hours.
- Learning engagement.
- Assignment submission consistency.
- Technical interview performance.
- Communication interview performance.

It identifies strong skills and skills that require improvement.

### 2.3 Placement Readiness Insights

The agent retrieves the existing readiness score and readiness band from the project data.

It uses the stored readiness information when generating the performance report.

**Important:** The agent does not independently calculate or replace the existing readiness score.

### 2.4 Personalized Recommendations

The recommendations node uses the Groq LLM to generate personalized suggestions based on the student's performance.

Recommendations include:

- Improving weak technical skills.
- Increasing consistent study time.
- Completing practical coding exercises.
- Improving assignment submission discipline.
- Completing course learning materials.
- Preparing for technical and communication interviews.

### 2.5 Seven-Day Personalized Study Plan

The agent generates a structured seven-day study plan based on:

- The student's enrolled course.
- Available course modules and topics.
- Identified skill gaps.
- Existing learning progress.
- Available study-hour information.

The plan organizes learning activities into daily sessions with estimated study durations.

### 2.6 Secure Authentication

The backend integrates Supabase authentication.

Security features include:

- Bearer-token authentication.
- Supabase access-token validation.
- Student ownership verification.
- Protected student-specific analysis.
- Backend-side access control.

The frontend obtains the access token through the authenticated Supabase session. The service-role key is maintained only in backend environment variables.

### 2.7 LangGraph Approval Workflow

The agent includes an approval checkpoint after recommendation generation.

The workflow pauses at `approval_gate` and waits for an explicit user decision.

The user can approve or cancel the pending workflow through dedicated API endpoints.

The generated recommendations and study plan are not saved to Supabase by the current implementation.

---

## 3. Agent Architecture

The agent uses LangGraph to coordinate the workflow.

### Workflow Diagram

```text
                  Student Request
                        |
                        v
                 FastAPI Endpoint
                        |
                        v
              Supabase Authentication
                        |
                        v
                  START
                        |
                        v
                   fetch_data
                        |
                        v
              performance_analysis
                        |
                        v
                recommendations
                        |
                        v
                 approval_gate
                        |
                        v
              User Approval Decision
                   /        \
                  /          \
             Approve        Cancel
                 \            /
                  \          /
                        |
                        v
                       END
```

### LangGraph Nodes

| Node | Responsibility |
|---|---|
| `fetch_data` | Retrieves student information, existing readiness data, course details, and learning history from Supabase. |
| `performance_analysis` | Analyzes academic performance, engagement, assessments, and interview results. |
| `recommendations` | Generates personalized recommendations and the seven-day study plan. |
| `approval_gate` | Interrupts the workflow and waits for the user's approval or cancellation decision. |

### Workflow Execution

1. The frontend sends an authenticated student-analysis request.
2. FastAPI validates the Supabase access token.
3. The backend verifies student ownership.
4. LangGraph starts the workflow.
5. `fetch_data` retrieves the student's information.
6. `performance_analysis` evaluates the available data.
7. `recommendations` generates improvement suggestions and the study plan.
8. `approval_gate` pauses execution for the user's decision.
9. The user approves or cancels the pending workflow.
10. The backend resumes the workflow and returns its final status.

### Checkpointing

The current implementation uses LangGraph's `MemorySaver` checkpointer to maintain workflow state during execution.

This supports the approval and resume process within the running backend process.

**Deployment consideration:** `MemorySaver` is in-memory. Pending workflows are not guaranteed to survive a Railway restart or application redeployment. A persistent checkpointer can be added for production durability.

---

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI | REST API development |
| LangChain | LLM integration |
| LangGraph | Agent workflow orchestration |
| Groq LLM | AI-powered recommendations |
| Supabase | Authentication and student-data retrieval |
| Pydantic | Request and response validation |
| Uvicorn | ASGI server |
| Railway | Backend deployment |
| React / TypeScript | LearnAI frontend integration |

---

## 5. Project Structure

```text
learnai_agent/
│
├── app/
│   ├── main.py
│   ├── graph.py
│   ├── state.py
│   ├── config.py
│   │
│   ├── nodes/
│   │   ├── fetch_data.py
│   │   ├── performance_analysis.py
│   │   └── recommendations.py
│   │
│   └── tools/
│       └── supabase_tools.py
│
├── test_agent.py
├── requirements.txt
├── README.md
└── .env
```

The workflow graph registers the four nodes, including `approval_gate`. The approval logic is currently defined in `app/graph.py`.

---

## 6. Supabase Integration

The agent retrieves student information from the following Supabase tables.

| Table | Purpose |
|---|---|
| `students` | Student details and enrollment information |
| `student_features` | Existing readiness score and performance metrics |
| `courses` | Course information |
| `content_chunks` | Course modules and learning topics |
| `skill_assessments` | Technical skill assessment scores |
| `weekly_engagement` | Student engagement history |
| `practice_sessions` | Practice activity and accuracy |
| `mock_interviews` | Technical and communication interview performance |
| `submissions` | Assignment submission records |

### Data Handling

The current agent uses Supabase to retrieve student information for analysis.

The generated performance report, recommendations, and study plan are returned through the API. They are not persisted as generated-plan records.

A separate metadata-only approval audit table is a planned enhancement and must be implemented before approval decisions can be described as persisted in Supabase.

---

## 7. Backend API Deployment

**Backend URL:**

https://learnai-performance-agent-production.up.railway.app

**Swagger API Documentation:**

https://learnai-performance-agent-production.up.railway.app/docs

**Health Check:**

https://learnai-performance-agent-production.up.railway.app/health

### Available API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Returns API information |
| GET | `/health` | Checks backend health |
| POST | `/analyze` | Starts authenticated student performance analysis |
| POST | `/approve` | Resumes a pending workflow with approval |
| POST | `/cancel` | Resumes a pending workflow with cancellation |
| GET | `/runs/{thread_id}` | Retrieves workflow status |
| POST | `/analyze-local` | Development-only analysis endpoint when enabled |

### 7.1 Analyze Student

**Endpoint:**

`POST /analyze`

**Request body:**

```json
{
  "student_id": "S00001"
}
```

**Authorization header:**

```text
Authorization: Bearer <SUPABASE_ACCESS_TOKEN>
```

The backend validates the authenticated user and verifies ownership of the requested student record.

A successful request returns the generated analysis and a pending approval workflow.

**Illustrative response structure:**

```json
{
  "status": "waiting_for_approval",
  "thread_id": "<THREAD_ID>",
  "approval_status": "pending",
  "data": "<GENERATED_PERFORMANCE_REPORT>"
}
```

### 7.2 Approve Workflow

**Endpoint:**

`POST /approve`

**Request body:**

```json
{
  "thread_id": "<THREAD_ID>"
}
```

The endpoint verifies workflow ownership and resumes the interrupted LangGraph workflow with an approval decision.

The response indicates whether the workflow completed successfully.

### 7.3 Cancel Workflow

**Endpoint:**

`POST /cancel`

**Request body:**

```json
{
  "thread_id": "<THREAD_ID>"
}
```

The endpoint verifies workflow ownership and resumes the workflow with a cancellation decision.

The workflow status is updated to cancelled.

### 7.4 Retrieve Workflow Status

**Endpoint:**

`GET /runs/{thread_id}`

This endpoint retrieves the workflow information associated with the supplied thread ID.

The response includes:

- Thread ID.
- Student ID.
- Workflow status.
- Approval status.
- Final response.

### API Status Values

| Field | Example values |
|---|---|
| `approval_status` | `pending`, `approved`, `cancelled` |
| `workflow_status` | `running`, `completed`, `cancelled` |

The exact response depends on the current workflow state.

---

## 8. Frontend Integration

The Performance Agent is integrated into the existing LearnAI student dashboard.

The frontend uses the deployed FastAPI backend to request student analysis and display the generated performance insights.

### Frontend Responsibilities

- Display the AI Performance Agent section.
- Accept the student ID.
- Start performance analysis.
- Send authenticated requests to the backend.
- Display readiness information.
- Present skill-gap analysis.
- Display personalized recommendations.
- Show the seven-day study plan.

### Frontend Source Files

| File | Responsibility |
|---|---|
| `src/components/dashboard/PerformanceAnalysisPanel.tsx` | Performance Agent dashboard interface |
| `src/services/performanceAgentService.ts` | Backend API integration and request handling |
| `src/pages/Dashboard.tsx` | Dashboard integration |
| `src/services/supabaseClient.ts` | Supabase authentication client |

### Approval UI Integration

The backend supports `/approve` and `/cancel`.

The frontend approval confirmation dialog must be connected to these endpoints before the complete user-facing approval flow can be considered finished.

### Node Progress Display

The backend `/analyze` endpoint currently executes synchronously and does not provide a live node-event stream.

A genuine step-by-step progress display requires a streaming or progress-status mechanism. The frontend should not represent simulated progress as actual backend node execution.

---

## 9. Data Privacy and Approval Design

The project follows an analysis-only approach for generated recommendations.

### Data retrieved

- Student profile.
- Academic performance.
- Skill assessments.
- Course and module details.
- Learning activity.
- Interview performance.

### Generated results

- Performance report.
- Readiness insights.
- Skill-gap analysis.
- Personalized recommendations.
- Seven-day study plan.

These generated results are returned to the frontend and are not saved as generated-plan records in Supabase.

### Planned Approval Audit

The intended audit feature records only decision metadata:

| Field | Description |
|---|---|
| `student_id` | Student associated with the workflow |
| `thread_id` | LangGraph workflow identifier |
| `decision` | Approved or cancelled |
| `decided_at` | Decision timestamp |

The audit must not contain the generated recommendations, performance report, or study plan.

This feature is an implementation requirement, not an already completed database write.

---

## 10. Installation and Local Execution

### Step 1: Clone the Repository

```bash
git clone https://github.com/venkatakavyavadlamudi/learnai_agent.git
cd learnai_agent
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate the Environment

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Configure Environment Variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key
FRONTEND_ORIGINS=your_frontend_url
```

Use the environment variable names expected by the current application configuration.

**Security precautions:**

- Never commit `.env` to GitHub.
- Never expose the Supabase service-role key in frontend code.
- Never hardcode Supabase access tokens.
- Use authenticated sessions for student-specific API requests.
- Configure production secrets through Railway environment variables.

### Step 6: Run the Backend

```bash
uvicorn app.main:app --reload
```

### Step 7: Open Swagger

```text
http://127.0.0.1:8000/docs
```

---

## 11. Testing

### Backend Health Check

Open:

https://learnai-performance-agent-production.up.railway.app/health

Verify that the backend is responding successfully.

### Student Analysis Test

Send an authenticated request to:

```text
POST /analyze
```

Request:

```json
{
  "student_id": "S00001"
}
```

Verify that the response includes:

- A workflow thread ID.
- Pending approval status.
- Student performance information.
- Generated recommendations.
- A seven-day study plan.

### Approval Test

Use the returned thread ID with:

```text
POST /approve
```

Verify that the workflow returns an approved/completed result.

### Cancellation Test

Start another analysis and use its thread ID with:

```text
POST /cancel
```

Verify that the workflow returns a cancelled result.

### Workflow Status Test

Use:

```text
GET /runs/{thread_id}
```

Verify the final workflow and approval statuses.

### Automated Tests

Run:

```bash
python test_agent.py
```

The test script should be configured with the required credentials and test data.

---

## 12. Deployment

The backend is deployed on Railway.

**Production API:**

https://learnai-performance-agent-production.up.railway.app

### Railway Start Command

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Deployment Configuration

Configure the required environment variables in Railway:

- `GROQ_API_KEY`
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- Frontend CORS origins, using the configuration expected by the application.

After deployment, verify:

1. Backend health.
2. Swagger documentation.
3. Authenticated analysis.
4. Approval endpoint.
5. Cancellation endpoint.
6. Workflow status endpoint.

---

## 13. End-to-End Demonstration

The following steps demonstrate the intended complete agent workflow.

1. Open the LearnAI application.
2. Sign in through Supabase authentication.
3. Navigate to the AI Performance Agent section.
4. Enter the student ID, for example `S00001`.
5. Submit the analysis request.
6. The backend validates the access token and student ownership.
7. The `fetch_data` node retrieves student information.
8. The `performance_analysis` node evaluates performance and skill gaps.
9. The `recommendations` node generates personalized recommendations and the study plan.
10. The `approval_gate` pauses the workflow.
11. Review the generated performance report and study plan.
12. Choose Approve or Cancel through the approval interface.
13. The frontend calls the corresponding backend endpoint.
14. Verify the final workflow status through `/runs/{thread_id}`.

For the current implementation, backend approval and cancellation can be demonstrated through Swagger. The frontend confirmation dialog and genuine live node-progress display must be completed and captured before claiming the full UI demonstration is finished.

---

## 14. Evidence and Screenshots

The V0.5 submission should contain genuine screenshots from the deployed application.

Recommended evidence:

| No. | Screenshot | Evidence |
|---|---|---|
| 1 | AI Performance Agent screen | Existing LearnAI dashboard integration |
| 2 | Task input | Student ID and analysis request |
| 3 | Node execution | Actual node execution statuses |
| 4 | Performance overview | Readiness score and academic metrics |
| 5 | Skill gap analysis | Current scores and target scores |
| 6 | Recommendations | AI-generated personalized suggestions |
| 7 | Study plan | Generated seven-day learning plan |
| 8 | Approval dialog | Approve and Cancel confirmation |
| 9 | Approval result | Successful approval API response |
| 10 | Cancellation result | Successful cancellation API response |
| 11 | Workflow status | Final status from `/runs/{thread_id}` |
| 12 | Data verification | Confirmation that generated plans are not stored |

Screenshots must come from the actual running application and backend. Do not use mock screenshots as implementation evidence.

---

## 15. Current Implementation Status

| Feature | Status |
|---|---|
| Supabase student-data retrieval | Implemented |
| Student authentication | Implemented |
| Student ownership validation | Implemented |
| Performance analysis node | Implemented |
| Personalized recommendation generation | Implemented |
| Seven-day study plan generation | Implemented |
| Existing readiness score retrieval | Implemented |
| LangGraph approval checkpoint | Implemented |
| In-memory checkpointing | Implemented |
| `/analyze` endpoint | Implemented |
| `/approve` endpoint | Implemented |
| `/cancel` endpoint | Implemented |
| Workflow status endpoint | Implemented |
| Existing dashboard Performance Agent panel | Implemented |
| Frontend approval dialog integration | Pending |
| Genuine live node-progress streaming | Pending |
| Persistent production checkpointer | Pending |
| Metadata-only Supabase approval audit | Pending |

---

## 16. Future Enhancements

- Add persistent LangGraph checkpointing.
- Implement genuine live node-progress updates.
- Complete the frontend approval and cancellation interface.
- Implement metadata-only approval audit logging.
- Improve error handling and workflow recovery.
- Add automated integration tests.
- Improve visualization of student skill gaps and learning progress.

---

## 17. Project Information

**Project Name:** LearnAI – AI Student Learning & Career Success Platform

**Module:** AI Performance & Placement Readiness Agent

**Backend Repository:**  
https://github.com/venkatakavyavadlamudi/learnai_agent

**Backend Deployment:**  
https://learnai-performance-agent-production.up.railway.app

**API Documentation:**  
https://learnai-performance-agent-production.up.railway.app/docs

**Core Technologies:**  
Python, FastAPI, LangChain, LangGraph, Groq LLM, Supabase, and Railway.

---

## 18. Conclusion

The LearnAI AI Performance & Placement Readiness Agent demonstrates how an AI-powered workflow can retrieve student information, analyze academic performance, identify technical skill gaps, and generate personalized learning recommendations.

By combining FastAPI, LangGraph, Groq LLM, and Supabase, the system provides a structured and authenticated student-analysis workflow.

The approval checkpoint introduces user control over workflow completion, while the analysis-only data approach ensures generated recommendations and study plans are not automatically persisted as student records.

The project provides a foundation for an integrated AI learning and placement-readiness assistant within the LearnAI platform.
