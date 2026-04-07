"""
Context Agent - Extracts planning context from natural language input.

Extracts:
- Fixed events (meetings with specific times)
- Deadlines (tonight, tomorrow, next week)
- Availability constraints (free after 2pm, mornings only)
- User preferences (focus blocks, breaks)
- Goal type classification (study, work, personal, etc.)
"""
import json
import re
from typing import Dict, Any
from datetime import datetime
import google.generativeai as genai
from rate_limiter import with_retry


CONTEXT_EXTRACTION_PROMPT = """You are a Context Extraction Agent. Extract planning context from the user's goal.

Current date: {current_date}
Current time: {current_time}

User goal: "{goal}"

Extract and return ONLY valid JSON (no markdown, no code blocks, no explanation):
{{
  "fixed_events": [
    {{
      "title": "event name",
      "start_time": "HH:MM (24-hour format)",
      "end_time": "HH:MM (assume 1 hour if not specified)",
      "date": "{current_date}"
    }}
  ],
  "deadlines": [
    {{
      "task": "task description",
      "deadline_type": "tonight|tomorrow|this_week|next_week|specific",
      "specific_time": "HH:MM if specific, else null"
    }}
  ],
  "availability": [
    {{
      "type": "after|before|between|only",
      "start_time": "HH:MM or null",
      "end_time": "HH:MM or null",
      "description": "description of constraint"
    }}
  ],
  "preferences": {{
    "focus_block_duration": null,
    "break_frequency": 60,
    "break_duration": 15,
    "preferred_time": null
  }},
  "goal_type": "study|work|personal|health|creative|other",
  "goals": ["list of main goals/tasks mentioned"]
}}

RULES:
- "meeting at 5pm" → fixed_event with start_time "17:00", end_time "18:00"
- "by tomorrow" → deadline with deadline_type "tomorrow"
- "free after 2pm" → availability with type "after", start_time "14:00"
- "interview prep" → goals list, goal_type "work"
- Use 24-hour time format (e.g., 17:00 not 5pm)
- Return ONLY the JSON object, nothing else"""


@with_retry
async def extract_context(goal: str, api_key: str) -> Dict[str, Any]:
    """
    Extract comprehensive context from user goal.
    
    Args:
        goal: Natural language planning goal
        api_key: Google API key
    
    Returns:
        Structured context with all extracted information
    """
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('gemini-2.0-flash')  # Only supported model in v1beta
    
    current_time = datetime.now()
    
    prompt = CONTEXT_EXTRACTION_PROMPT.format(
        current_date=current_time.strftime("%Y-%m-%d"),
        current_time=current_time.strftime("%H:%M"),
        goal=goal
    )
    
    try:
        response = model.generate_content(prompt)
        result_text = response.text.strip()
        
        # Clean markdown code blocks if present
        if "```" in result_text:
            result_text = re.sub(r'```(?:json)?\s*|\s*```', '', result_text).strip()
        
        context = json.loads(result_text)
        
        return {
            "success": True,
            "context": context,
            "message": "Context extracted successfully"
        }
    
    except json.JSONDecodeError as e:
        # Fallback context
        return {
            "success": False,
            "context": {
                "fixed_events": [],
                "deadlines": [],
                "availability": [],
                "preferences": {
                    "focus_block_duration": None,
                    "break_frequency": 60,
                    "break_duration": 15,
                    "preferred_time": None
                },
                "goal_type": "other",
                "goals": [goal]
            },
            "message": f"JSON parsing failed: {str(e)}"
        }
    
    except Exception as e:
        return {
            "success": False,
            "context": {
                "fixed_events": [],
                "deadlines": [],
                "availability": [],
                "preferences": {
                    "focus_block_duration": None,
                    "break_frequency": 60,
                    "break_duration": 15,
                    "preferred_time": None
                },
                "goal_type": "other",
                "goals": [goal]
            },
            "message": f"Context extraction failed: {str(e)}"
        }
