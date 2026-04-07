"""Test demo mode directly"""
import asyncio
from demo_planner import create_demo_plan

async def test():
    result = await create_demo_plan("meeting at 5pm, prepare for interview")
    
    print("\n" + "="*60)
    print("DEMO MODE TEST RESULT")
    print("="*60)
    
    print(f"\nTasks: {len(result['tasks'])}")
    for task in result['tasks']:
        print(f"  - {task['title']} ({task['duration']}min, {task['priority']})")
    
    print(f"\nSchedule: {len(result['schedule'])} items")
    for item in result['schedule']:
        print(f"  {item['time']} - {item['task']} ({item['duration']}min) [{item['type']}]")
    
    print(f"\nSummary:\n{result['summary']}")
    
    # Check types
    print(f"\n\nValidation:")
    for item in result['schedule']:
        if item['type'] not in ['task', 'break', 'event']:
            print(f"  ❌ Invalid type: {item['type']}")
        else:
            print(f"  ✅ Valid type: {item['type']}")

if __name__ == "__main__":
    asyncio.run(test())
