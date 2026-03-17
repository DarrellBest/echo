#!/usr/bin/env python3
"""
Example usage of MADEIRA Memory
"""

from madeira_memory import Memory

# Initialize memory
memory = Memory(db_path="example_memory.db")

print("=== MADEIRA Memory Example ===\n")

# Simulate a build pipeline learning from failures
print("1. First attempt: Base image too old")
memory.save_lesson(
    context_id="my-app",
    stage="build",
    lesson_type="failure",
    message="Docker build failed: openjdk:8 is deprecated",
    data={"base_image": "openjdk:8", "error": "Package not found"},
    outcome="failed"
)

print("2. Second attempt: Success with modern base")
memory.save_lesson(
    context_id="my-app",
    stage="build",
    lesson_type="success",
    message="Docker build succeeded with openjdk:17-alpine",
    data={"base_image": "openjdk:17-alpine", "build_time_sec": 45},
    outcome="resolved"
)

print("3. Track best config")
memory.save_best_config(
    context_id="my-app",
    stage="build",
    config={"base_image": "openjdk:17-alpine", "builder": "maven"},
    score=0.95
)

print("\n--- Retrieving Context for Next Build ---\n")
context = memory.get_context("my-app", stage="build", limit=5)
print(context)

print("\n--- Best Known Config ---\n")
best = memory.get_best_config("my-app", "build")
print(f"Config: {best}")

print("\n--- Memory Stats ---\n")
stats = memory.get_stats()
for key, val in stats.items():
    print(f"  {key}: {val}")

print("\n✓ Example complete. Check example_memory.db")
