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

## Examples

### LLM Agent with Retry Memory

Give your agent context from past attempts so it doesn't repeat mistakes.

```python
from echo_memory import Memory

memory = Memory("agent_memory.db")

task_id = "user-request-123"

# Before calling the LLM, load what happened last time
context = memory.get_context(task_id, stage="code_generation", limit=5)

prompt = f"""Write a Python script that parses CSV files.

{f'Previous attempts:{chr(10)}{context}' if context else ''}
"""

# ... call your LLM here ...
result = call_llm(prompt)

# Save what happened so the next run learns from it
if result.success:
    memory.save_lesson(
        context_id=task_id,
        stage="code_generation",
        lesson_type="success",
        message=f"Generated working script using {result.approach}",
        data={"approach": result.approach, "lines_of_code": result.loc},
        outcome="resolved"
    )
else:
    memory.save_lesson(
        context_id=task_id,
        stage="code_generation",
        lesson_type="failure",
        message=f"Failed: {result.error}",
        data={"approach": result.approach, "error": result.error},
        outcome="failed"
    )
```

### Best Config Tracking

Automatically track the best-performing configuration across runs.

```python
from echo_memory import Memory

memory = Memory("tuning.db")

project = "my-ml-pipeline"

# Check if we already know the best hyperparams
best = memory.get_best_config(project, "training")
if best:
    params = {"lr": best["lr"], "batch_size": best["batch_size"]}
else:
    params = {"lr": 0.001, "batch_size": 32}  # defaults

# ... run training with params ...
accuracy = train_model(params)

# Only saves if this score beats the previous best
memory.save_best_config(
    context_id=project,
    stage="training",
    config=params,
    score=accuracy
)
```

### Semantic Search with Embeddings

Find relevant past lessons by meaning, not just exact match.

```python
from echo_memory import Memory

# Enable embeddings (requires: pip install echo-memory[transformers])
memory = Memory("knowledge.db", use_embeddings=True)

# Save some lessons
memory.save_lesson("api-service", "debugging", "insight",
                   "Connection timeouts usually mean the upstream DNS is misconfigured",
                   data={"fix": "check /etc/resolv.conf"})

memory.save_lesson("api-service", "debugging", "success",
                   "Resolved 502 errors by increasing proxy timeout to 60s",
                   data={"config": "proxy_read_timeout 60s"})

# Search by meaning — finds relevant lessons even with different wording
results = memory.search_similar("network requests are failing")
for r in results:
    print(f"[{r['similarity']:.2f}] {r['message']}")
```

### Querying and Filtering Lessons

Pull back specific subsets of your stored experience.

```python
from echo_memory import Memory

memory = Memory("project.db")

# Get only failures for a specific stage
failures = memory.get_lessons("my-project", stage="deploy", lesson_type="failure")
for f in failures:
    print(f"[{f['timestamp']}] {f['message']}")

# Get formatted context (markdown or plain) to inject into prompts
md_context = memory.get_context("my-project", stage="deploy", format="markdown")
plain_context = memory.get_context("my-project", stage="deploy", format="plain")

# Get stats across all stored memory
stats = memory.get_stats()
print(f"Total lessons: {stats['total_lessons']}")
print(f"Contexts tracked: {stats['total_contexts']}")
print(f"Outcomes: {stats['outcomes']}")
```

## What does ECHO mean?

**E**xperience & **C**ontext **H**istory **O**ptimizer

ECHO is designed to give LLM agents persistent memory across runs. Like an echo chamber that remembers what worked and what didn't, it helps agents learn from experience and avoid repeating mistakes.

## License

MIT
