""" Enhanced Database with SQLite + Advanced Analytics """

import sqlite3
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging
from contextlib import contextmanager

class Database:
    """SQLite database with caching and analytics"""

    def __init__(self, db_path: str = "data/exam_system.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        self._cache = {}
        self._init_database()

    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path, timeout=30.0)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _column_exists(self, table: str, column: str) -> bool:
        """Kiểm tra xem một cột có tồn tại trong bảng hay không"""
        try:
            with self.get_connection() as conn:
                result = conn.execute(f"PRAGMA table_info({table})").fetchall()
                columns = [row['name'] for row in result]
                return column in columns
        except Exception as e:
            logging.error(f"Error checking column existence: {e}")
            return False

    def _table_exists(self, table: str) -> bool:
        """Kiểm tra xem bảng có tồn tại hay không"""
        try:
            with self.get_connection() as conn:
                result = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name=?", 
                    (table,)
                ).fetchone()
                return result is not None
        except Exception as e:
            logging.error(f"Error checking table existence: {e}")
            return False

    def upgrade_database(self) -> bool:
        """Nâng cấp cấu trúc database lên phiên bản mới nhất"""
        try:
            with self.get_connection() as conn:
                # Tạo bảng knowledge_base nếu chưa có
                if not self._table_exists("knowledge_base"):
                    conn.execute("""
                    CREATE TABLE knowledge_base (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        content TEXT NOT NULL,
                        embeddings BLOB,
                        uploaded_by TEXT,
                        metadata TEXT DEFAULT '{}',
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (uploaded_by) REFERENCES users (username)
                    )
                    """)
                    logging.info("Created knowledge_base table")
                elif not self._column_exists("knowledge_base", "metadata"):
                    # Thêm cột metadata nếu chưa có
                    conn.execute("ALTER TABLE knowledge_base ADD COLUMN metadata TEXT DEFAULT '{}'")
                    logging.info("Added metadata column to knowledge_base table")

                # Tạo bảng rag_stats nếu chưa có
                if not self._table_exists("rag_stats"):
                    conn.execute("""
                    CREATE TABLE rag_stats (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        document_id INTEGER,
                        action TEXT,
                        username TEXT,
                        topic TEXT,
                        count INTEGER DEFAULT 1,
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (document_id) REFERENCES knowledge_base (id),
                        FOREIGN KEY (username) REFERENCES users (username)
                    )
                    """)
                    logging.info("Created rag_stats table")

                # Thêm các index mới
                conn.execute("CREATE INDEX IF NOT EXISTS idx_knowledge_user ON knowledge_base(uploaded_by)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_knowledge_title ON knowledge_base(title)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_rag_stats_user ON rag_stats(username)")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_rag_stats_action ON rag_stats(action)")

                conn.commit()
                return True
        except Exception as e:
            logging.error(f"Database upgrade failed: {e}")
            return False

    def _init_database(self):
        """Initialize database schema"""
        with self.get_connection() as conn:
            conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT NOT NULL,
                name TEXT NOT NULL,
                email TEXT,
                role TEXT DEFAULT 'student',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                last_login TEXT,
                preferences TEXT DEFAULT '{}'
            );

            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                questions TEXT NOT NULL,
                created_by TEXT,
                difficulty TEXT DEFAULT 'medium',
                settings TEXT DEFAULT '{}',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES users (username)
            );

            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                exam_id INTEGER,
                username TEXT,
                score REAL,
                correct INTEGER,
                total INTEGER,
                answers TEXT,
                time_taken INTEGER,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (exam_id) REFERENCES exams (id),
                FOREIGN KEY (username) REFERENCES users (username)
            );

            CREATE INDEX IF NOT EXISTS idx_results_user ON results(username);
            CREATE INDEX IF NOT EXISTS idx_results_exam ON results(exam_id);
            CREATE INDEX IF NOT EXISTS idx_results_score ON results(score);
            """)

            # Create demo user if not exists
            conn.execute("""
            INSERT OR IGNORE INTO users (username, password, name, email, role)
            VALUES (?, ?, ?, ?, ?)
            """, ("demo", self._hash_password("demo123"), "Demo User", "demo@example.com", "student"))
            conn.commit()

        # Upgrade database schema
        self.upgrade_database()

    def _hash_password(self, password: str) -> str:
        """Simple hash for demo - use proper hashing in production"""
        import hashlib
        return hashlib.sha256(password.encode()).hexdigest()

    # User operations
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user with caching"""
        cache_key = f"user_{username}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        with self.get_connection() as conn:
            row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
            result = dict(row) if row else None
            self._cache[cache_key] = result
            return result

    def create_user(self, username: str, user_data: Dict) -> bool:
        """Create new user"""
        try:
            with self.get_connection() as conn:
                conn.execute("""
                INSERT INTO users (username, password, name, email, role, preferences)
                VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    username, 
                    user_data['password'], 
                    user_data['name'], 
                    user_data.get('email', ''), 
                    user_data.get('role', 'student'), 
                    json.dumps(user_data.get('preferences', {}))
                ))
                conn.commit()
                self._cache.pop(f"user_{username}", None)
                return True
        except Exception as e:
            logging.error(f"Create user error: {e}")
            return False

    def update_user(self, username: str, updates: Dict):
        """Update user data"""
        with self.get_connection() as conn:
            for key, value in updates.items():
                if key == 'preferences':
                    value = json.dumps(value)
                conn.execute(f"UPDATE users SET {key} = ? WHERE username = ?", (value, username))
            conn.commit()
            self._cache.pop(f"user_{username}", None)

    # Exam operations
    def create_exam(self, exam_data: Dict) -> int:
        """Create exam and return ID"""
        with self.get_connection() as conn:
            cursor = conn.execute("""
            INSERT INTO exams (title, description, questions, created_by, difficulty, settings)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (
                exam_data['title'], 
                exam_data.get('description', ''), 
                json.dumps(exam_data['questions']), 
                exam_data.get('created_by'), 
                exam_data.get('difficulty', 'medium'), 
                json.dumps(exam_data.get('settings', {}))
            ))
            conn.commit()
            return cursor.lastrowid

    def get_exam(self, exam_id: int) -> Optional[Dict]:
        """Get exam by ID"""
        with self.get_connection() as conn:
            row = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
            if row:
                exam = dict(row)
                exam['questions'] = json.loads(exam['questions'])
                exam['settings'] = json.loads(exam['settings'] or '{}')
                return exam
            return None

    def get_exams(self, created_by: str = None) -> List[Dict]:
        """Get all exams or by creator"""
        with self.get_connection() as conn:
            query = "SELECT * FROM exams ORDER BY created_at DESC"
            params = ()
            if created_by:
                query = "SELECT * FROM exams WHERE created_by = ? ORDER BY created_at DESC"
                params = (created_by,)

            rows = conn.execute(query, params).fetchall()
            exams = []
            for row in rows:
                exam = dict(row)
                exam['questions'] = json.loads(exam['questions'])
                exam['settings'] = json.loads(exam['settings'] or '{}')
                exams.append(exam)
            return exams

    # Results operations
    def create_result(self, result_data: Dict) -> int:
        """Create result and return ID"""
        with self.get_connection() as conn:
            cursor = conn.execute("""
            INSERT INTO results (exam_id, username, score, correct, total, answers, time_taken)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                result_data['exam_id'], 
                result_data['username'], 
                result_data['score'], 
                result_data['correct'], 
                result_data['total'], 
                json.dumps(result_data['answers']), 
                result_data.get('time_taken', 0)
            ))
            conn.commit()
            return cursor.lastrowid

    def get_user_results(self, username: str) -> List[Dict]:
        """Get user results with caching"""
        cache_key = f"results_{username}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        with self.get_connection() as conn:
            rows = conn.execute("""
            SELECT r.*, e.title as exam_title 
            FROM results r 
            JOIN exams e ON r.exam_id = e.id 
            WHERE r.username = ? 
            ORDER BY r.created_at DESC
            """, (username,)).fetchall()

            results = []
            for row in rows:
                result = dict(row)
                result['answers'] = json.loads(result['answers'])
                results.append(result)
            
            self._cache[cache_key] = results
            return results
            
    # Analytics operations
    def get_analytics(self, username: str = None) -> Dict[str, Any]:
        """Lấy thống kê chi tiết về học tập"""
        cache_key = f"analytics_{username or 'global'}"
        if cache_key in self._cache:
            return self._cache[cache_key]

        with self.get_connection() as conn:
            base_query = "SELECT * FROM results"
            params = ()
            if username:
                base_query += " WHERE username = ?"
                params = (username,)

            rows = conn.execute(base_query, params).fetchall()

            if not rows:
                return self._empty_analytics()

            scores = [row['score'] for row in rows]
            analytics = {
                "total_attempts": len(rows),
                "total_exams": len(set(row['exam_id'] for row in rows)),
                "avg_score": round(sum(scores) / len(scores), 1),
                "best_score": round(max(scores), 1),
                "worst_score": round(min(scores), 1),
                "pass_rate": round(sum(1 for s in scores if s >= 60) / len(scores) * 100, 1),
                "recent_scores": scores[-10:],
                "score_trend": self._calculate_trend(scores),
                "difficulty_performance": self._get_difficulty_performance(username),
                "time_analytics": self._get_time_analytics(rows)
            }

            self._cache[cache_key] = analytics
            return analytics

    def _empty_analytics(self) -> Dict[str, Any]:
        """Trả về analytics trống"""
        return {
            "total_attempts": 0,
            "total_exams": 0,
            "avg_score": 0.0,
            "best_score": 0.0,
            "worst_score": 0.0,
            "pass_rate": 0.0,
            "recent_scores": [],
            "score_trend": "stable",
            "difficulty_performance": {},
            "time_analytics": {}
        }

    def _calculate_trend(self, scores: List[float]) -> str:
        """Tính toán xu hướng điểm số"""
        if len(scores) < 4:
            return "stable"
        recent_avg = sum(scores[-3:]) / 3
        earlier_avg = sum(scores[-6:-3]) / 3 if len(scores) >= 6 else sum(scores[:-3]) / len(scores[:-3])
        diff = recent_avg - earlier_avg
        return "improving" if diff > 5 else "declining" if diff < -5 else "stable"

    def _get_difficulty_performance(self, username: str) -> Dict:
        """Lấy hiệu suất theo độ khó"""
        if not username:
            return {}
            
        with self.get_connection() as conn:
            query = """
            SELECT e.difficulty, AVG(r.score) as avg_score, COUNT(*) as attempts
            FROM results r
            JOIN exams e ON r.exam_id = e.id
            WHERE r.username = ?
            GROUP BY e.difficulty
            """
            rows = conn.execute(query, (username,)).fetchall()
            return {row['difficulty']: {"avg_score": round(row['avg_score'], 1), "attempts": row['attempts']} for row in rows}

    def _get_time_analytics(self, results: List) -> Dict:
        """Phân tích thời gian làm bài"""
        times = [r['time_taken'] for r in results if r.get('time_taken')]
        if not times:
            return {}
        return {
            "avg_time": round(sum(times) / len(times) / 60, 1),
            "fastest": round(min(times) / 60, 1),
            "slowest": round(max(times) / 60, 1)
        }

    # Knowledge Base operations
    def add_document(self, title: str, content: str, embeddings: bytes, username: str, metadata: str = "{}") -> int:
        """Add document to knowledge base with metadata"""
        if not self._table_exists("knowledge_base"):
            self.upgrade_database()
            
        with self.get_connection() as conn:
            cursor = conn.execute("""
            INSERT INTO knowledge_base (title, content, embeddings, uploaded_by, metadata)
            VALUES (?, ?, ?, ?, ?)
            """, (title, content, embeddings, username, metadata))
            conn.commit()
            
            # Add stat entry if rag_stats table exists
            if self._table_exists("rag_stats"):
                conn.execute("""
                INSERT INTO rag_stats (document_id, action, username, topic)
                VALUES (?, ?, ?, ?)
                """, (cursor.lastrowid, "upload", username, title))
                conn.commit()
            
            return cursor.lastrowid

    def delete_document(self, doc_id: int, username: str) -> bool:
        """Delete document from knowledge base"""
        if not self._table_exists("knowledge_base"):
            return False
            
        try:
            with self.get_connection() as conn:
                # Check ownership
                doc = conn.execute(
                    "SELECT uploaded_by FROM knowledge_base WHERE id = ?", 
                    (doc_id,)
                ).fetchone()
                
                if not doc or doc['uploaded_by'] != username:
                    return False
                    
                # Delete document
                conn.execute("DELETE FROM knowledge_base WHERE id = ?", (doc_id,))
                
                # Add stat entry if rag_stats table exists
                if self._table_exists("rag_stats"):
                    conn.execute("""
                    INSERT INTO rag_stats (action, username, topic)
                    VALUES (?, ?, ?)
                    """, ("delete", username, f"document_{doc_id}"))
                
                conn.commit()
                return True
        except Exception as e:
            logging.error(f"Delete document error: {e}")
            return False

    def get_documents(self, username: str = None) -> List[Dict]:
        """Get documents from knowledge base with backward compatibility"""
        if not self._table_exists("knowledge_base"):
            return []
            
        with self.get_connection() as conn:
            # Kiểm tra xem cột metadata có tồn tại không
            has_metadata = self._column_exists("knowledge_base", "metadata")
            
            # Xây dựng truy vấn dựa trên cấu trúc database hiện tại
            if has_metadata:
                query = "SELECT id, title, uploaded_by, created_at, metadata FROM knowledge_base"
            else:
                query = "SELECT id, title, uploaded_by, created_at FROM knowledge_base"
                
            params = ()
            
            if username:
                query += " WHERE uploaded_by = ?"
                params = (username,)
                
            query += " ORDER BY created_at DESC"
            
            rows = conn.execute(query, params).fetchall()
            results = []
            
            for row in rows:
                doc = dict(row)
                # Thêm metadata rỗng nếu cột không tồn tại
                if not has_metadata:
                    doc['metadata'] = '{}'
                results.append(doc)
                
            return results

    def get_document_content(self, doc_id: int) -> Optional[Dict]:
        """Get full document content"""
        if not self._table_exists("knowledge_base"):
            return None
            
        with self.get_connection() as conn:
            row = conn.execute("SELECT * FROM knowledge_base WHERE id = ?", (doc_id,)).fetchone()
            if row:
                doc = dict(row)
                # Ensure metadata exists
                if 'metadata' not in doc:
                    doc['metadata'] = '{}'
                return doc
            return None
            
    def add_rag_stat(self, action: str, username: str, document_id: int = None, topic: str = None) -> bool:
        """Add RAG system usage statistics"""
        if not self._table_exists("rag_stats"):
            self.upgrade_database()
            
        try:
            with self.get_connection() as conn:
                conn.execute("""
                INSERT INTO rag_stats (document_id, action, username, topic)
                VALUES (?, ?, ?, ?)
                """, (document_id, action, username, topic))
                conn.commit()
                return True
        except Exception as e:
            logging.error(f"Add RAG stat error: {e}")
            return False
            
    def get_rag_stats(self, username: str = None) -> Dict[str, Any]:
        """Get RAG usage statistics"""
        stats = {
            "total_documents": 0,
            "total_searches": 0,
            "questions_generated": 0,
            "document_types": {},
            "popular_topics": []
        }
        
        if not self._table_exists("knowledge_base"):
            return stats
            
        with self.get_connection() as conn:
            # Count documents
            query = "SELECT COUNT(*) FROM knowledge_base"
            params = ()
            if username:
                query += " WHERE uploaded_by = ?"
                params = (username,)
                
            stats["total_documents"] = conn.execute(query, params).fetchone()[0]
            
            # Count searches and generations if rag_stats table exists
            if self._table_exists("rag_stats"):
                query = "SELECT action, COUNT(*) as count FROM rag_stats"
                params = ()
                if username:
                    query += " WHERE username = ?"
                    params = (username,)
                query += " GROUP BY action"
                
                for row in conn.execute(query, params).fetchall():
                    if row['action'] == 'search':
                        stats["total_searches"] = row['count']
                    elif row['action'] == 'generate':
                        stats["questions_generated"] = row['count']
                
                # Get popular topics
                query = """
                SELECT topic, COUNT(*) as count
                FROM rag_stats
                WHERE topic IS NOT NULL
                """
                if username:
                    query += " AND username = ?"
                    params = (username,)
                query += " GROUP BY topic ORDER BY count DESC LIMIT 5"
                
                stats["popular_topics"] = [
                    {"topic": row['topic'], "count": row['count']}
                    for row in conn.execute(query, params).fetchall()
                ]
            
            # Get document types if metadata column exists
            if self._column_exists("knowledge_base", "metadata"):
                query = """
                SELECT json_extract(metadata, '$.file_type') as file_type, COUNT(*) as count
                FROM knowledge_base
                WHERE metadata IS NOT NULL
                """
                if username:
                    query += " AND uploaded_by = ?"
                    params = (username,)
                query += " GROUP BY file_type"
                
                for row in conn.execute(query, params).fetchall():
                    file_type = row['file_type'] or "Không phân loại"
                    stats["document_types"][file_type] = row['count']
            
            return stats

    def clear_cache(self):
        """Clear internal cache"""
        self._cache.clear()

# Global instance
db = Database()
