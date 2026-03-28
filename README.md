# AI Project Management Agent

This is a backend AI agent built with Python and FastAPI. It analyzes a project repository and a project description document to identify completed and pending tasks, stores them in a SQLite database, and assigns pending tasks to team members based on their roles and availability.

## Features

- **Repo Analysis:** Reads repository files (ignoring common non-code files) and uses an LLM to determine task completion status.
- **Document Parsing:** Extracts tasks from project description documents.
- **Task Assignment:** Automatically assigns pending tasks to team members based on role matching and availability.
- **Database Storage:** Tracks all tasks and their status in a local SQLite database.
- **REST API:** Clean endpoints for integration with tools like n8n.
- **Report Generation:** Generates a `PROJECT_STATUS.md` report after each analysis.

## Project Structure

- `agents/`: Contains the LLM analyzer and assignment engine.
- `core/`: Contains the repository reader and document parser.
- `database/`: Contains the SQLite database management logic.
- `api/`: Contains the FastAPI route definitions.
- `main.py`: The entry point for the FastAPI application.

## Setup and Installation

1. **Install Dependencies:**
   ```bash
   pip install fastapi uvicorn pydantic GitPython openai
   ```

2. **Set Environment Variables:**
   Ensure your `OPENAI_API_KEY` is set in your environment.

3. **Run the Server:**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

## API Endpoints

### POST `/process-project`
Processes a project by reading the repo, parsing the document, and assigning tasks.

**Request Body:**
```json
{
  "local_path": "/path/to/your/repo",
  "project_document": {
    "project_idea": "Description of the project",
    "tasks": ["Task 1", "Task 2"],
    "expected_system_functionality": "What the system should do"
  },
  "team_data": [
    {"name": "Alice", "role": "developer", "availability": 2},
    {"name": "Bob", "role": "devops", "availability": 1}
  ]
}
```

### GET `/tasks`
Returns a list of all tasks stored in the database.

### GET `/report`
Returns the content of the generated `PROJECT_STATUS.md` report.

## n8n Integration
This agent is designed to be used with n8n's **HTTP Request** node. Simply point the node to the `/process-project` endpoint with the required JSON payload.
