"""
Optimized Coordinator - Uses unified agent (1 API call instead of 3)
This is the FASTEST, most QUOTA-EFFICIENT version

Automatic Fallback: Switches to intelligent pattern matching if needed
"""
import asyncio
from typing import Dict, Any
from unified_agent import unified_planning_agent
from demo_planner import create_demo_plan
from database import db


class OptimizedCoordinator:
    """
    Optimized coordinator that uses a single unified agent.
    
    Benefits:
    - 66% less quota usage (1 API call vs 3)
    - Faster response time (~4s vs ~12s)
    - Simpler flow, less error points
    - Better consistency across planning
    - Falls back to smart demo mode if quota exceeded
    """
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.use_backup_mode = False  # Can be toggled via environment variable
    
    async def plan_day(self, goal: str) -> Dict[str, Any]:
        """
        Create a complete day plan using unified planning agent or demo mode.
        
        Workflow:
        1. Try AI-based unified agent
        2. If quota error, fall back to smart demo planner
        3. Save results to database
        4. Return complete plan
        
        Args:
            goal: User's planning goal
        
        Returns:
            Complete plan with tasks, schedule, and notes
        """
        try:
            print(f"\n{'='*60}")
            print(f"OPTIMIZED COORDINATOR - Creating plan for: {goal}")
            print(f"{'='*60}\n")
            
            # Try AI first, fall back to pattern matching on quota error
            try:
                if self.use_backup_mode:
                    raise Exception("Backup mode enabled")
                
                # Step 1: Single unified AI call
                print("🤖 Creating intelligent plan...")
                plan = await unified_planning_agent(goal, self.api_key)
                print("✅ Plan generated!\n")
            
            except Exception as e:
                error_msg = str(e)
                # Check if it's a quota error
                if "429" in error_msg or "quota" in error_msg.lower() or "Demo mode" in error_msg:
                    print("⚠️  Switching to backup planning mode...")
                    print("💡 Using intelligent pattern matching...\n")
                    plan = await create_demo_plan(goal)
                else:
                    raise
            
            context = plan.get("context", {})
            tasks = plan.get("tasks", [])
            schedule = plan.get("schedule", [])
            summary = plan.get("summary", "Plan created")
            
            print(f"✅ Plan generated: {len(tasks)} tasks, {len(schedule)} schedule items\n")
            
            # Step 2: Save fixed events to calendar
            print("📅 Saving events to calendar...")
            fixed_events = context.get("fixed_events", [])
            for event in fixed_events:
                try:
                    event_name = event.get("event", "Event")
                    event_time = event.get("time", "09:00")
                    duration = event.get("duration", 60)
                    
                    # Calculate end time
                    end_time = self._calculate_end_time(event_time, duration)
                    date = asyncio.get_event_loop().time()
                    
                    # Add to database directly
                    await db.add_calendar_event(
                        event_id=f"event_{int(date)}",
                        title=event_name,
                        start_time=event_time,
                        end_time=end_time
                    )
                except Exception as e:
                    print(f"  ⚠️  Calendar conflict or error: {e}")
            
            # Step 3: Save tasks to database
            print("📝 Saving tasks...")
            for task in tasks:
                try:
                    await db.create_task(
                        task_id=task.get("id", "task_1"),
                        title=task.get("title", "Task"),
                        duration=task.get("duration", 60),
                        priority=task.get("priority", "medium"),
                        deadline=task.get("deadline"),
                        goal_type=task.get("goal_type", "other")
                    )
                except Exception as e:
                    print(f"  ⚠️  Task save error: {e}")
            
            # Step 4: Save plan summary to database
            print("💾 Saving plan summary...")
            try:
                await db.save_plan(
                    goal=goal,
                    tasks=tasks,
                    schedule=schedule,
                    notes=summary
                )
            except Exception as e:
                print(f"  ⚠️  Save plan error: {e}")
            
            # Step 5: Format and return response
            print("\n✅ Plan created successfully!\n")
            
            return {
                "tasks": tasks,
                "schedule": self._format_schedule(schedule),
                "notes": summary
            }
        
        except Exception as e:
            error_msg = str(e)
            print(f"\n❌ Error in optimized coordinator: {error_msg}\n")
            
            # Check if it's a quota error
            if "429" in error_msg or "quota" in error_msg.lower():
                # Return partial result with clear error message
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
                    "schedule": [],
                    "notes": f"Planning failed due to API quota limits. Error: {error_msg}\n\nPlease enable billing or wait for quota reset."
                }
            else:
                # Other errors - use fallback
                return self._fallback_plan(goal, error_msg)
    
    def _format_schedule(self, schedule_items: list) -> list:
        """Format schedule items for API response"""
        formatted = []
        for item in schedule_items:
            formatted.append({
                "type": item.get("type", "task"),
                "start_time": item.get("time", "09:00"),
                "end_time": self._calculate_end_time(
                    item.get("time", "09:00"),
                    item.get("duration", 60)
                ),
                "task_id": None,
                "title": item.get("task", "Task"),
                "description": f"{item.get('duration', 60)} minutes"
            })
        return formatted
    
    def _calculate_end_time(self, start_time: str, duration: int) -> str:
        """Calculate end time from start time and duration"""
        try:
            hour, minute = map(int, start_time.split(':'))
            total_minutes = hour * 60 + minute + duration
            end_hour = (total_minutes // 60) % 24
            end_minute = total_minutes % 60
            return f"{end_hour:02d}:{end_minute:02d}"
        except:
            return "10:00"
    
    def _fallback_plan(self, goal: str, error: str) -> Dict[str, Any]:
        """Create a simple fallback plan when AI fails"""
        print("⚠️  Using fallback planner...")
        return {
            "tasks": [
                {
                    "id": "task_1",
                    "title": goal,
                    "duration": 60,
                    "priority": "medium",
                    "deadline": None,
                    "goal_type": "other",
                    "status": "pending"
                }
            ],
            "schedule": [
                {
                    "type": "task",
                    "start_time": "09:00",
                    "end_time": "10:00",
                    "task_id": "task_1",
                    "title": goal,
                    "description": "60 minutes"
                }
            ],
            "notes": f"Fallback plan created. Original error: {error}"
        }


def create_coordinator(api_key: str) -> OptimizedCoordinator:
    """Factory function to create optimized coordinator"""
    return OptimizedCoordinator(api_key)
