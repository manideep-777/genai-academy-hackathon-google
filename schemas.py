"""
Pydantic models for API requests, responses, and internal data structures.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime


# ==================== API Models ====================

class PlanRequest(BaseModel):
    """Request model for /plan-day endpoint"""
    goal: str = Field(..., description="User's planning goal in natural language")


class Task(BaseModel):
    """Task model"""
    id: str
    title: str
    duration: int = Field(..., description="Duration in minutes")
    priority: Literal["high", "medium", "low"]
    deadline: Optional[str] = None
    goal_type: Literal["study", "work", "personal", "health", "creative", "other"] = "other"
    status: Literal["pending", "scheduled", "completed"] = "pending"


class ScheduleItem(BaseModel):
    """Schedule item (task or break)"""
    type: Literal["task", "break", "event"]
    start_time: str = Field(..., description="HH:MM format")
    end_time: str = Field(..., description="HH:MM format")
    task_id: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None


class PlanResponse(BaseModel):
    """Response model for /plan-day endpoint"""
    tasks: List[Task]
    schedule: List[ScheduleItem]
    notes: str


# ==================== Agent Internal Models ====================

class FixedEvent(BaseModel):
    """Fixed event with specific time"""
    title: str
    start_time: str
    end_time: str
    date: Optional[str] = None


class Deadline(BaseModel):
    """Deadline constraint"""
    task: str
    deadline_type: Literal["tonight", "tomorrow", "this_week", "next_week", "specific"]
    specific_time: Optional[str] = None


class AvailabilityWindow(BaseModel):
    """Time window when user is available"""
    type: Literal["after", "before", "between", "only"]
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    description: str


class UserPreferences(BaseModel):
    """User preferences for scheduling"""
    focus_block_duration: Optional[int] = None
    break_frequency: Optional[int] = 60
    break_duration: Optional[int] = 15
    preferred_time: Optional[Literal["morning", "afternoon", "evening"]] = None


class ContextExtraction(BaseModel):
    """Output from Context Agent"""
    fixed_events: List[FixedEvent] = []
    deadlines: List[Deadline] = []
    availability: List[AvailabilityWindow] = []
    preferences: UserPreferences = UserPreferences()
    goal_type: Literal["study", "work", "personal", "health", "creative", "other"] = "other"
    goals: List[str] = []
