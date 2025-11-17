from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Callable, Optional

try:
    from .models import Task
    from .schemas import TaskCreate
except ImportError:  # Fallback when running as script
    from models import Task
    from schemas import TaskCreate


class TaskManager:
    """Agent for managing tasks with AI-powered prioritization"""

    def __init__(self, db: Session, llm_call: Callable):
        self.db = db
        self.llm_call = llm_call

    def create_task(self, task_data: TaskCreate) -> Task:
        """Create a new task"""
        task = Task(
            title=task_data.title,
            description=task_data.description,
            priority=task_data.priority,
            status=task_data.status,
            due_date=task_data.due_date,
            is_reminder=task_data.is_reminder,
        )
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        return task

    def get_tasks(self, limit: int = 100) -> List[Task]:
        """Retrieve all tasks"""
        return self.db.query(Task).order_by(Task.created_at.desc()).limit(limit).all()

    def get_task(self, task_id: int) -> Optional[Task]:
        """Get a specific task by ID"""
        return self.db.query(Task).filter(Task.id == task_id).first()

    def prioritize_task(self, task_id: int) -> Task:
        """Use LLM to determine task priority"""
        task = self.get_task(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")

        prompt = f"""Analyze this task and determine its priority level (high, medium, or low).
Task: {task.title}
Description: {task.description or 'No description'}
Due date: {task.due_date or 'No due date'}

Respond with only one word: high, medium, or low."""

        priority = self.llm_call(prompt, max_tokens=10).strip().lower()

        # Validate priority
        if priority not in ["high", "medium", "low"]:
            priority = "medium"

        task.priority = priority
        task.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(task)
        return task


class Summarizer:
    """Agent for text summarization"""

    def __init__(self, llm_call: Callable):
        self.llm_call = llm_call

    def summarize(self, text: str, max_length: int = 200) -> str:
        """Summarize the given text"""
        prompt = f"""Summarize the following text in approximately {max_length} characters or less:

{text}

Summary:"""

        summary = self.llm_call(prompt, max_tokens=max_length)
        return summary


class EmailAssistant:
    """Agent for drafting email replies"""

    def __init__(self, llm_call: Callable):
        self.llm_call = llm_call

    def draft_reply(self, context: str, tone: str = "professional") -> str:
        """Generate an email draft based on context"""
        prompt = f"""Draft a {tone} email reply based on the following context:

{context}

Email draft:"""

        draft = self.llm_call(prompt, max_tokens=300)
        return draft


class ReminderAgent:
    """Agent for creating reminders"""

    def __init__(self, db: Session):
        self.db = db

    def create_reminder(
        self, title: str, due_date: datetime, description: str = None
    ) -> Task:
        """Create a reminder as a special task"""
        reminder = Task(
            title=title,
            description=description,
            priority="medium",
            status="pending",
            due_date=due_date,
            is_reminder=True,
        )
        self.db.add(reminder)
        self.db.commit()
        self.db.refresh(reminder)
        return reminder

    def get_upcoming_reminders(self, limit: int = 10) -> List[Task]:
        """Get upcoming reminders"""
        return (
            self.db.query(Task)
            .filter(Task.is_reminder == True, Task.status == "pending")
            .order_by(Task.due_date)
            .limit(limit)
            .all()
        )
