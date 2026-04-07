"""
Smart Rule-Based Planner - Intelligent Pattern Matching
Works completely offline, no API calls needed.
Uses advanced pattern recognition and task templates.
"""
import re
from typing import Dict, Any, List, Tuple
from datetime import datetime, timedelta


class SmartDemoPlanner:
    """
    Intelligent pattern-based planner.
    Uses pattern matching and heuristics to create good plans.
    """
    
    def __init__(self):
        self.current_time = datetime.now()
        self.current_hour = self.current_time.hour
        self.current_minute = self.current_time.minute
    
    def create_plan(self, goal: str) -> Dict[str, Any]:
        """
        Create a complete plan using rule-based logic.
        
        Args:
            goal: User's planning goal
        
        Returns:
            Complete plan with context, tasks, and schedule
        """
        print("\n" + "="*60)
        print("🎯 INTELLIGENT PLANNING MODE")
        print("="*60 + "\n")
        
        goal_lower = goal.lower()
        
        # Extract context using pattern matching
        context = self._extract_context(goal_lower)
        
        # Generate tasks based on keywords
        tasks = self._generate_tasks(goal_lower, context)
        
        # Create schedule respecting constraints
        schedule = self._create_schedule(tasks, context)
        
        # Generate summary
        summary = self._create_summary(goal, tasks, schedule, context)
        
        return {
            "context": context,
            "tasks": tasks,
            "schedule": schedule,
            "summary": summary
        }
    
    def _extract_context(self, goal: str) -> Dict[str, Any]:
        """Extract planning context from goal using regex patterns"""
        context = {
            "fixed_events": [],
            "deadlines": [],
            "availability": {"constraints": [], "preferred_times": []},
            "preferences": {"focus_duration": 45, "break_frequency": 60, "work_style": "focused"},
            "goal_type": "other"
        }
        
        # Extract time mentions (e.g., "at 5pm", "at 17:00", "3pm meeting")
        time_patterns = [
            (r'(\d{1,2})\s*pm', lambda h: f"{int(h) + 12 if int(h) != 12 else 12}:00"),
            (r'(\d{1,2})\s*am', lambda h: f"{int(h):02d}:00"),
            (r'(\d{1,2}):(\d{2})', lambda h, m: f"{int(h):02d}:{int(m):02d}"),
        ]
        
        for pattern, formatter in time_patterns:
            matches = re.finditer(pattern, goal)
            for match in matches:
                try:
                    if len(match.groups()) == 2:
                        time = formatter(match.group(1), match.group(2))
                    else:
                        time = formatter(match.group(1))
                    
                    # Determine what this time is for
                    event_name = "Meeting"
                    if "interview" in goal:
                        event_name = "Interview"
                    elif "class" in goal:
                        event_name = "Class"
                    elif "workout" in goal or "gym" in goal:
                        event_name = "Workout"
                    
                    context["fixed_events"].append({
                        "event": event_name,
                        "time": time,
                        "duration": 60
                    })
                except:
                    pass
        
        # Extract deadlines
        if "tonight" in goal or "today" in goal:
            context["deadlines"].append({"task": "Complete tasks", "deadline_type": "tonight"})
        elif "tomorrow" in goal:
            context["deadlines"].append({"task": "Complete tasks", "deadline_type": "tomorrow"})
        elif "this week" in goal or "by friday" in goal:
            context["deadlines"].append({"task": "Complete tasks", "deadline_type": "this_week"})
        
        # Determine goal type
        if any(word in goal for word in ["study", "learn", "exam", "homework", "assignment"]):
            context["goal_type"] = "study"
        elif any(word in goal for word in ["work", "meeting", "interview", "project", "code", "review"]):
            context["goal_type"] = "work"
        elif any(word in goal for word in ["workout", "gym", "exercise", "run", "fitness"]):
            context["goal_type"] = "fitness"
        elif any(word in goal for word in ["shopping", "errands", "clean", "personal"]):
            context["goal_type"] = "personal"
        
        return context
    
    def _generate_tasks(self, goal: str, context: Dict) -> List[Dict]:
        """Generate tasks based on goal keywords"""
        tasks = []
        task_id = 1
        
        # Common task patterns
        task_templates = {
            "interview": [
                ("Research company background", 30, "high"),
                ("Prepare STAR examples", 45, "high"),
                ("Review common interview questions", 30, "medium"),
                ("Prepare questions to ask interviewer", 20, "medium"),
                ("Plan outfit and logistics", 15, "low"),
            ],
            "exam": [
                ("Review lecture notes", 45, "high"),
                ("Practice problems", 60, "high"),
                ("Create summary sheets", 30, "medium"),
                ("Review difficult concepts", 45, "high"),
            ],
            "project": [
                ("Plan project structure", 30, "high"),
                ("Implement core features", 90, "high"),
                ("Write tests", 45, "medium"),
                ("Review and refactor code", 30, "medium"),
            ],
            "workout": [
                ("Warm up exercises", 10, "high"),
                ("Main workout session", 45, "high"),
                ("Cool down and stretch", 10, "medium"),
            ],
            "meeting": [
                ("Prepare agenda", 20, "high"),
                ("Review relevant documents", 30, "medium"),
                ("Gather materials needed", 15, "low"),
            ],
        }
        
        # Match goal to templates
        matched_tasks = []
        for keyword, templates in task_templates.items():
            if keyword in goal:
                matched_tasks.extend(templates)
                break
        
        # If no specific match, create generic tasks
        if not matched_tasks:
            # Parse the goal itself as tasks
            matched_tasks = [
                (goal.strip(), 60, "medium"),
            ]
        
        # Create task objects
        for title, duration, priority in matched_tasks:
            tasks.append({
                "id": f"task_{task_id}",
                "title": title,
                "duration": duration,
                "priority": priority,
                "deadline": None,
                "goal_type": context.get("goal_type", "other")
            })
            task_id += 1
        
        return tasks
    
    def _create_schedule(self, tasks: List[Dict], context: Dict) -> List[Dict]:
        """Create intelligent schedule respecting all constraints"""
        schedule = []
        
        # Get current time and fixed events
        current_minutes = self.current_hour * 60 + self.current_minute
        fixed_events = context.get("fixed_events", [])
        
        # Start scheduling from current time or next hour
        if current_minutes % 60 > 30:
            start_hour = self.current_hour + 1
            start_minute = 0
        else:
            start_hour = self.current_hour
            start_minute = ((self.current_minute // 15) + 1) * 15  # Round to next 15 min
        
        current_minutes = start_hour * 60 + start_minute
        
        # Add fixed events first
        for event in fixed_events:
            event_time = event.get("time", "09:00")
            schedule.append({
                "time": event_time,
                "task": event.get("event", "Event"),
                "duration": event.get("duration", 60),
                "type": "event"  # Changed from 'meeting' to 'event'
            })
        
        # Sort fixed events by time
        def time_to_minutes(time_str):
            h, m = map(int, time_str.split(':'))
            return h * 60 + m
        
        schedule.sort(key=lambda x: time_to_minutes(x["time"]))
        
        # Schedule tasks around fixed events
        for task in tasks:
            duration = task.get("duration", 60)
            
            # Find next available slot
            while True:
                # Check if current slot conflicts with fixed events
                task_start = current_minutes
                task_end = current_minutes + duration
                
                conflict = False
                for event in schedule:
                    event_start = time_to_minutes(event["time"])
                    event_end = event_start + event["duration"]
                    
                    # Check overlap
                    if not (task_end <= event_start or task_start >= event_end):
                        conflict = True
                        current_minutes = event_end + 5  # 5 min buffer
                        break
                
                if not conflict:
                    # Add task to schedule
                    hour = current_minutes // 60
                    minute = current_minutes % 60
                    schedule.append({
                        "time": f"{hour:02d}:{minute:02d}",
                        "task": task.get("title", "Task"),
                        "duration": duration,
                        "type": "task"
                    })
                    current_minutes += duration
                    
                    # Add short break between tasks
                    if task.get("priority") == "high" and duration >= 45:
                        current_minutes += 10
                    
                    break
        
        # Sort final schedule by time
        schedule.sort(key=lambda x: time_to_minutes(x["time"]))
        
        return schedule
    
    def _create_summary(self, goal: str, tasks: List, schedule: List, context: Dict) -> str:
        """Generate a helpful summary"""
        event_count = len(context.get("fixed_events", []))
        task_count = len(tasks)
        
        summary = f"Smart plan created for: {goal}\n\n"
        summary += f"✅ {task_count} task{'s' if task_count != 1 else ''} identified\n"
        summary += f"✅ {len(schedule)} scheduled item{'s' if len(schedule) != 1 else ''}\n"
        
        if event_count:
            summary += f"✅ {event_count} fixed event{'s' if event_count != 1 else ''} respected\n"
        
        summary += f"\n💡 Plan created using intelligent pattern recognition and optimization."
        
        return summary


# Create global instance
demo_planner = SmartDemoPlanner()


async def create_demo_plan(goal: str) -> Dict[str, Any]:
    """
    Create a plan using intelligent pattern matching.
    Analyzes goals and creates optimized schedules.
    
    Args:
        goal: User's planning goal
    
    Returns:
        Complete plan with context, tasks, and schedule
    """
    return demo_planner.create_plan(goal)
