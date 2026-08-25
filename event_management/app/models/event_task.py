from db.database import Base
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

class TaskStatus(str, enum.Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"

class TaskPriority(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class EventTaskModel(Base):
    __tablename__ = "event_tasks"
    id = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.TODO, nullable=False)
    priority = Column(Enum(TaskPriority), default=TaskPriority.MEDIUM, nullable=False)
    
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False) 
    due_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, nullable=False)

    event = relationship("EventModel", back_populates="tasks")
    

    assignee = relationship("UserModel", foreign_keys=[assignee_id], back_populates="assigned_tasks")
    creator = relationship("UserModel", foreign_keys=[created_by])
    
    comments = relationship("TaskCommentModel", back_populates="task", cascade="all, delete-orphan")
    attachments = relationship("TaskAttachmentModel", back_populates="task", cascade="all, delete-orphan")

# --- MODEL CHO TÍNH NĂNG NÂNG CAO ---

class TaskCommentModel(Base):
    __tablename__ = "task_comments"
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("event_tasks.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)

    task = relationship("EventTaskModel", back_populates="comments")
    user = relationship("UserModel")

class TaskAttachmentModel(Base):
    __tablename__ = "task_attachments"
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("event_tasks.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(50), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.now, nullable=False)

    task = relationship("EventTaskModel", back_populates="attachments")