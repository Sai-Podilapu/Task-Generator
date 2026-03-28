# core/document_parser.py

import re
from typing import List, Dict

class DocumentParser:
    def __init__(self):
        pass

    def parse_document(self, document_content: str) -> List[Dict]:
        tasks = []
        # Simple parsing for markdown-like task lists
        # Assumes tasks are listed with bullet points or numbered lists
        lines = document_content.split("\n")
        task_id = 1
        for line in lines:
            line = line.strip()
            if line.startswith("*") or re.match(r"^\d+\.", line):
                task_title = line.lstrip("*- ").lstrip("0123456789. ").strip()
                if task_title:
                    tasks.append({"id": str(task_id), "title": task_title, "description": task_title, "status": "pending"})
                    task_id += 1
        return tasks
