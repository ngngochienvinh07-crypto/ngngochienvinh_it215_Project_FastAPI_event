import os
import uuid
from typing import Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import asc, desc
from fastapi import HTTPException, status, UploadFile

from models.event_task import EventTaskModel, TaskStatus, TaskPriority, TaskCommentModel, TaskAttachmentModel
from models.event_staff import EventStaffModel
from models.event import EventModel
from schemas.event_task import EventTaskCreate, EventTaskUpdate, TaskCommentCreate

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".png", ".jpg", ".jpeg", ".xlsx", ".txt"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

def _check_user_in_event(db: Session, event_id: int, user_id: int):
    """Utility check xem user có trong ban tổ chức sự kiện không."""
    staff = db.query(EventStaffModel).filter(
        EventStaffModel.event_id == event_id,
        EventStaffModel.user_id == user_id
    ).first()
    if not staff:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Bạn không có quyền truy cập sự kiện này"
        )
    return staff

# 1. Tạo Task
def create_task(db: Session, event_id: int, task_data: EventTaskCreate, current_user_id: int):
    _check_user_in_event(db, event_id, current_user_id)

    if not task_data.title.strip():
        raise HTTPException(status_code=400, detail="Tiêu đề task không được để trống")

    if task_data.assignee_id:
        assignee_staff = db.query(EventStaffModel).filter(
            EventStaffModel.event_id == event_id,
            EventStaffModel.user_id == task_data.assignee_id
        ).first()
        if not assignee_staff:
            raise HTTPException(
                status_code=400, 
                detail="Người được gán việc (Assignee) chưa tham gia sự kiện này"
            )
    
    new_task = EventTaskModel(
        event_id=event_id,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        status=TaskStatus.TODO,
        due_date=task_data.due_date,
        assignee_id=task_data.assignee_id,
        created_by=current_user_id
    )

    db.add(new_task)
    db.commit()
    db.refresh(new_task)
    return new_task

# 2. Lấy danh sách Task (Filter, Search, Pagination, Sort)
def get_event_tasks(
    db: Session, 
    event_id: int, 
    current_user_id: int,
    search: Optional[str] = None,
    task_status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    assignee_id: Optional[int] = None,
    sort_by: str = "created_at",
    order: str = "desc",
    page: int = 1,
    size: int = 10
):
    _check_user_in_event(db, event_id, current_user_id)

    query = db.query(EventTaskModel).filter(EventTaskModel.event_id == event_id)

    if search:
        query = query.filter(EventTaskModel.title.ilike(f"%{search}%"))
    if task_status:
        query = query.filter(EventTaskModel.status == task_status)
    if priority:
        query = query.filter(EventTaskModel.priority == priority)
    if assignee_id:
        query = query.filter(EventTaskModel.assignee_id == assignee_id)

    # Sorting
    sort_column = getattr(EventTaskModel, sort_by, EventTaskModel.created_at)
    if order.lower() == "asc":
        query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(sort_column))

    # Pagination
    offset = (page - 1) * size
    tasks = query.offset(offset).limit(size).all()

    if not tasks:
        raise HTTPException(
            status_code=404, 
            detail="Không tìm thấy công việc nào phù hợp với bộ lọc trong sự kiện này."
        )
    return tasks

# 3. Chi tiết Task
def get_task_detail(db: Session, task_id: int, current_user_id: int):
    task = db.query(EventTaskModel).filter(EventTaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy công việc")
    
    _check_user_in_event(db, task.event_id, current_user_id)
    return task

# 4. Cập nhật Task
def update_task(db: Session, task_id: int, task_data: EventTaskUpdate, current_user_id: int):
    task = db.query(EventTaskModel).filter(EventTaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy công việc")

    _check_user_in_event(db, task.event_id, current_user_id)

    if task_data.assignee_id is not None:
        assignee_staff = db.query(EventStaffModel).filter(
            EventStaffModel.event_id == task.event_id,
            EventStaffModel.user_id == task_data.assignee_id
        ).first()
        if not assignee_staff:
            raise HTTPException(status_code=400, detail="Assignee phải là thành viên trong sự kiện")

    update_dict = task_data.model_dump(exclude_unset=True)
    for key, value in update_dict.items():
        setattr(task, key, value)

    task.updated_at = datetime.now()
    db.commit()
    db.refresh(task)
    return task

# 5. Xóa Task
def delete_task(db: Session, task_id: int, current_user_id: int):
    task = db.query(EventTaskModel).filter(EventTaskModel.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Không tìm thấy công việc")

    event = db.query(EventModel).filter(EventModel.id == task.event_id).first()
    
    # Permission matrix: Owner sự kiện, Người tạo task, hoặc Assignee mới được xóa
    if current_user_id not in [event.owner_id, task.created_by, task.assignee_id]:
        raise HTTPException(status_code=403, detail="Bạn không có quyền xóa công việc này")

    db.delete(task)
    db.commit()
    return {"message": "Xóa công việc thành công"}

# 6. Comments (Nâng cao)
def create_comment(db: Session, task_id: int, comment_data: TaskCommentCreate, current_user_id: int):
    task = get_task_detail(db, task_id, current_user_id)
    if not comment_data.content.strip():
        raise HTTPException(status_code=400, detail="Nội dung bình luận không được trống")

    comment = TaskCommentModel(
        task_id=task.id,
        user_id=current_user_id,
        content=comment_data.content
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

def get_comments(db: Session, task_id: int, current_user_id: int):
    task = get_task_detail(db, task_id, current_user_id)
    comments = db.query(TaskCommentModel).filter(TaskCommentModel.task_id == task.id).all()

    if not comments:
        raise HTTPException(
            status_code=404, 
            detail="Công việc này hiện chưa có bình luận nào."
        )
        
    return comments

# 7. Attachments (Nâng cao)
async def upload_attachment(db: Session, task_id: int, file: UploadFile, current_user_id: int):
    task = get_task_detail(db, task_id, current_user_id)
    
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"Định dạng file {ext} không được hỗ trợ")

    contents = await file.read()
    if len(contents) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Dung lượng file vượt quá giới hạn 10MB")

    os.makedirs("uploads", exist_ok=True)
    filename = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join("uploads", filename)

    with open(file_path, "wb") as f:
        f.write(contents)

    attachment = TaskAttachmentModel(
        task_id=task.id,
        file_name=file.filename,
        file_path=file_path,
        file_type=ext
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment