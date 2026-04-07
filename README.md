# Multi-Agent Smart Day Planner

AI-powered day planning using Google ADK, Gemini, and FastAPI.

## Features

- **Multi-Agent Architecture**: Coordinator, Context, Task, and Scheduler agents
- **MCP-Style Tools**: Calendar, Task Manager, and Notes tools
- **Intelligent Scheduling**: Respects constraints, deadlines, and preferences
- **Production Ready**: FastAPI, SQLite, Docker, Cloud Run support

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ADK Coordinator Agent                     │
│                  (Orchestrates via ADK Tools)                │
└─────────────────────────┬───────────────────────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        ▼                 ▼                 ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│ Context Agent │ │  Task Agent   │ │Scheduler Agent│
│ Extract:      │ │ Generate:     │ │ Create:       │
│ - Events      │ │ - Tasks       │ │ - Schedule    │
│ - Deadlines   │ │ - Priorities  │ │ - Breaks      │
│ - Preferences │ │ - Durations   │ │ - Buffers     │
└───────────────┘ └───────────────┘ └───────────────┘
        │                 │                 │
        └─────────────────┼─────────────────┘
                          ▼
        ┌─────────────────────────────────────┐
        │           MCP-Style Tools           │
        │ Calendar │ Task Manager │ Notes     │
        └─────────────────────────────────────┘
                          │
                          ▼
        ┌─────────────────────────────────────┐
        │         SQLite Database             │
        └─────────────────────────────────────┘
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set API Key

```bash
# Copy example env file
cp .env.example .env

# Edit .env and add your Google API key
GOOGLE_API_KEY=your_api_key_here
```

### 3. Run the Server

```bash
python main.py
```

Or with uvicorn directly:

```bash
uvicorn main:app --host 0.0.0.0 --port 8080 --reload
```

### 4. Test the API

```bash
# Health check
curl http://localhost:8080/health

# Create a plan
curl -X POST http://localhost:8080/plan-day \
  -H "Content-Type: application/json" \
  -d '{"goal": "I have a meeting at 5pm and need to prepare for interview"}'

# Get stored plans
curl http://localhost:8080/plans
```

## API Endpoints

### POST /plan-day

Create a day plan from natural language goal.

**Request:**
```json
{
  "goal": "I have a meeting at 5pm and need to prepare for interview"
}
```

**Response:**
```json
{
  "tasks": [
    {
      "id": "task_1",
      "title": "Research company background",
      "duration": 30,
      "priority": "medium",
      "goal_type": "work",
      "status": "pending"
    }
  ],
  "schedule": [
    {
      "type": "task",
      "start_time": "14:00",
      "end_time": "14:30",
      "task_id": "task_1",
      "title": "Research company background"
    },
    {
      "type": "event",
      "start_time": "17:00",
      "end_time": "18:00",
      "title": "Meeting"
    }
  ],
  "notes": "Schedule prioritizes interview prep before 5pm meeting"
}
```

### GET /plans

Retrieve stored plans.

### GET /health

Health check endpoint.

## Example Scenarios

1. **Time-based**: "Meeting at 5pm, prepare for interview"
2. **Deadline-focused**: "Finish report by tomorrow and study tonight"
3. **Availability**: "Free after 2pm, need to workout and do code reviews"
4. **Preference-based**: "Need 2-hour focus time for deep work"
5. **Complex**: "Meeting at 10am and 3pm, deadline tonight, breaks every hour"

## Docker Deployment

### Build and Run Locally

```bash
# Build image
docker build -t day-planner .

# Run container
docker run -p 8080:8080 -e GOOGLE_API_KEY=your_key day-planner
```

### Deploy to Google Cloud Run

```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Build and deploy
gcloud run deploy day-planner \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=your_key \
  --port 8080
```

## Project Structure

```
├── main.py              # FastAPI application
├── adk_coordinator.py   # ADK Coordinator (orchestration)
├── context_agent.py     # Context extraction agent
├── task_agent.py        # Task generation agent
├── scheduler_agent.py   # Scheduling agent
├── tools.py             # MCP-style tools
├── database.py          # SQLite database layer
├── schemas.py           # Pydantic models
├── requirements.txt     # Dependencies
├── Dockerfile           # Docker configuration
└── .env.example         # Environment template
```

## License

MIT
