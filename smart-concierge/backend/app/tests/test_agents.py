import pytest
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta

from ..database import Base
from ..models import Task
from ..schemas import TaskCreate
from ..agents import TaskManager, Summarizer, EmailAssistant, ReminderAgent
from ..llm_client import call_llm


# Set mock provider for tests
os.environ["LLM_PROVIDER"] = "mock"


@pytest.fixture
def db_session():
    """Create an in-memory SQLite database for testing"""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    yield session
    session.close()


def test_mock_llm_summarizer():
    """Test that summarizer returns mock prefix when using mock LLM"""
    summarizer = Summarizer(call_llm)
    result = summarizer.summarize("This is a long text that needs to be summarized.")
    assert "[MOCK SUMMARY]" in result


def test_mock_llm_email():
    """Test that email assistant returns mock response"""
    email_assistant = EmailAssistant(call_llm)
    result = email_assistant.draft_reply("Customer asked about pricing")
    assert "[MOCK EMAIL]" in result


def test_task_manager_create_task(db_session):
    """Test TaskManager can create tasks"""
    task_manager = TaskManager(db_session, call_llm)
    task_data = TaskCreate(
        title="Test Task", description="This is a test task", priority="medium"
    )
    task = task_manager.create_task(task_data)

    assert task.id is not None
    assert task.title == "Test Task"
    assert task.description == "This is a test task"
    assert task.priority == "medium"
    assert task.status == "pending"


def test_task_manager_list_tasks(db_session):
    """Test TaskManager can list tasks"""
    task_manager = TaskManager(db_session, call_llm)

    # Create multiple tasks
    for i in range(3):
        task_data = TaskCreate(title=f"Task {i}", priority="medium")
        task_manager.create_task(task_data)

    tasks = task_manager.get_tasks()
    assert len(tasks) == 3


def test_task_manager_prioritize(db_session):
    """Test TaskManager can prioritize tasks using LLM"""
    task_manager = TaskManager(db_session, call_llm)
    task_data = TaskCreate(
        title="Important Task", description="This needs to be done urgently"
    )
    task = task_manager.create_task(task_data)

    # Prioritize the task
    prioritized_task = task_manager.prioritize_task(task.id)

    # Mock LLM returns "high" for prioritize prompts
    assert prioritized_task.priority == "high"


def test_reminder_agent_create_reminder(db_session):
    """Test ReminderAgent can create reminders"""
    reminder_agent = ReminderAgent(db_session)
    due_date = datetime.utcnow() + timedelta(days=1)

    reminder = reminder_agent.create_reminder(
        title="Team Meeting", due_date=due_date, description="Discuss Q4 goals"
    )

    assert reminder.id is not None
    assert reminder.title == "Team Meeting"
    assert reminder.is_reminder is True
    assert reminder.status == "pending"


def test_reminder_agent_get_upcoming(db_session):
    """Test ReminderAgent can retrieve upcoming reminders"""
    reminder_agent = ReminderAgent(db_session)

    # Create reminders
    for i in range(3):
        due_date = datetime.utcnow() + timedelta(days=i + 1)
        reminder_agent.create_reminder(title=f"Reminder {i}", due_date=due_date)

    reminders = reminder_agent.get_upcoming_reminders()
    assert len(reminders) == 3
    assert all(r.is_reminder for r in reminders)


def test_summarizer_with_max_length():
    """Test summarizer respects max_length parameter"""
    summarizer = Summarizer(call_llm)
    result = summarizer.summarize("Text to summarize", max_length=100)
    assert isinstance(result, str)
    assert len(result) > 0


def test_email_assistant_with_tone():
    """Test email assistant accepts tone parameter"""
    email_assistant = EmailAssistant(call_llm)
    result = email_assistant.draft_reply("Meeting request", tone="casual")
    assert isinstance(result, str)
    assert len(result) > 0
