"""
Multi-Agent Smart Day Planner - FastAPI Application

Endpoints:
- POST /plan-day: Create a day plan from natural language goal
- GET /plans: Retrieve stored plans
- GET /health: Health check
"""
import os
from contextlib import asynccontextmanager
from typing import List
from dotenv import load_dotenv

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from database import db
from coordinator_optimized import create_coordinator  # OPTIMIZED: 1 API call instead of 3
from schemas import PlanRequest, PlanResponse, Task, ScheduleItem

# Load environment variables
load_dotenv()

# Get API key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    print("⚠️  WARNING: GOOGLE_API_KEY not set. Set it in .env file or environment.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - initialize database"""
    print("🚀 Starting Multi-Agent Smart Day Planner...")
    await db.init_db()
    print("✓ Database initialized")
    yield
    print("👋 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title="Multi-Agent Smart Day Planner",
    description="AI-powered day planning using Google ADK and Gemini",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== API Endpoints ====================

@app.get("/")
async def root():
    """Serve the web UI"""
    return FileResponse("index.html")


@app.get("/api")
async def api_root():
    """API information endpoint"""
    return {
        "message": "Multi-Agent Smart Day Planner API",
        "version": "1.0.0",
        "endpoints": {
            "POST /plan-day": "Create a day plan",
            "GET /plans": "Get stored plans",
            "GET /health": "Health check"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "api_key_configured": bool(GOOGLE_API_KEY)
    }


@app.post("/plan-day", response_model=PlanResponse)
async def plan_day(request: PlanRequest):
    """
    Create a day plan from natural language goal.
    
    Example inputs:
    - "I have a meeting at 5pm and need to prepare for interview"
    - "Finish project report by tomorrow and study for exam tonight"
    - "Free after 2pm, need to workout and complete 3 code reviews"
    """
    if not GOOGLE_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="GOOGLE_API_KEY not configured. Set it in .env file."
        )
    
    if not request.goal or len(request.goal.strip()) < 5:
        raise HTTPException(
            status_code=400,
            detail="Goal must be at least 5 characters"
        )
    
    try:
        # Create coordinator and plan
        coordinator = create_coordinator(GOOGLE_API_KEY)
        result = await coordinator.plan_day(request.goal)
        
        # Convert to response model
        tasks = [
            Task(
                id=t.get("id", f"task_{i}"),
                title=t.get("title", "Task"),
                duration=t.get("duration", 60),
                priority=t.get("priority", "medium"),
                deadline=t.get("deadline"),
                goal_type=t.get("goal_type", "other"),
                status=t.get("status", "pending")
            )
            for i, t in enumerate(result.get("tasks", []))
        ]
        
        schedule = [
            ScheduleItem(
                type=s.get("type", "task"),
                start_time=s.get("start_time", "09:00"),
                end_time=s.get("end_time", "10:00"),
                task_id=s.get("task_id"),
                title=s.get("title"),
                description=s.get("description")
            )
            for s in result.get("schedule", [])
        ]
        
        return PlanResponse(
            tasks=tasks,
            schedule=schedule,
            notes=result.get("notes", "Plan created successfully")
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Planning failed: {str(e)}"
        )


class StoredPlan(BaseModel):
    """Stored plan model"""
    id: int
    goal: str
    tasks: List[dict]
    schedule: List[dict]
    notes: str
    created_at: str


@app.get("/plans", response_model=List[StoredPlan])
async def get_plans(limit: int = 10):
    """Get stored plans"""
    try:
        plans = await db.get_plans(limit=limit)
        return [
            StoredPlan(
                id=p["id"],
                goal=p["goal"],
                tasks=p["tasks"],
                schedule=p["schedule"],
                notes=p["notes"] or "",
                created_at=str(p["created_at"]) if p["created_at"] else ""
            )
            for p in plans
        ]
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve plans: {str(e)}"
        )


# ==================== Run Server ====================

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8080))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
