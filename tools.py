"""
MCP-style Tools for Multi-Agent Smart Day Planner.
These tools are registered with Google ADK and used by the Coordinator Agent.
"""
import uuid
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from database import db


# ==================== Calendar Tool ====================

async def calendar_add_event(title: str, start_time: str, end_time: str, 
                             date: Optional[str] = None) -> Dict[str, Any]:
    """
    Add an event to the calendar.
    
    Args:
        title: Event title
        start_time: Start time in HH:MM format
        end_time: End time in HH:MM format
        date: Date in YYYY-MM-DD format (optional)
    
    Returns:
        Dict with success status and event_id
    """
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    
    event_id = f"event_{uuid.uuid4().hex[:8]}"
    
    # Check for conflicts
    available, conflicts = await db.check_availability(start_time, end_time, date)
    
    if not available:
        return {
            "success": False,
            "message": f"Time conflict with: {', '.join(conflicts)}",
            "event_id": None
        }
    
    success = await db.add_calendar_event(event_id, title, start_time, end_time, date)
    
    return {
        "success": success,
        "message": f"Event '{title}' added for {date} {start_time}-{end_time}" if success else "Failed to add event",
        "event_id": event_id if success else None
    }


async def calendar_check_availability(start_time: str, end_time: str, 
                                      date: Optional[str] = None) -> Dict[str, Any]:
    """Check if a time slot is available."""
    if not date:
        date = datetime.now().strftime("%Y-%m-%d")
    
    available, conflicts = await db.check_availability(start_time, end_time, date)
    
    return {
        "available": available,
        "conflicts": conflicts,
        "message": f"Time slot {start_time}-{end_time} is {'available' if available else 'conflicted'}"
    }


async def calendar_get_events(date: Optional[str] = None) -> Dict[str, Any]:
    """Get all events for a date."""
    events = await db.get_calendar_events(date)
    return {
        "success": True,
        "events": events,
        "count": len(events)
    }


# ==================== Task Manager Tool ====================

async def task_create(title: str, duration: int, priority: str, 
                     deadline: Optional[str] = None, 
                     goal_type: str = "other") -> Dict[str, Any]:
    """Create a new task."""
    task_id = f"task_{uuid.uuid4().hex[:8]}"
    
    success = await db.create_task(task_id, title, duration, priority, deadline, goal_type)
    
    return {
        "success": success,
        "message": f"Task '{title}' created" if success else "Failed to create task",
        "task_id": task_id if success else None,
        "task": {
            "id": task_id,
            "title": title,
            "duration": duration,
            "priority": priority,
            "deadline": deadline,
            "goal_type": goal_type,
            "status": "pending"
        } if success else None
    }


async def task_get(status: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve tasks with optional status filter."""
    tasks = await db.get_tasks(status)
    return {
        "success": True,
        "tasks": tasks,
        "count": len(tasks)
    }


async def task_mark_scheduled(task_id: str, scheduled_time: str) -> Dict[str, Any]:
    """Mark a task as scheduled."""
    success = await db.mark_task_scheduled(task_id, scheduled_time)
    return {
        "success": success,
        "message": f"Task {task_id} scheduled at {scheduled_time}" if success else "Failed to update task"
    }


# ==================== Notes Tool ====================

async def notes_save_plan(plan_data: Dict[str, Any], summary: str) -> Dict[str, Any]:
    """Save a plan summary."""
    note_id = await db.save_note(
        note_type="plan_summary",
        content=summary,
        metadata=plan_data
    )
    return {
        "success": True,
        "message": "Plan summary saved",
        "note_id": note_id
    }


async def notes_get_plans(limit: int = 10) -> Dict[str, Any]:
    """Get previous plan summaries."""
    notes = await db.get_notes(note_type="plan_summary", limit=limit)
    return {
        "success": True,
        "plans": notes,
        "count": len(notes)
    }


async def notes_save_context(context_data: Dict[str, Any]) -> Dict[str, Any]:
    """Save planning context."""
    note_id = await db.save_note(
        note_type="context",
        content=json.dumps(context_data),
        metadata=context_data
    )
    return {
        "success": True,
        "message": "Context saved",
        "note_id": note_id
    }


# Tool function mapping for ADK
TOOL_FUNCTIONS = {
    "calendar_add_event": calendar_add_event,
    "calendar_check_availability": calendar_check_availability,
    "calendar_get_events": calendar_get_events,
    "task_create": task_create,
    "task_get": task_get,
    "task_mark_scheduled": task_mark_scheduled,
    "notes_save_plan": notes_save_plan,
    "notes_get_plans": notes_get_plans,
    "notes_save_context": notes_save_context,
}
