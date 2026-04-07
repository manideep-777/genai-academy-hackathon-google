"""
Task Agent - Converts goals into actionable tasks.

Capabilities:
- Break down goals into specific tasks
- Assign duration estimates
- Set priority levels based on deadlines
- Associate with goal types
"""
import json
import re
from typing import Dict, Any, List
import google.generativeai as genai
from rate_limiter import with_retry


TASK_GENERATION_PROMPT = """You are a Task Generation Agent. Convert goals into actionable tasks.

Goals:
{goals}

Deadlines:
{deadlines}

Goal Type: {goal_type}

Generate tasks and return ONLY valid JSON (no markdown, no code blocks):
{{
  "tasks": [
    {{
      "id": "task_1",
      "title": "Specific actionable task title",
      "duration": 60,
      "priority": "high|medium|low",
      "deadline": "deadline description or null",
      "goal_type": "{goal_type}",
      "status": "pending"
    }}
  ]
}}

RULES:
1. Be specific and actionable (e.g., "Review interview questions" not "prepare")
2. Duration in minutes (15, 30, 45, 60, 90, 120)
3. Priority based on deadlines:
   - "tonight" or before fixed event → high
   - "tomorrow" → medium to high
   - later → medium to low
4. Break large goals into 3-7 smaller tasks (30-120 min each)
5. Include preparation tasks for events

Example for "prepare for interview":
- "Research company background" (30 min, medium)
- "Review common interview questions" (45 min, high)
- "Practice behavioral responses" (60 min, high)
- "Prepare questions to ask" (30 min, medium)

Return ONLY the JSON object."""


@with_retry
async def generate_tasks(goals: List[str], context: Dict[str, Any], api_key: str) -> Dict[str, Any]:
    """
    Generate actionable tasks from goals and context.
    
    Args:
        goals: List of main goals
        context: Context from Context Agent
        api_key: Google API key
    
    Returns:
        List of tasks with duration and priority
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')  # Only supported model in v1beta
    
    goals_str = "\n".join(f"- {g}" for g in goals) if goals else "- Complete the day's activities"
    
    deadlines = context.get("deadlines", [])
    deadlines_str = "\n".join(f"- {d.get('task', 'Task')} ({d.get('deadline_type', 'none')})" for d in deadlines)
    if not deadlines_str:
        deadlines_str = "- None specified"
    
    prompt = TASK_GENERATION_PROMPT.format(
        goals=goals_str,
        deadlines=deadlines_str,
        goal_type=context.get("goal_type", "other")
    )
    
    try:
        response = model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Clean markdown
        if "```" in result_text:
            result_text = re.sub(r'```(?:json)?\s*|\s*```', '', result_text).strip()
        
        task_data = json.loads(result_text)
        
        return {
            "success": True,
            "tasks": task_data.get("tasks", []),
            "message": f"Generated {len(task_data.get('tasks', []))} tasks"
        }
    
    except json.JSONDecodeError as e:
        # Fallback tasks
        tasks = []
        for i, goal in enumerate(goals or ["Complete task"], 1):
            tasks.append({
                "id": f"task_{i}",
                "title": goal,
                "duration": 60,
                "priority": "medium",
                "deadline": None,
                "goal_type": context.get("goal_type", "other"),
                "status": "pending"
            })
        
        return {
            "success": False,
            "tasks": tasks,
            "message": f"JSON parsing failed, using fallback: {str(e)}"
        }
    
    except Exception as e:
        return {
            "success": False,
            "tasks": [{
                "id": "task_1",
                "title": goals[0] if goals else "Complete task",
                "duration": 60,
                "priority": "medium",
                "deadline": None,
                "goal_type": context.get("goal_type", "other"),
                "status": "pending"
            }],
            "message": f"Task generation failed: {str(e)}"
        }
