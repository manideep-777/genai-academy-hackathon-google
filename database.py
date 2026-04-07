"""
Database layer for Multi-Agent Smart Day Planner.
SQLite operations for plans, calendar events, tasks, and notes.
"""
import aiosqlite
import json
from typing import List, Optional, Dict, Any
from datetime import datetime


class Database:
    """Database manager for the planner"""
    
    def __init__(self, db_path: str = "planner.db"):
        self.db_path = db_path
    
    async def init_db(self):
        """Initialize database with required tables"""
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS plans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    goal TEXT NOT NULL,
                    tasks_json TEXT NOT NULL,
                    schedule_json TEXT NOT NULL,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS calendar_events (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    start_time TEXT NOT NULL,
                    end_time TEXT NOT NULL,
                    date TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    duration INTEGER NOT NULL,
                    priority TEXT NOT NULL,
                    deadline TEXT,
                    goal_type TEXT,
                    status TEXT DEFAULT 'pending',
                    scheduled_time TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    note_type TEXT NOT NULL,
                    content TEXT NOT NULL,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await conn.commit()
    
    # ==================== Plans ====================
    
    async def save_plan(self, goal: str, tasks: List[Dict], schedule: List[Dict], notes: str) -> int:
        """Save a complete plan"""
        async with aiosqlite.connect(self.db_path) as conn:
            cursor = await conn.execute(
                "INSERT INTO plans (goal, tasks_json, schedule_json, notes) VALUES (?, ?, ?, ?)",
                (goal, json.dumps(tasks), json.dumps(schedule), notes)
            )
            await conn.commit()
            return cursor.lastrowid
    
    async def get_plans(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve recent plans"""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            async with conn.execute(
                "SELECT * FROM plans ORDER BY created_at DESC LIMIT ?", (limit,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [
                    {
                        "id": row["id"],
                        "goal": row["goal"],
                        "tasks": json.loads(row["tasks_json"]),
                        "schedule": json.loads(row["schedule_json"]),
                        "notes": row["notes"],
                        "created_at": row["created_at"]
                    }
                    for row in rows
                ]
    
    # ==================== Calendar Events ====================
    
    async def add_calendar_event(self, event_id: str, title: str, start_time: str, 
                                  end_time: str, date: Optional[str] = None) -> bool:
        """Add a calendar event"""
        try:
            async with aiosqlite.connect(self.db_path) as conn:
                await conn.execute(
                    "INSERT OR REPLACE INTO calendar_events (id, title, start_time, end_time, date) VALUES (?, ?, ?, ?, ?)",
                    (event_id, title, start_time, end_time, date)
                )
                await conn.commit()
                return True
        except Exception:
            return False
    
    async def get_calendar_events(self, date: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get calendar events"""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            if date:
                query = "SELECT * FROM calendar_events WHERE date = ? ORDER BY start_time"
                params = (date,)
            else:
                query = "SELECT * FROM calendar_events ORDER BY date, start_time"
                params = ()
            
            async with conn.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    
    async def check_availability(self, start_time: str, end_time: str, 
                                  date: Optional[str] = None) -> tuple[bool, List[str]]:
        """Check if time slot is available"""
        events = await self.get_calendar_events(date)
        conflicts = []
        
        for event in events:
            event_start = event["start_time"]
            event_end = event["end_time"]
            
            if not (end_time <= event_start or start_time >= event_end):
                conflicts.append(f"{event['title']} ({event_start}-{event_end})")
        
        return len(conflicts) == 0, conflicts
    
    async def clear_calendar(self, date: Optional[str] = None):
        """Clear calendar events"""
        async with aiosqlite.connect(self.db_path) as conn:
            if date:
                await conn.execute("DELETE FROM calendar_events WHERE date = ?", (date,))
            else:
                await conn.execute("DELETE FROM calendar_events")
            await conn.commit()
    
    # ==================== Tasks ====================
    
    async def create_task(self, task_id: str, title: str, duration: int, 
                         priority: str, deadline: Optional[str] = None,
                         goal_type: str = "other") -> bool:
        """Create a new task"""
        try:
            async with aiosqlite.connect(self.db_path) as conn:
                await conn.execute(
                    "INSERT OR REPLACE INTO tasks (id, title, duration, priority, deadline, goal_type) VALUES (?, ?, ?, ?, ?, ?)",
                    (task_id, title, duration, priority, deadline, goal_type)
                )
                await conn.commit()
                return True
        except Exception:
            return False
    
    async def get_tasks(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieve tasks"""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            
            if status:
                query = "SELECT * FROM tasks WHERE status = ? ORDER BY created_at DESC"
                params = (status,)
            else:
                query = "SELECT * FROM tasks ORDER BY created_at DESC"
                params = ()
            
            async with conn.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    
    async def mark_task_scheduled(self, task_id: str, scheduled_time: str) -> bool:
        """Mark a task as scheduled"""
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute(
                "UPDATE tasks SET status = 'scheduled', scheduled_time = ? WHERE id = ?",
                (scheduled_time, task_id)
            )
            await conn.commit()
            return True
    
    async def clear_tasks(self):
        """Clear all tasks"""
        async with aiosqlite.connect(self.db_path) as conn:
            await conn.execute("DELETE FROM tasks")
            await conn.commit()
    
    # ==================== Notes ====================
    
    async def save_note(self, note_type: str, content: str, metadata: Optional[Dict] = None) -> int:
        """Save a note"""
        async with aiosqlite.connect(self.db_path) as conn:
            cursor = await conn.execute(
                "INSERT INTO notes (note_type, content, metadata) VALUES (?, ?, ?)",
                (note_type, content, json.dumps(metadata) if metadata else None)
            )
            await conn.commit()
            return cursor.lastrowid
    
    async def get_notes(self, note_type: Optional[str] = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve notes"""
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            
            if note_type:
                query = "SELECT * FROM notes WHERE note_type = ? ORDER BY created_at DESC LIMIT ?"
                params = (note_type, limit)
            else:
                query = "SELECT * FROM notes ORDER BY created_at DESC LIMIT ?"
                params = (limit,)
            
            async with conn.execute(query, params) as cursor:
                rows = await cursor.fetchall()
                return [
                    {**dict(row), "metadata": json.loads(row["metadata"]) if row["metadata"] else None}
                    for row in rows
                ]


# Global database instance
db = Database()
