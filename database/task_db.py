# database/task_db.py

import sqlite3
from typing import List, Dict, Optional

class TaskDB:
    def __init__(self, db_path="tasks.db"):
        self.db_path = db_path
        self._create_table()

    def _create_table(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                status TEXT NOT NULL,
                assigned_to TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        conn.close()

    def add_task(self, task: Dict):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO tasks (id, title, description, status, assigned_to)
            VALUES (?, ?, ?, ?, ?)
        """, (str(task["id"]), task["title"], task.get("description", ""), task["status"], task.get("assigned_to")))
        conn.commit()
        conn.close()

    def get_all_tasks(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, description, status, assigned_to FROM tasks")
        rows = cursor.fetchall()
        conn.close()
        return [{"id": row[0], "title": row[1], "description": row[2], "status": row[3], "assigned_to": row[4]} for row in rows]

    def update_task_status(self, task_id: str, status: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
        conn.commit()
        conn.close()

    def assign_task(self, task_id: str, assigned_to: str):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET assigned_to = ? WHERE id = ?", (assigned_to, task_id))
        conn.commit()
        conn.close()

    def get_pending_tasks(self) -> List[Dict]:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, description, status, assigned_to FROM tasks WHERE status = 'pending'")
        rows = cursor.fetchall()
        conn.close()
        return [{"id": row[0], "title": row[1], "description": row[2], "status": row[3], "assigned_to": row[4]} for row in rows]
