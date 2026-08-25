from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from models.event_task import TaskStatus, TaskPriority

# --- Task Schemas ---
class EventTaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[datetime] = None
    assignee_id: Optional[int] = None

class EventTaskCreate(EventTaskBase):
    pass

class EventTaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None
    assignee_id: Optional[int] = None

class EventTaskResponse(EventTaskBase):
    id: int
    event_id: int
    status: TaskStatus
    created_by: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Comment Schemas ---
class TaskCommentCreate(BaseModel):
    content: str

class TaskCommentResponse(BaseModel):
    id: int
    task_id: int
    user_id: int
    content: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# --- Attachment Schemas ---
class TaskAttachmentResponse(BaseModel):
    id: int
    task_id: int
    file_name: str
    file_path: str
    file_type: str
    uploaded_at: datetime

    model_config = ConfigDict(from_attributes=True)