# Migration Guide: lessons.py → madeira-memory

## Before (madeira-debloat with lessons.py)

```python
from lessons import get_lessons, save_lesson, format_lessons_for_prompt, get_best_config

# Save lesson
save_lesson(repo_url, 'build', 'success', 'Docker build worked', data={...}, outcome='resolved')

# Get lessons
lessons = get_lessons(repo_url, stage='build', limit=5)
context = format_lessons_for_prompt(lessons)

# Best config
best = get_best_config(repo_url, 'debloat')
```

## After (using madeira-memory package)

```python
from madeira_memory import Memory

memory = Memory(db_path="repos.db")

# Save lesson (same args, just memory.save_lesson instead)
memory.save_lesson(repo_url, 'build', 'success', 'Docker build worked', data={...}, outcome='resolved')

# Get context (replaces get_lessons + format_lessons_for_prompt)
context = memory.get_context(repo_url, stage='build', limit=5)

# Best config
best = memory.get_best_config(repo_url, 'debloat')
```

## Changes Summary

| Old Function | New Method | Notes |
|--------------|------------|-------|
| `get_lessons(...)` | `memory.get_lessons(...)` | Same args, returns same structure |
| `save_lesson(...)` | `memory.save_lesson(...)` | Same args |
| `format_lessons_for_prompt(lessons)` | `memory.get_context(context_id, ...)` | Direct string, no need to call separately |
| `get_best_config(...)` | `memory.get_best_config(...)` | Same args |

## Database Schema

**No migration needed!** The `madeira-memory` package uses the exact same schema as `lessons.py`, so existing `repos.db` files work immediately.

## For madeira-debloat

1. Install: `pip install git+https://github.com/DarrellBest/madeira-memory.git`
2. Replace all `from lessons import ...` with `from madeira_memory import Memory`
3. Initialize once: `memory = Memory(db_path="repos.db")`
4. Replace function calls with method calls: `save_lesson(...)` → `memory.save_lesson(...)`
5. Replace `format_lessons_for_prompt(get_lessons(...))` with `memory.get_context(...)`

Done!
