"""Quick test to verify imports work"""
try:
    from coordinator_optimized import create_coordinator
    print("✅ Import successful!")
    print("✅ Optimized coordinator is ready to use")
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
