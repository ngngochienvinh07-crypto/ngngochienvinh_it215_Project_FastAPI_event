from db.database import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

# id, email, password_hash, full_name, role, is_active, created_at
class UserRole(str, enum.Enum):
    USER = "USER"
    ADMIN = "ADMIN"

class UserModel(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.USER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)

    owned_events = relationship(
        "EventModel",
        back_populates="owner"
    )

    event_staff = relationship(
        "EventStaffModel",
        back_populates="user"
    )

    assigned_tasks = relationship(
        "EventTaskModel",
        foreign_keys="[EventTaskModel.assignee_id]",
        back_populates="assignee"
    )
