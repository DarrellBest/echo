#!/usr/bin/env python3
"""
Example usage of Echo Memory — run this to see it in action.
"""

import os
from echo_memory import Memory

DB_PATH = "example_memory.db"

# Clean up from previous runs
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

memory = Memory(db_path=DB_PATH)

print("=== Echo Memory Example ===\n")

# -------------------------------------------------------------------
# 1. Saving lessons — record successes, failures, insights, warnings
# -------------------------------------------------------------------
print("1. Recording lessons from an LLM agent workflow\n")

memory.save_lesson(
    context_id="my-project",
    stage="code_generation",
    lesson_type="failure",
    message="Generated code had a syntax error in the import block",
    data={"error": "SyntaxError", "line": 3, "approach": "direct"},
    outcome="failed"
)

memory.save_lesson(
    context_id="my-project",
    stage="code_generation",
    lesson_type="success",
    message="Generated working code after adding explicit type hints",
    data={"approach": "typed", "lines_of_code": 42},
    outcome="resolved"
)

memory.save_lesson(
    context_id="my-project",
    stage="testing",
    lesson_type="insight",
    message="Unit tests run 3x faster when using pytest-xdist for parallelism",
    data={"plugin": "pytest-xdist", "speedup": "3x"},
    outcome="resolved"
)

memory.save_lesson(
    context_id="my-project",
    stage="deploy",
    lesson_type="warning",
    message="Deploying on Fridays causes higher rollback rates",
    data={"day": "Friday", "rollback_rate": 0.23},
    outcome="partial"
)

print("   Saved 4 lessons across 3 stages.\n")

# -------------------------------------------------------------------
# 2. Getting context — formatted strings ready for LLM prompts
# -------------------------------------------------------------------
print("2. Retrieving formatted context for an LLM prompt\n")

context = memory.get_context("my-project", stage="code_generation", limit=5)
print(context)
print()

# -------------------------------------------------------------------
# 3. Best config tracking — only keeps the highest-scoring config
# -------------------------------------------------------------------
print("3. Tracking best configuration\n")

memory.save_best_config(
    context_id="my-project",
    stage="optimization",
    config={"model": "gpt-4", "temperature": 0.7, "max_tokens": 2000},
    score=0.82
)
print("   Saved config with score 0.82")

# This will replace the previous one because the score is higher
memory.save_best_config(
    context_id="my-project",
    stage="optimization",
    config={"model": "gpt-4", "temperature": 0.3, "max_tokens": 4000},
    score=0.91
)
print("   Saved config with score 0.91 (replaces previous)")

# This will NOT replace because the score is lower
memory.save_best_config(
    context_id="my-project",
    stage="optimization",
    config={"model": "gpt-3.5", "temperature": 0.5, "max_tokens": 1000},
    score=0.75
)
print("   Attempted config with score 0.75 (ignored, lower than current best)")

best = memory.get_best_config("my-project", "optimization")
print(f"\n   Best config: {best}\n")

# -------------------------------------------------------------------
# 4. Querying lessons with filters
# -------------------------------------------------------------------
print("4. Querying lessons with filters\n")

failures = memory.get_lessons("my-project", lesson_type="failure")
print(f"   Failures: {len(failures)}")
for f in failures:
    print(f"     - [{f['stage']}] {f['message']}")

successes = memory.get_lessons("my-project", outcome="resolved")
print(f"\n   Resolved: {len(successes)}")
for s in successes:
    print(f"     - [{s['stage']}] {s['message']}")

# -------------------------------------------------------------------
# 5. Memory stats
# -------------------------------------------------------------------
print("\n5. Memory stats\n")

stats = memory.get_stats()
for key, val in stats.items():
    print(f"   {key}: {val}")

# Clean up
os.remove(DB_PATH)
print(f"\nDone. Cleaned up {DB_PATH}.")
