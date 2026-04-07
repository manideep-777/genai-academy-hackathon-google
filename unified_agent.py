"""
Unified Agent - Combines Context, Task, and Scheduler into ONE API call
This reduces quota usage from 3 calls to 1 call per request (66% reduction)
"""
import json
import re
from typing import Dict, Any
from datetime import datetime
import google.generativeai as genai
from rate_limiter import with_retry


@with_retry
async def unified_planning_agent(goal: str, api_key: str) -> Dict[str, Any]:
    """
    Single agent that does everything: extract context, generate tasks, create schedule.
    
    This is more efficient than 3 separate agents:
    - Reduces API calls from 3 to 1 (66% quota savings)
    - Faster response time
    - Consistent reasoning across all planning aspects
    
    Args:
        goal: User's planning goal/request
        api_key: Google API key
    
    Returns:
        Complete plan with context, tasks, and schedule
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')
    
    current_time = datetime.now()
    current_hour = current_time.hour
    current_minute = current_time.minute
    current_time_str = f"{current_hour:02d}:{current_minute:02d}"
    
    prompt = f"""You are an intelligent day planner AI. Analyze the user's goal and create a complete day plan in ONE response.

USER GOAL: {goal}
CURRENT TIME: {current_time_str}

Your task: Create a complete plan with THREE sections:

1. CONTEXT EXTRACTION
   Extract from the goal:
   - Fixed events (meetings, appointments with specific times)
   - Deadlines (tonight, tomorrow, next week, etc.)
   - Availability constraints (free after X, mornings only, etc.)
   - User preferences (focus time, break needs, etc.)
   - Goal type (study, work, personal, fitness, other)

2. TASK GENERATION
   Break down the goal into actionable tasks:
   - Each task needs: id, title, duration (minutes), priority (high/medium/low)
   - Set priority based on urgency/deadlines
   - Estimate realistic durations
   - Include prep tasks if needed

3. SCHEDULE CREATION
   Create a time-blocked schedule:
   - Respect all fixed events and time constraints
   - Place tasks around constraints logically
   - Avoid conflicts and overlaps
   - Include breaks for long sessions
   - Use HH:MM format (24-hour)
   - Don't schedule in the past (current time: {current_time_str})
   - Prioritize based on deadlines

CRITICAL RULES:
- If user mentions specific times (e.g., "meeting at 5pm"), INCLUDE them in schedule
- All times must be in HH:MM format (e.g., "14:00", "17:00")
- No overlapping time blocks
- Tasks before deadlines, not after
- Include short breaks (5-10 min) between focused work

Return ONLY this JSON (no markdown, no explanations):
{{
  "context": {{
    "fixed_events": [
      {{"event": "string", "time": "HH:MM", "duration": minutes}}
    ],
    "deadlines": [
      {{"task": "string", "deadline_type": "tonight|tomorrow|this_week|specific_time"}}
    ],
    "availability": {{
      "constraints": ["string"],
      "preferred_times": ["morning|afternoon|evening"]
    }},
    "preferences": {{
      "focus_duration": minutes,
      "break_frequency": minutes,
      "work_style": "focused|flexible"
    }},
    "goal_type": "study|work|personal|fitness|other"
  }},
  "tasks": [
    {{
      "id": "task_1",
      "title": "string",
      "duration": minutes,
      "priority": "high|medium|low",
      "deadline": "HH:MM or null",
      "goal_type": "study|work|personal|fitness|other"
    }}
  ],
  "schedule": [
    {{
      "time": "HH:MM",
      "task": "string",
      "duration": minutes,
      "type": "task|meeting|break|event"
    }}
  ],
  "summary": "Brief description of the plan"
}}

EXAMPLES:

Input: "I have a meeting at 5pm and need to prepare for interview"
Output:
{{
  "context": {{
    "fixed_events": [{{"event": "Meeting", "time": "17:00", "duration": 60}}],
    "deadlines": [{{"task": "Interview preparation", "deadline_type": "specific_time"}}],
    "availability": {{"constraints": ["Available until 17:00"], "preferred_times": ["afternoon"]}},
    "preferences": {{"focus_duration": 45, "break_frequency": 60, "work_style": "focused"}},
    "goal_type": "work"
  }},
  "tasks": [
    {{"id": "task_1", "title": "Research company background", "duration": 30, "priority": "high", "deadline": "17:00", "goal_type": "work"}},
    {{"id": "task_2", "title": "Prepare STAR examples", "duration": 45, "priority": "high", "deadline": "17:00", "goal_type": "work"}},
    {{"id": "task_3", "title": "Review common interview questions", "duration": 30, "priority": "medium", "deadline": "17:00", "goal_type": "work"}},
    {{"id": "task_4", "title": "Prepare questions to ask", "duration": 20, "priority": "medium", "deadline": "17:00", "goal_type": "work"}}
  ],
  "schedule": [
    {{"time": "14:00", "task": "Research company background", "duration": 30, "type": "task"}},
    {{"time": "14:30", "task": "Prepare STAR examples", "duration": 45, "type": "task"}},
    {{"time": "15:15", "task": "Break", "duration": 10, "type": "break"}},
    {{"time": "15:25", "task": "Review common interview questions", "duration": 30, "type": "task"}},
    {{"time": "15:55", "task": "Prepare questions to ask", "duration": 20, "type": "task"}},
    {{"time": "16:15", "task": "Final review and mental prep", "duration": 30, "type": "task"}},
    {{"time": "17:00", "task": "Meeting", "duration": 60, "type": "meeting"}}
  ],
  "summary": "Comprehensive interview preparation plan with company research, STAR examples, and question preparation, scheduled before 5pm meeting."
}}

Now create the plan for: {goal}
"""

    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        # Remove markdown code blocks if present
        text = re.sub(r'^```json\s*', '', text)
        text = re.sub(r'^```\s*', '', text)
        text = re.sub(r'\s*```$', '', text)
        text = text.strip()
        
        # Parse JSON
        result = json.loads(text)
        
        # Validate structure
        if not isinstance(result, dict):
            raise ValueError("Response is not a JSON object")
        
        # Ensure required fields exist with defaults
        result.setdefault("context", {})
        result.setdefault("tasks", [])
        result.setdefault("schedule", [])
        result.setdefault("summary", "Plan created successfully")
        
        return result
        
    except json.JSONDecodeError as e:
        print(f"JSON parsing error: {e}")
        print(f"Raw response: {text[:500]}")
        
        # Fallback: Return structured empty plan
        return {
            "context": {
                "fixed_events": [],
                "deadlines": [],
                "availability": {"constraints": [], "preferred_times": []},
                "preferences": {"focus_duration": 45, "break_frequency": 60, "work_style": "focused"},
                "goal_type": "other"
            },
            "tasks": [
                {
                    "id": "task_1",
                    "title": goal,
                    "duration": 60,
                    "priority": "medium",
                    "deadline": None,
                    "goal_type": "other"
                }
            ],
            "schedule": [],
            "summary": f"Error parsing AI response. Fallback plan created for: {goal}"
        }
    
    except Exception as e:
        print(f"Unified agent error: {e}")
        raise
