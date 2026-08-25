from pydantic import BaseModel, ConfigDict
from datetime import datetime

class EventBase(BaseModel):
    name: str
    description: str | None = None

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    name: str | None = None
    description: str | None = None

class EventResponse(EventBase):
    id: int
    owner_id: int
    created_at: datetime
    model_config = ConfigDict(
        from_attributes=True
    )
