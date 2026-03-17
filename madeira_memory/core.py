"""
Unified memory system combining lessons (structured feedback) with vector/embedding search.
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Any


class Memory:
    """
    Persistent memory for LLM agents with lesson learning and context retrieval.
    
    Combines:
    - Structured lessons (success/failure patterns, best configs)
    - Vector embeddings for semantic search (optional)
    - Automatic context formatting for LLM prompts
    """
    
    def __init__(self, db_path: str = "memory.db", use_embeddings: bool = False):
        """
        Initialize memory system.
        
        Args:
            db_path: Path to SQLite database
            use_embeddings: Enable vector embeddings (requires sentence-transformers)
        """
        self.db_path = db_path
        self.use_embeddings = use_embeddings
        self._init_db()
        
        if use_embeddings:
            try:
                from sentence_transformers import SentenceTransformer
                self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
            except ImportError:
                raise ImportError(
                    "Embeddings require sentence-transformers. "
                    "Install with: pip install madeira-memory[transformers]"
                )
        else:
            self.encoder = None
    
    def _init_db(self):
        """Initialize database schema."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Lessons table
        c.execute("""
            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                context_id TEXT NOT NULL,
                stage TEXT NOT NULL,
                lesson_type TEXT NOT NULL,
                message TEXT NOT NULL,
                data TEXT,
                outcome TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                embedding BLOB
            )
        """)
        
        # Best configs table (optimization: track best known configurations)
        c.execute("""
            CREATE TABLE IF NOT EXISTS best_configs (
                context_id TEXT NOT NULL,
                stage TEXT NOT NULL,
                config TEXT NOT NULL,
                score REAL NOT NULL,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (context_id, stage)
            )
        """)
        
        # Indices
        c.execute("CREATE INDEX IF NOT EXISTS idx_lessons_context ON lessons(context_id, stage)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_lessons_outcome ON lessons(outcome)")
        
        conn.commit()
        conn.close()
    
    def save_lesson(
        self,
        context_id: str,
        stage: str,
        lesson_type: str,
        message: str,
        data: Optional[Dict[str, Any]] = None,
        outcome: str = "unknown"
    ):
        """
        Save a lesson (success/failure/insight).
        
        Args:
            context_id: Project/repo/task identifier
            stage: build|deploy|debloat|test etc
            lesson_type: success|failure|warning|insight
            message: Human-readable summary
            data: Structured metadata (dict)
            outcome: resolved|failed|partial
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Compute embedding if enabled
        embedding_blob = None
        if self.encoder:
            import numpy as np
            emb = self.encoder.encode(message)
            embedding_blob = emb.tobytes()
        
        c.execute("""
            INSERT INTO lessons (context_id, stage, lesson_type, message, data, outcome, embedding)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            context_id,
            stage,
            lesson_type,
            message,
            json.dumps(data) if data else None,
            outcome,
            embedding_blob
        ))
        
        conn.commit()
        conn.close()
    
    def get_lessons(
        self,
        context_id: str,
        stage: Optional[str] = None,
        lesson_type: Optional[str] = None,
        outcome: Optional[str] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Retrieve lessons matching criteria.
        
        Returns list of dicts with keys: id, context_id, stage, lesson_type, message, data, outcome, timestamp
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        query = "SELECT id, context_id, stage, lesson_type, message, data, outcome, timestamp FROM lessons WHERE context_id = ?"
        params = [context_id]
        
        if stage:
            query += " AND stage = ?"
            params.append(stage)
        if lesson_type:
            query += " AND lesson_type = ?"
            params.append(lesson_type)
        if outcome:
            query += " AND outcome = ?"
            params.append(outcome)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        c.execute(query, params)
        rows = c.fetchall()
        conn.close()
        
        lessons = []
        for row in rows:
            lessons.append({
                'id': row[0],
                'context_id': row[1],
                'stage': row[2],
                'lesson_type': row[3],
                'message': row[4],
                'data': json.loads(row[5]) if row[5] else None,
                'outcome': row[6],
                'timestamp': row[7],
            })
        
        return lessons
    
    def get_context(
        self,
        context_id: str,
        stage: Optional[str] = None,
        limit: int = 5,
        format: str = "markdown"
    ) -> str:
        """
        Get formatted context string ready to inject into LLM prompt.
        
        Args:
            context_id: Project/repo/task identifier
            stage: Filter by stage (optional)
            limit: Max lessons to include
            format: "markdown" | "plain"
        
        Returns:
            Formatted string suitable for LLM context
        """
        lessons = self.get_lessons(context_id, stage=stage, limit=limit)
        
        if not lessons:
            return ""
        
        if format == "markdown":
            lines = ["## Past Experience"]
            for lesson in lessons:
                emoji = {"success": "✓", "failure": "✗", "warning": "⚠", "insight": "💡"}.get(lesson['lesson_type'], "•")
                lines.append(f"- {emoji} **{lesson['stage']}**: {lesson['message']}")
                if lesson['data']:
                    for key, val in lesson['data'].items():
                        if isinstance(val, (str, int, float)) and len(str(val)) < 100:
                            lines.append(f"  - {key}: {val}")
            return "\n".join(lines)
        else:
            lines = []
            for lesson in lessons:
                lines.append(f"{lesson['stage']}/{lesson['lesson_type']}: {lesson['message']}")
            return "\n".join(lines)
    
    def save_best_config(
        self,
        context_id: str,
        stage: str,
        config: Dict[str, Any],
        score: float
    ):
        """
        Save the best known configuration for a stage.
        
        Args:
            context_id: Project/repo/task identifier
            stage: build|deploy|debloat etc
            config: Configuration dict (e.g., {"flags": ["-O3"], "model": "gpt-4"})
            score: Metric to maximize (e.g., reduction %, accuracy)
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Check if we have a better config already
        c.execute("""
            SELECT score FROM best_configs WHERE context_id = ? AND stage = ?
        """, (context_id, stage))
        row = c.fetchone()
        
        if row and row[0] >= score:
            conn.close()
            return  # Existing config is better
        
        # Insert or replace
        c.execute("""
            INSERT OR REPLACE INTO best_configs (context_id, stage, config, score)
            VALUES (?, ?, ?, ?)
        """, (context_id, stage, json.dumps(config), score))
        
        conn.commit()
        conn.close()
    
    def get_best_config(
        self,
        context_id: str,
        stage: str
    ) -> Optional[Dict[str, Any]]:
        """
        Get the best known configuration for a stage.
        
        Returns config dict or None if no record exists.
        """
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("""
            SELECT config, score, timestamp FROM best_configs
            WHERE context_id = ? AND stage = ?
        """, (context_id, stage))
        row = c.fetchone()
        conn.close()
        
        if not row:
            return None
        
        config = json.loads(row[0])
        config['_score'] = row[1]
        config['_timestamp'] = row[2]
        return config
    
    def search_similar(
        self,
        query: str,
        context_id: Optional[str] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Semantic search for similar lessons (requires embeddings enabled).
        
        Args:
            query: Natural language query
            context_id: Optional filter by context
            limit: Max results
        
        Returns:
            List of lessons with similarity scores
        """
        if not self.encoder:
            raise RuntimeError("Embeddings not enabled. Initialize with use_embeddings=True")
        
        import numpy as np
        
        query_emb = self.encoder.encode(query)
        
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        q = "SELECT id, context_id, stage, lesson_type, message, data, outcome, timestamp, embedding FROM lessons WHERE embedding IS NOT NULL"
        params = []
        
        if context_id:
            q += " AND context_id = ?"
            params.append(context_id)
        
        c.execute(q, params)
        rows = c.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            emb_blob = row[8]
            if not emb_blob:
                continue
            emb = np.frombuffer(emb_blob, dtype=np.float32)
            
            # Cosine similarity
            similarity = np.dot(query_emb, emb) / (np.linalg.norm(query_emb) * np.linalg.norm(emb))
            
            results.append({
                'id': row[0],
                'context_id': row[1],
                'stage': row[2],
                'lesson_type': row[3],
                'message': row[4],
                'data': json.loads(row[5]) if row[5] else None,
                'outcome': row[6],
                'timestamp': row[7],
                'similarity': float(similarity),
            })
        
        results.sort(key=lambda x: x['similarity'], reverse=True)
        return results[:limit]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        c.execute("SELECT COUNT(*) FROM lessons")
        total_lessons = c.fetchone()[0]
        
        c.execute("SELECT COUNT(DISTINCT context_id) FROM lessons")
        total_contexts = c.fetchone()[0]
        
        c.execute("SELECT outcome, COUNT(*) FROM lessons GROUP BY outcome")
        outcomes = dict(c.fetchall())
        
        conn.close()
        
        return {
            'total_lessons': total_lessons,
            'total_contexts': total_contexts,
            'outcomes': outcomes,
            'embeddings_enabled': self.encoder is not None,
        }
