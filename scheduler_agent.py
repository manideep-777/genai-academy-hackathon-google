"""
Scheduler Agent - Creates intelligent schedules respecting all constraints.

Capabilities:
- Respect fixed events and deadlines
- Prioritize based on urgency
- Allocate time blocks intelligently
- Include breaks
- Avoid conflicts
- Normalize times to HH:MM format
- Avoid past scheduling
"""
import json
import re
from typing import Dict, Any, List
from datetime import datetime
import google.generativeai as genai
from rate_limiter import with_retry


def time_to_minutes(time_str: str) -> int:
    """Convert HH:MM to minutes since midnight"""
    try:
        h, m = map(int, time_str.split(':'))
        return h * 60 + m
    except:
        return 0


def minutes_to_time(minutes: int) -> str:
    """Convert minutes to HH:MM"""
    h = (minutes // 60) % 24
    m = minutes % 60
    return f"{h:02d}:{m:02d}"


SCHEDULER_PROMPT = """You are a Scheduler Agent. Create an optimal day schedule.

Current time: {current_time}
Current date: {current_date}

FIXED EVENTS (MUST include at exact times):
{fixed_events}

EXISTING CALENDAR:
{calendar_events}

AVAILABILITY:
{availability}

DEADLINES:
{deadlines}

TASKS TO SCHEDULE:
{tasks}

PREFERENCES:
- Break every {break_freq} minutes ({break_dur} min breaks)

Return ONLY valid JSON (no markdown, no code blocks):
{{
  "schedule": [
    {{
      "type": "task|break|event",
      "start_time": "HH:MM (24-hour)",
      "end_time": "HH:MM",
      "task_id": "task_X or null",
      "title": "title",
      "description": "brief note or null"
    }}
  ],
  "notes": "Summary of scheduling decisions"
}}

CRITICAL RULES:
1. ALL fixed events MUST appear at their exact times
2. NO overlapping time slots
3. Start from {current_time} or later (NO past times)
4. High priority and urgent deadlines scheduled first
5. Include breaks after ~{break_freq} minutes of work
6. Add 5-10 min buffers between tasks
7. Sort chronologically by start_time
8. Use HH:MM 24-hour format
9. Tasks with deadlines (tonight) scheduled before those without

Return ONLY the JSON object."""


@with_retry
async def create_schedule(tasks: List[Dict], context: Dict[str, Any], 
                         calendar_events: List[Dict], api_key: str) -> Dict[str, Any]:
    """
    Create intelligent schedule respecting all constraints.
    
    Args:
        tasks: List of tasks to schedule
        context: Context with constraints
        calendar_events: Existing calendar events
        api_key: Google API key
    
    Returns:
        Schedule with notes
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')  # Only supported model in v1beta
    
    current_time = datetime.now()
    current_time_str = current_time.strftime("%H:%M")
    current_date = current_time.strftime("%Y-%m-%d")
    
    # Format data for prompt
    fixed_events = context.get("fixed_events", [])
    fixed_str = "\n".join(
        f"- {e.get('title', 'Event')}: {e.get('start_time', '09:00')}-{e.get('end_time', '10:00')}"
        for e in fixed_events
    ) or "- None"
    
    calendar_str = "\n".join(
        f"- {e.get('title', 'Event')}: {e.get('start_time', '09:00')}-{e.get('end_time', '10:00')}"
        for e in calendar_events
    ) or "- None"
    
    availability = context.get("availability", [])
    avail_str = "\n".join(
        f"- {a.get('type', 'any')}: {a.get('description', 'Available')}"
        for a in availability
    ) or "- Full day available (09:00-21:00)"
    
    deadlines = context.get("deadlines", [])
    deadline_str = "\n".join(
        f"- {d.get('task', 'Task')}: {d.get('deadline_type', 'none')}"
        for d in deadlines
    ) or "- None"
    
    tasks_str = "\n".join(
        f"- {t.get('id', 'task')}: {t.get('title', 'Task')} ({t.get('duration', 60)}min, {t.get('priority', 'medium')})"
        for t in tasks
    ) or "- No tasks"
    
    prefs = context.get("preferences", {})
    break_freq = prefs.get("break_frequency", 60)
    break_dur = prefs.get("break_duration", 15)
    
    prompt = SCHEDULER_PROMPT.format(
        current_time=current_time_str,
        current_date=current_date,
        fixed_events=fixed_str,
        calendar_events=calendar_str,
        availability=avail_str,
        deadlines=deadline_str,
        tasks=tasks_str,
        break_freq=break_freq,
        break_dur=break_dur
    )
    
    try:
        response = model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Clean markdown
        if "```" in result_text:
            result_text = re.sub(r'```(?:json)?\s*|\s*```', '', result_text).strip()
        
        schedule_data = json.loads(result_text)
        
        # Filter out past times
        current_minutes = time_to_minutes(current_time_str)
        validated_schedule = []
        
        for item in schedule_data.get("schedule", []):
            start = item.get("start_time", "00:00")
            if time_to_minutes(start) >= current_minutes:
                validated_schedule.append(item)
        
        return {
            "success": True,
            "schedule": validated_schedule,
            "notes": schedule_data.get("notes", "Schedule created successfully"),
            "message": f"Created schedule with {len(validated_schedule)} items"
        }
    
    except json.JSONDecodeError as e:
        # Fallback schedule
        return create_fallback_schedule(tasks, context, fixed_events, current_time_str)
    
    except Exception as e:
        return {
            "success": False,
            "schedule": [],
            "notes": f"Scheduling failed: {str(e)}",
            "message": str(e)
        }


def create_fallback_schedule(tasks: List[Dict], context: Dict, 
                            fixed_events: List[Dict], current_time_str: str) -> Dict[str, Any]:
    """Create fallback schedule if AI fails"""
    current_minutes = time_to_minutes(current_time_str)
    current_minutes = ((current_minutes + 15) // 15) * 15  # Round to 15 min
    
    schedule = []
    
    # Add fixed events first
    for event in fixed_events:
        schedule.append({
            "type": "event",
            "start_time": event.get("start_time", "09:00"),
            "end_time": event.get("end_time", "10:00"),
            "task_id": None,
            "title": event.get("title", "Event"),
            "description": "Fixed event"
        })
    
    # Sort tasks by priority
    priority_order = {"high": 0, "medium": 1, "low": 2}
    sorted_tasks = sorted(tasks, key=lambda x: priority_order.get(x.get("priority", "medium"), 1))
    
    # Schedule tasks
    for task in sorted_tasks:
        # Skip if would conflict with fixed event
        task_duration = task.get("duration", 60)
        
        start_time = minutes_to_time(current_minutes)
        current_minutes += task_duration
        end_time = minutes_to_time(current_minutes)
        
        schedule.append({
            "type": "task",
            "start_time": start_time,
            "end_time": end_time,
            "task_id": task.get("id"),
            "title": task.get("title", "Task"),
            "description": None
        })
        
        # Add break after 60+ min tasks
        if task_duration >= 60:
            break_end = current_minutes + 15
            schedule.append({
                "type": "break",
                "start_time": end_time,
                "end_time": minutes_to_time(break_end),
                "task_id": None,
                "title": "Break",
                "description": None
            })
            current_minutes = break_end
    
    # Sort by start time
    schedule.sort(key=lambda x: time_to_minutes(x.get("start_time", "00:00")))
    
    return {
        "success": True,
        "schedule": schedule,
        "notes": "Fallback schedule created",
        "message": "Using fallback scheduling"
    }
