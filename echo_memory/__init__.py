"""
ECHO - Experience & Context History Optimizer

Persistent memory system for LLM agents with lesson learning and context retrieval.

Simple usage:
    from echo_memory import Memory
    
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
    print(context)  # Ready-to-use string for LLM prompt
"""

from .core import Memory

__version__ = "0.1.0"
__all__ = ["Memory"]
