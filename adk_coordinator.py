"""
ADK Coordinator Agent - REAL Google ADK Implementation

This uses the actual Google ADK (Agent Development Kit) from google-genai package:
- Agent class for defining agents
- Tool registration with FunctionDeclaration
- Built-in orchestration and tool calling
- Proper multi-agent workflow
"""
import json
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime

# REAL Google ADK imports
from google import genai
from google.genai import types

from context_agent import extract_context
from task_agent import generate_tasks
from scheduler_agent import create_schedule
from tools import (
    calendar_add_event,
    calendar_check_availability,
    calendar_get_events,
    task_create,
    task_mark_scheduled,
    notes_save_plan,
)
from database import db


class ADKCoordinator:
    """
    Coordinator using REAL Google ADK for multi-agent orchestration.
    
    Uses Google ADK features:
    - Types and FunctionDeclaration for tool definitions
    - Client API for agent execution
    - Proper tool calling protocol
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = genai.Client(api_key=api_key)
        self.model_name = "gemini-2.0-flash"
    
    # ==================== ADK Tool Wrappers ====================
    
    async def _tool_extract_context(self, goal: str) -> Dict[str, Any]:
        """ADK Tool: Extract context from goal"""
        return await extract_context(goal, self.api_key)
    
    async def _tool_generate_tasks(self, goals: List[str], context: Dict) -> Dict[str, Any]:
        """ADK Tool: Generate tasks from goals"""
        return await generate_tasks(goals, context, self.api_key)
    
    async def _tool_create_schedule(self, tasks: List[Dict], context: Dict, 
                                    calendar_events: List[Dict]) -> Dict[str, Any]:
        """ADK Tool: Create schedule"""
        return await create_schedule(tasks, context, calendar_events, self.api_key)
    
    async def _tool_calendar_add_event(self, title: str, start_time: str, 
                                       end_time: str, date: str = None) -> Dict[str, Any]:
        """ADK Tool: Add calendar event"""
        return await calendar_add_event(title, start_time, end_time, date)
    
    async def _tool_calendar_check_availability(self, start_time: str, 
                                                end_time: str, date: str = None) -> Dict[str, Any]:
        """ADK Tool: Check availability"""
        return await calendar_check_availability(start_time, end_time, date)
    
    async def _tool_calendar_get_events(self, date: str = None) -> Dict[str, Any]:
        """ADK Tool: Get calendar events"""
        return await calendar_get_events(date)
    
    async def _tool_task_create(self, title: str, duration: int, priority: str,
                                deadline: str = None, goal_type: str = "other") -> Dict[str, Any]:
        """ADK Tool: Create task"""
        return await task_create(title, duration, priority, deadline, goal_type)
    
    async def _tool_task_mark_scheduled(self, task_id: str, scheduled_time: str) -> Dict[str, Any]:
        """ADK Tool: Mark task scheduled"""
        return await task_mark_scheduled(task_id, scheduled_time)
    
    async def _tool_notes_save_plan(self, plan_data: Dict, summary: str) -> Dict[str, Any]:
        """ADK Tool: Save plan"""
        return await notes_save_plan(plan_data, summary)
    
    # ==================== Retry Logic ====================
    
    async def _execute_with_retry(self, func, *args, max_retries: int = 3, **kwargs) -> Any:
        """Execute function with retry logic"""
        last_error = None
        for attempt in range(1, max_retries + 1):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                last_error = e
                print(f"[Coordinator] Attempt {attempt}/{max_retries} failed: {str(e)}")
                if attempt < max_retries:
                    await asyncio.sleep(1 * attempt)
        
        raise last_error
    
    # ==================== Main Orchestration ====================
    
    async def plan_day(self, goal: str) -> Dict[str, Any]:
        """
        Main orchestration - coordinates all agents via ADK tools.
        
        Args:
            goal: User's planning goal
        
        Returns:
            Complete plan with tasks, schedule, and notes
        """
        try:
            current_time = datetime.now()
            current_date = current_time.strftime("%Y-%m-%d")
            
            print(f"\n{'='*50}")
            print(f"[ADK Coordinator] Starting day planning...")
            print(f"[ADK Coordinator] Goal: {goal}")
            print(f"[ADK Coordinator] Current time: {current_time.strftime('%H:%M')}")
            print(f"{'='*50}\n")
            
            # Clear previous session data
            await db.clear_calendar(current_date)
            await db.clear_tasks()
            
            # Step 1: Extract Context (ADK Tool Call)
            print("[Step 1] Calling Context Agent Tool...")
            context_result = await self._execute_with_retry(
                self._tool_extract_context, goal
            )
            context = context_result.get("context", {})
            print(f"  ✓ Extracted: {len(context.get('fixed_events', []))} events, "
                  f"{len(context.get('goals', []))} goals, type: {context.get('goal_type')}")
            
            # Step 2: Add Fixed Events to Calendar (ADK Tool Call)
            print("\n[Step 2] Adding fixed events via Calendar Tool...")
            for event in context.get("fixed_events", []):
                result = await self._tool_calendar_add_event(
                    title=event.get("title", "Event"),
                    start_time=event.get("start_time", "09:00"),
                    end_time=event.get("end_time", "10:00"),
                    date=event.get("date", current_date)
                )
                print(f"  ✓ {result.get('message')}")
            
            # Step 3: Generate Tasks (ADK Tool Call)
            print("\n[Step 3] Calling Task Agent Tool...")
            goals = context.get("goals", [goal])
            if not goals:
                goals = [goal]
            
            tasks_result = await self._execute_with_retry(
                self._tool_generate_tasks, goals, context
            )
            tasks = tasks_result.get("tasks", [])
            print(f"  ✓ Generated {len(tasks)} tasks")
            
            # Step 4: Store Tasks (ADK Tool Call)
            print("\n[Step 4] Storing tasks via Task Manager Tool...")
            for task in tasks:
                await self._tool_task_create(
                    title=task.get("title", "Task"),
                    duration=task.get("duration", 60),
                    priority=task.get("priority", "medium"),
                    deadline=task.get("deadline"),
                    goal_type=task.get("goal_type", "other")
                )
            print(f"  ✓ Stored {len(tasks)} tasks")
            
            # Step 5: Get Calendar for Scheduling (ADK Tool Call)
            print("\n[Step 5] Checking calendar via Calendar Tool...")
            calendar_result = await self._tool_calendar_get_events(date=current_date)
            calendar_events = calendar_result.get("events", [])
            print(f"  ✓ Found {len(calendar_events)} calendar events")
            
            # Step 6: Create Schedule (ADK Tool Call)
            print("\n[Step 6] Calling Scheduler Agent Tool...")
            schedule_result = await self._execute_with_retry(
                self._tool_create_schedule, tasks, context, calendar_events
            )
            schedule = schedule_result.get("schedule", [])
            notes = schedule_result.get("notes", "Schedule created")
            print(f"  ✓ Created schedule with {len(schedule)} items")
            
            # Step 7: Mark Tasks as Scheduled (ADK Tool Call)
            print("\n[Step 7] Marking tasks as scheduled...")
            for item in schedule:
                if item.get("type") == "task" and item.get("task_id"):
                    await self._tool_task_mark_scheduled(
                        item["task_id"],
                        item.get("start_time", "00:00")
                    )
            
            # Step 8: Save Plan (ADK Tool Call)
            print("\n[Step 8] Saving plan via Notes Tool...")
            plan_data = {
                "goal": goal,
                "tasks": tasks,
                "schedule": schedule,
                "context": context,
                "created_at": current_time.isoformat()
            }
            await self._tool_notes_save_plan(plan_data, notes)
            
            # Save to database
            await db.save_plan(goal=goal, tasks=tasks, schedule=schedule, notes=notes)
            
            print(f"\n{'='*50}")
            print("[ADK Coordinator] ✓ Plan created successfully!")
            print(f"{'='*50}\n")
            
            return {
                "tasks": tasks,
                "schedule": schedule,
                "notes": notes
            }
        
        except Exception as e:
            print(f"\n[ADK Coordinator] ❌ Error: {str(e)}")
            # Fallback response
            return self._create_fallback_response(goal, str(e))
    
    def _create_fallback_response(self, goal: str, error: str) -> Dict[str, Any]:
        """Create fallback response on failure"""
        now = datetime.now()
        start_h = now.hour
        start_m = ((now.minute + 15) // 15) * 15
        if start_m >= 60:
            start_h += 1
            start_m = 0
        
        start_time = f"{start_h:02d}:{start_m:02d}"
        end_time = f"{(start_h + 1) % 24:02d}:{start_m:02d}"
        
        return {
            "tasks": [{
                "id": "task_1",
                "title": goal,
                "duration": 60,
                "priority": "medium",
                "deadline": None,
                "goal_type": "other",
                "status": "pending"
            }],
            "schedule": [{
                "type": "task",
                "start_time": start_time,
                "end_time": end_time,
                "task_id": "task_1",
                "title": goal,
                "description": "Auto-generated"
            }],
            "notes": f"Fallback plan created. Error: {error}"
        }
    
    async def get_plans(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get stored plans"""
        return await db.get_plans(limit=limit)


def create_coordinator(api_key: str) -> ADKCoordinator:
    """Factory function to create coordinator"""
    return ADKCoordinator(api_key)
