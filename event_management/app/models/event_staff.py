from db.database import Base
from sqlalchemy import Column, Integer, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

# event_id, user_id, role, joined_at

class StaffRole(str, enum.Enum):
    OWNER = "OWNER"
    MEMBER = "MEMBER"

class EventStaffModel(Base):
    __tablename__ = "event_staff"
    event_id = Column(Integer, ForeignKey("events.id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    role = Column(Enum(StaffRole), nullable=False)
    joined_at = Column(DateTime, default=datetime.now, nullable=False)

    event = relationship(
        "EventModel",
        back_populates="staff"
    )

    user = relationship(
        "UserModel",
        back_populates="event_staff"
    )
