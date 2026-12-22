# LearnAI – AI Performance & Placement Readiness Agent

## Overview

The LearnAI Performance Agent is an AI-powered student performance analysis and placement readiness assistant developed using Python, FastAPI, LangChain, LangGraph, Groq LLM, and Supabase.

The agent analyzes a student's existing academic performance, identifies strengths and skill gaps, generates personalized improvement recommendations, and creates a seven-day study plan based on the student's enrolled course.

It helps students understand their current learning progress and take actionable steps toward improving their technical skills and placement preparation.

## Features

### 1. Student Data Retrieval
- Retrieves student information from Supabase.
- Fetches existing academic performance metrics.
- Retrieves enrolled course and available learning topics.
- Collects skill assessments and learning activity history.

### 2. Performance Analysis
- Analyzes course completion.
- Evaluates quiz and assignment performance.
- Reviews practice accuracy and study hours.
- Examines mock interview performance.
- Identifies strong skills and skills requiring improvement.

### 3. Placement Readiness Insights
- Retrieves the existing placement readiness score.
- Displays the existing readiness band.
- Uses stored performance data to understand student progress.
- Does not independently calculate or replace the existing readiness score.

### 4. Personalized Recommendations
- Uses Groq LLM to generate personalized recommendations.
- Provides practical suggestions based on performance metrics.
- Recommends improvements for identified skill gaps.
- Provides guidance for better learning consistency.

### 5. Seven-Day Personalized Study Plan
- Generates a structured seven-day learning plan.
- Uses topics from the student's enrolled course.
- Organizes learning activities by day.
- Provides estimated study time based on available study-hour data.

### 6. Secure Authentication
- Integrates Supabase authentication.
- Validates user access tokens.
- Checks student record ownership before analysis.
- Protects student-specific information.

## Agent Workflow

The agent is implemented using LangGraph with three processing nodes.

\`\`\`text
       Student Request
              |
              v
       FastAPI Endpoint
              |
              v
    Supabase Authentication
              |
              v
      Fetch Student Data
              |
              v
     Performance Analysis
              |
              v
   Generate Recommendations
              |
              v
      Generate Study Plan
              |
              v
        Final Response
\`\`\`

### LangGraph Nodes

| Node | Description |
|---|---|
| `fetch_data` | Retrieves student information, performance data, course details, and learning history from Supabase. |
| `performance_analysis` | Analyzes performance metrics and identifies strong and weak skills. |
| `recommendations` | Generates AI-powered recommendations and a seven-day study plan. |

## Technologies Used

- Python
- FastAPI
- LangChain
- LangGraph
- Groq LLM
- Supabase
- Pydantic
- Uvicorn
- Railway

## Project Structure

\`\`\`text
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
└── README.md
\`\`\`

## Supabase Integration

The agent retrieves student information from these database tables:

| Table | Purpose |
|---|---|
| `students` | Student details and enrolled course |
| `student_features` | Existing readiness score and performance metrics |
| `courses` | Course information |
| `content_chunks` | Course modules and topics |
| `skill_assessments` | Skill assessment scores |
| `weekly_engagement` | Student engagement history |
| `practice_sessions` | Practice activity |
| `mock_interviews` | Mock interview performance |
| `submissions` | Assignment submission records |

## API Deployment

**Backend API:**

https://learnai-performance-agent-production.up.railway.app

**API Documentation:**

https://learnai-performance-agent-production.up.railway.app/docs

### Available Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks API availability |
| GET | `/health` | Health status |
| POST | `/analyze` | Authenticated student performance analysis |
| POST | `/analyze-local` | Local development testing only |

### Analyze Student

Endpoint:

`POST /analyze`

Request body:

\`\`\`json
{
  "student_id": "<STUDENT_ID>"
}
\`\`\`

Authorization:

`Bearer <SUPABASE_ACCESS_TOKEN>`

The API verifies the authenticated user and checks ownership of the requested student record before executing the agent.

The response contains:
- Readiness score and band
- Performance report
- Strong skills
- Weak skills
- Enrolled course information
- Personalized recommendations
- Seven-day study plan

## Installation and Execution

### Clone the repository

\`\`\`bash
git clone https://github.com/venkatakavyavadlamudi/learnai_agent.git
cd learnai_agent
\`\`\`

### Create a virtual environment

\`\`\`bash
python -m venv venv
\`\`\`

Activate it:

**Windows**
\`\`\`bash
venv\\Scripts\\activate
\`\`\`

**Linux / macOS**
\`\`\`bash
source venv/bin/activate
\`\`\`

### Install dependencies

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### Configure environment variables

Create a `.env` file:

\`\`\`env
GROQ_API_KEY=your_groq_api_key
SUPABASE_URL=your_supabase_url
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key
FRONTEND_ORIGINS=your_frontend_url
\`\`\`

Keep all credentials private. Never commit the `.env` file or expose the Supabase service-role key.

### Run the application

\`\`\`bash
uvicorn app.main:app --reload
\`\`\`

Open the API documentation:

http://127.0.0.1:8000/docs

## Testing

Run the agent test script:

\`\`\`bash
python test_agent.py
\`\`\`

Check the deployed API health:

https://learnai-performance-agent-production.up.railway.app/health

## Project Information

**Project Name:** LearnAI – AI Student Learning & Career Success Platform

**Module:** AI Performance & Placement Readiness Agent

**Backend Repository:** https://github.com/venkatakavyavadlamudi/learnai_agent

**Deployment:** Railway

**Core Implementation:** Python, LangChain, LangGraph, FastAPI, Groq, and Supabase
