# ECHO

**Experience & Context History Optimizer**

Persistent memory system for LLM agents with lesson learning and context retrieval.

## Features

- **Structured Lessons** - Save success/failure patterns, insights, warnings
- **Best Config Tracking** - Automatically track optimal configurations per stage
- **Context Formatting** - Get ready-to-use strings for LLM prompts
- **Semantic Search** - Optional vector embeddings for similarity search
- **SQLite Backend** - Lightweight, zero-config persistence

## Installation

```bash
pip install echo-memory
```

With embeddings support:
```bash
pip install echo-memory[transformers]
```

Or install from source:
```bash
pip install git+https://github.com/DarrellBest/echo.git
pip install git+https://github.com/DarrellBest/echo.git[transformers]  # with embeddings
```

## Quick Start

```python
from echo_memory import Memory

# Initialize
memory = Memory(db_path="memory.db")

# Save a lesson
memory.save_lesson(
    context_id="project_X",
    stage="build",
    lesson_type="success",
    message="Docker build succeeded with openjdk:17",
    data={"dockerfile": "FROM openjdk:17...", "attempts": 1},
    outcome="resolved"
)

# Get context for next run
context = memory.get_context("project_X", stage="build", limit=5)
prompt = f"Previous experience:\n{context}\n\nNow build the project..."

# Track best config
memory.save_best_config(
    context_id="project_X",
    stage="optimize",
    config={"flags": ["-O3", "-march=native"], "compiler": "gcc"},
    score=95.2  # e.g., benchmark score
)

# Retrieve best config later
best = memory.get_best_config("project_X", "optimize")
print(best)  # {'flags': ['-O3', '-march=native'], 'compiler': 'gcc', '_score': 95.2}
```

## API

### `Memory(db_path="memory.db", use_embeddings=False)`

Initialize memory system.

**Parameters:**
- `db_path` (str): Path to SQLite database
- `use_embeddings` (bool): Enable vector embeddings for semantic search

### `save_lesson(context_id, stage, lesson_type, message, data=None, outcome="unknown")`

Save a lesson.

**Parameters:**
- `context_id` (str): Project/repo/task identifier
- `stage` (str): build|deploy|test|debug etc
- `lesson_type` (str): success|failure|warning|insight
- `message` (str): Human-readable summary
- `data` (dict, optional): Structured metadata
- `outcome` (str): resolved|failed|partial

### `get_lessons(context_id, stage=None, lesson_type=None, outcome=None, limit=10)`

Retrieve lessons matching criteria.

**Returns:** List of lesson dicts

### `get_context(context_id, stage=None, limit=5, format="markdown")`

Get formatted context string for LLM prompts.

**Returns:** Formatted string (markdown or plain)

### `save_best_config(context_id, stage, config, score)`

Save the best known configuration for a stage. Only updates if score is higher than existing.

### `get_best_config(context_id, stage)`

Retrieve the best known configuration.

**Returns:** Config dict with `_score` and `_timestamp` fields, or None

### `search_similar(query, context_id=None, limit=5)`

Semantic search for similar lessons (requires `use_embeddings=True`).

**Returns:** List of lessons with similarity scores

### `get_stats()`

Get memory statistics (total lessons, contexts, outcome counts).

## Use Cases

**Retry Logic with Memory:**
```python
memory = Memory("build_memory.db")

# Load past failures
context = memory.get_context(repo_url, stage="docker_build")

# Pass to LLM
result = build_with_llm(prompt + context)

# Save outcome
if result.success:
    memory.save_lesson(repo_url, "docker_build", "success", 
                      f"Built with {result.image}", 
                      data={"dockerfile": result.dockerfile},
                      outcome="resolved")
else:
    memory.save_lesson(repo_url, "docker_build", "failure",
                      f"Failed: {result.error}",
                      data={"attempted_fix": result.fix},
                      outcome="failed")
```

**Optimization with Best Config:**
```python
# Try to reuse best known config
best = memory.get_best_config(project, "compile")
if best:
    flags = best['flags']
else:
    flags = default_flags

result = compile(flags)

if result.score > (best['_score'] if best else 0):
    memory.save_best_config(project, "compile", 
                           {"flags": flags}, 
                           result.score)
```

## What does ECHO mean?

**E**xperience & **C**ontext **H**istory **O**ptimizer

ECHO is designed to give LLM agents persistent memory across runs. Like an echo chamber that remembers what worked and what didn't, it helps agents learn from experience and avoid repeating mistakes.

## License

MIT
