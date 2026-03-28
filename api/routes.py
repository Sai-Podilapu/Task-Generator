# api/routes.py

import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from core.repo_reader import RepoReader
from core.document_parser import DocumentParser
from agents.analyzer import Analyzer
from agents.assignment import AssignmentEngine
from database.task_db import TaskDB

router = APIRouter()

# Initialize components
repo_reader = RepoReader()
doc_parser = DocumentParser()
analyzer = Analyzer()
assignment_engine = AssignmentEngine()
db = TaskDB()

class TeamMember(BaseModel):
    name: str
    role: str
    availability: int

class ProjectDocument(BaseModel):
    project_idea: str
    tasks: List[str]
    expected_system_functionality: str

class ProcessProjectInput(BaseModel):
    repo_url: Optional[str] = None
    local_path: Optional[str] = None
    project_document: ProjectDocument
    team_data: List[TeamMember]

class Task(BaseModel):
    id: str
    title: str
    description: str
    status: str # completed/pending
    assigned_to: Optional[str] = None

class ProcessProjectOutput(BaseModel):
    completed_tasks: List[Task]
    pending_tasks: List[Task]
    assignments: Dict[str, List[Task]]

@router.post("/process-project", response_model=ProcessProjectOutput)
async def process_project(input: ProcessProjectInput):
    # 1. Read Repository
    repo_path = input.local_path or "."
    repo_content = repo_reader.read_repo(repo_path)
    
    # 2. Parse Project Document
    # For simplicity, we'll combine the tasks list from the document
    doc_content = f"Project Idea: {input.project_document.project_idea}\n"
    doc_content += "Tasks:\n" + "\n".join([f"* {t}" for t in input.project_document.tasks])
    doc_content += f"\nExpected Functionality: {input.project_document.expected_system_functionality}"
    
    tasks = doc_parser.parse_document(doc_content)
    
    # 3. Analyze Repository
    analyzed_tasks = analyzer.analyze_repo(repo_content, tasks)
    
    # 4. Assign Pending Tasks
    pending_tasks = [t for t in analyzed_tasks if t['status'] == 'pending']
    completed_tasks = [t for t in analyzed_tasks if t['status'] == 'completed']
    
    team_data_dicts = [member.dict() for member in input.team_data]
    assigned_tasks = assignment_engine.assign_tasks(pending_tasks, team_data_dicts)
    
    # 5. Store in Database
    for task in analyzed_tasks:
        db.add_task(task)
        
    # 6. Prepare Output
    assignments = {}
    for task in assigned_tasks:
        assignee = task.get('assigned_to', 'Unassigned')
        if assignee not in assignments:
            assignments[assignee] = []
        assignments[assignee].append(Task(**task))
        
    # Generate Report
    generate_report_file(completed_tasks, pending_tasks, assignments)
    
    return ProcessProjectOutput(
        completed_tasks=[Task(**t) for t in completed_tasks],
        pending_tasks=[Task(**t) for t in pending_tasks],
        assignments=assignments
    )

@router.get("/tasks", response_model=List[Task])
async def get_tasks():
    tasks = db.get_all_tasks()
    return [Task(**t) for t in tasks]

@router.get("/report")
async def get_report():
    report_path = "PROJECT_STATUS.md"
    if os.path.exists(report_path):
        with open(report_path, "r") as f:
            return {"report": f.read()}
    else:
        raise HTTPException(status_code=404, detail="Report not found. Run /process-project first.")

def generate_report_file(completed, pending, assignments):
    report_content = f"""# PROJECT STATUS REPORT

## Summary
- **Total Tasks:** {len(completed) + len(pending)}
- **Completed Tasks:** {len(completed)}
- **Pending Tasks:** {len(pending)}

## Completed Tasks
"""
    for task in completed:
        report_content += f"- [x] {task['title']}\n"
        
    report_content += "\n## Pending Tasks & Assignments\n"
    for assignee, tasks in assignments.items():
        report_content += f"### {assignee}\n"
        for task in tasks:
            report_content += f"- [ ] {task.title}\n"
            
    with open("PROJECT_STATUS.md", "w") as f:
        f.write(report_content)
