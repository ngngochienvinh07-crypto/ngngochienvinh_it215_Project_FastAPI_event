from db.database import Base
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

# id, name, description, owner_id, created_at
class EventModel(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)

    owner = relationship(
        "UserModel",
        back_populates="owned_events"
    )

    staff = relationship(
        "EventStaffModel",
        back_populates="event",
        cascade="all, delete-orphan"
    )

    tasks = relationship(
        "EventTaskModel",
        back_populates="event",
        cascade="all, delete-orphan"
    )
