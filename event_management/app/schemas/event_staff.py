from pydantic import BaseModel, ConfigDict
from datetime import datetime
from models.event_staff import StaffRole

class EventStaffBase(BaseModel):
    user_id: int
    role: StaffRole

class EventStaffCreate(EventStaffBase):
    pass

class EventStaffResponse(EventStaffBase):
    event_id: int
    joined_at: datetime
    model_config = ConfigDict(
        from_attributes=True
    )
