from typing import List, Optional
from fastapi import APIRouter, Depends, status, Query, UploadFile, File
from sqlalchemy.orm import Session

from db.database import get_db
from models.user import UserModel
from models.event_task import TaskStatus, TaskPriority
from schemas.event_task import (
    EventTaskCreate, EventTaskUpdate, EventTaskResponse,
    TaskCommentCreate, TaskCommentResponse, TaskAttachmentResponse
)
from dependencies.dependencies import get_current_user
from services import task_service

router = APIRouter(tags=["Event Tasks"])

# --- Endpoint thuộc /events/{event_id}/event-tasks ---
@router.post("/events/{event_id}/event-tasks", response_model=EventTaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    event_id: int,
    task_data: EventTaskCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return task_service.create_task(db, event_id, task_data, current_user.id)

@router.get("/events/{event_id}/event-tasks", response_model=List[EventTaskResponse])
def get_event_tasks(
    event_id: int,
    search: Optional[str] = Query(None, description="Search theo title"),
    status: Optional[TaskStatus] = Query(None, description="Lọc theo status"),
    priority: Optional[TaskPriority] = Query(None, description="Lọc theo priority"),
    assignee_id: Optional[int] = Query(None, description="Lọc theo assignee"),
    sort_by: str = Query("created_at", enum=["created_at", "due_date"]),
    order: str = Query("desc", enum=["asc", "desc"]),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return task_service.get_event_tasks(
        db, event_id, current_user.id, search, status, priority, assignee_id, sort_by, order, page, size
    )

# --- Endpoint thuộc /event-tasks/{task_id} ---
@router.get("/event-tasks/{task_id}", response_model=EventTaskResponse)
def get_task_detail(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return task_service.get_task_detail(db, task_id, current_user.id)

@router.patch("/event-tasks/{task_id}", response_model=EventTaskResponse)
def update_task(
    task_id: int,
    task_data: EventTaskUpdate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return task_service.update_task(db, task_id, task_data, current_user.id)

@router.delete("/event-tasks/{task_id}")
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return task_service.delete_task(db, task_id, current_user.id)

# --- Endpoints Nâng cao (Comment & Attachment) ---
@router.post("/event-tasks/{task_id}/comments", response_model=TaskCommentResponse, status_code=status.HTTP_201_CREATED)
def create_comment(
    task_id: int,
    comment_data: TaskCommentCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return task_service.create_comment(db, task_id, comment_data, current_user.id)

@router.get("/event-tasks/{task_id}/comments", response_model=List[TaskCommentResponse])
def get_comments(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return task_service.get_comments(db, task_id, current_user.id)

@router.post("/event-tasks/{task_id}/attachments", response_model=TaskAttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_attachment(
    task_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    return await task_service.upload_attachment(db, task_id, file, current_user.id)