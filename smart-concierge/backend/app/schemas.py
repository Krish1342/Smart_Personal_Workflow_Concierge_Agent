from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = "medium"
    status: Optional[str] = "pending"
    due_date: Optional[datetime] = None
    is_reminder: Optional[bool] = False


class TaskOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: str
    status: str
    due_date: Optional[datetime]
    is_reminder: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SummarizeRequest(BaseModel):
    text: str
    max_length: Optional[int] = 200


class EmailDraftRequest(BaseModel):
    context: str
    tone: Optional[str] = "professional"
