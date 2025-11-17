import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
from dotenv import load_dotenv

# Support running as a package (uvicorn app.main:app) and as a script (python main.py)
try:
    from .database import engine, get_db, Base
    from .models import Task
    from .schemas import TaskCreate, TaskOut, SummarizeRequest, EmailDraftRequest
    from .agents import TaskManager, Summarizer, EmailAssistant, ReminderAgent
    from .llm_client import call_llm
    from .api_key_auth import verify_api_key
except ImportError:  # pragma: no cover - fallback for script execution
    from database import engine, get_db, Base
    from models import Task
    from schemas import TaskCreate, TaskOut, SummarizeRequest, EmailDraftRequest
    from agents import TaskManager, Summarizer, EmailAssistant, ReminderAgent
    from llm_client import call_llm
    from api_key_auth import verify_api_key

load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Concierge API",
    description="Intelligent workflow assistant with AI agents",
    version="1.0.0",
)

# CORS configuration
FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "smart-concierge"}


@app.post("/tasks", response_model=TaskOut, dependencies=[Depends(verify_api_key)])
def create_task(task_data: TaskCreate, db: Session = Depends(get_db)):
    """Create a new task"""
    task_manager = TaskManager(db, call_llm)
    task = task_manager.create_task(task_data)
    return task


@app.get("/tasks", response_model=List[TaskOut], dependencies=[Depends(verify_api_key)])
def list_tasks(db: Session = Depends(get_db)):
    """List all tasks"""
    task_manager = TaskManager(db, call_llm)
    tasks = task_manager.get_tasks()
    return tasks


@app.post(
    "/tasks/{task_id}/prioritize",
    response_model=TaskOut,
    dependencies=[Depends(verify_api_key)],
)
def prioritize_task(task_id: int, db: Session = Depends(get_db)):
    """Use AI to prioritize a task"""
    task_manager = TaskManager(db, call_llm)
    try:
        task = task_manager.prioritize_task(task_id)
        return task
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@app.post("/summarize", dependencies=[Depends(verify_api_key)])
def summarize_text(request: SummarizeRequest):
    """Summarize text using AI"""
    summarizer = Summarizer(call_llm)
    summary = summarizer.summarize(request.text, request.max_length or 200)
    return {"summary": summary}


@app.post("/email/draft", dependencies=[Depends(verify_api_key)])
def draft_email(request: EmailDraftRequest):
    """Generate email draft using AI"""
    email_assistant = EmailAssistant(call_llm)
    draft = email_assistant.draft_reply(request.context, request.tone or "professional")
    return {"draft": draft}


@app.get(
    "/reminders", response_model=List[TaskOut], dependencies=[Depends(verify_api_key)]
)
def get_reminders(db: Session = Depends(get_db)):
    """Get upcoming reminders"""
    reminder_agent = ReminderAgent(db)
    reminders = reminder_agent.get_upcoming_reminders()
    return reminders


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
