# MADEIRA Memory

**Persistent memory system for LLM agents with lesson learning and context retrieval.**

Stop repeating mistakes. Build smarter agents that learn from experience.

## Features

- **Structured Lessons** — Save success/failure patterns with typed outcomes
- **Best Config Tracking** — Automatically track optimal configurations
- **Context Formatting** — Get ready-to-use context strings for LLM prompts
- **Semantic Search** — Find similar past experiences (optional, requires transformers)
- **Simple API** — 3 lines to start using memory

## Installation

```bash
# Basic (no embeddings)
pip install git+https://github.com/DarrellBest/madeira-memory.git

# With semantic search
pip install git+https://github.com/DarrellBest/madeira-memory.git[transformers]
```

## Quick Start

```python
from madeira_memory import Memory

# Initialize
memory = Memory(db_path="agent_memory.db")

# Save a lesson after a task
memory.save_lesson(
    context_id="project_X",
    stage="build",
    lesson_type="success",
    message="Docker build succeeded with openjdk:17-alpine",
    data={"base_image": "openjdk:17-alpine", "build_time_sec": 45},
    outcome="resolved"
)

# Get context for next run (inject into LLM prompt)
context = memory.get_context("project_X", stage="build", limit=5)
prompt = f"""
Build this project using past experience:

{context}

New task: Build version 2.0...
"""

# Track best configs
memory.save_best_config(
    context_id="project_X",
    stage="optimization",
    config={"compiler_flags": ["-O3", "-march=native"], "model": "gcc-13"},
    score=0.92  # Metric to maximize
)

best = memory.get_best_config("project_X", "optimization")
print(f"Best known config: {best}")
```

## Use Cases

### Build Agents
```python
# Before Docker build
build_context = memory.get_context(repo_url, stage="build")
dockerfile = llm.generate(f"Generate Dockerfile. Past attempts:\n{build_context}")

# After build
if success:
    memory.save_lesson(repo_url, "build", "success", f"Built with {base_image}", ...)
else:
    memory.save_lesson(repo_url, "build", "failure", f"Failed: {error}", ...)
```

### Deployment Agents
```python
deploy_context = memory.get_context(app_id, stage="deploy")
deployment_plan = llm.generate(f"Plan deployment. History:\n{deploy_context}")
```

### Code Review Agents
```python
# Learn from past review feedback
review_context = memory.get_context(repo, stage="review", limit=10)
feedback = llm.generate(f"Review this PR. Past patterns:\n{review_context}\n\nNew PR: ...")
```

## API Reference

### `Memory(db_path, use_embeddings=False)`

Initialize memory system.

**Args:**
- `db_path` (str): Path to SQLite database
- `use_embeddings` (bool): Enable semantic search (requires `sentence-transformers`)

### `save_lesson(context_id, stage, lesson_type, message, data=None, outcome="unknown")`

Save a lesson.

**Args:**
- `context_id` (str): Project/repo/task identifier
- `stage` (str): Task stage (build, deploy, test, etc.)
- `lesson_type` (str): success | failure | warning | insight
- `message` (str): Human-readable summary
- `data` (dict): Structured metadata
- `outcome` (str): resolved | failed | partial

### `get_context(context_id, stage=None, limit=5, format="markdown") -> str`

Get formatted context for LLM prompt.

**Returns:** Markdown or plain text string ready to inject into prompts

### `get_lessons(context_id, stage=None, lesson_type=None, outcome=None, limit=10) -> List[dict]`

Query lessons programmatically.

### `save_best_config(context_id, stage, config, score)`

Track best known configuration for a stage.

### `get_best_config(context_id, stage) -> dict | None`

Retrieve best config for a stage.

### `search_similar(query, context_id=None, limit=5) -> List[dict]`

Semantic search for similar lessons (requires embeddings).

### `get_stats() -> dict`

Get memory statistics.

## Schema

**Lessons table:**
- `context_id`: Project/repo/task identifier
- `stage`: Task stage (build, deploy, etc.)
- `lesson_type`: success | failure | warning | insight
- `message`: Human-readable summary
- `data`: JSON metadata
- `outcome`: resolved | failed | partial
- `timestamp`: Auto-generated
- `embedding`: Vector embedding (optional)

**Best Configs table:**
- `context_id`: Project/repo identifier
- `stage`: Task stage
- `config`: JSON configuration
- `score`: Metric to maximize
- `timestamp`: Auto-generated

## Advanced: Semantic Search

```python
memory = Memory("memory.db", use_embeddings=True)

# Save some lessons...
memory.save_lesson("proj1", "build", "success", "Maven build with Java 17 worked")
memory.save_lesson("proj2", "build", "failure", "Gradle failed with Java 8")

# Search by natural language
results = memory.search_similar("how to build java projects")
for r in results:
    print(f"{r['similarity']:.2f}: {r['message']}")
```

## Why This Exists

LLM agents are powerful but stateless. They repeat mistakes, forget what worked, and waste API calls. **MADEIRA Memory** gives agents persistent memory so they improve over time.

Originally built for [madeira-debloat](https://github.com/DarrellBest/madeira-debloat), a Java debloating pipeline that learns from failed Docker builds and optimization attempts.

## License

MIT

## Author

Darrell Best
