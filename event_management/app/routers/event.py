from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List
from db.database import get_db
from models.user import UserModel
from schemas.event import EventCreate, EventUpdate, EventResponse
from schemas.event_staff import EventStaffCreate, EventStaffResponse
from dependencies.dependencies import get_current_user 
from services import event_service, member_service


router = APIRouter(prefix="/events", tags=["Event & Member"])

@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def create_event(event_data: EventCreate, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    return event_service.create_event(db, event_data, current_user.id)

@router.get("", response_model=List[EventResponse])
def get_my_events(search: str | None = None, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    return event_service.get_events(db, current_user.id, search)

@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: int, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    return event_service.get_event_detail(db, event_id, current_user.id)

@router.patch("/{event_id}", response_model=EventResponse)
def update_event(event_id: int, event_data: EventUpdate, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    return event_service.update_event(db, event_id, event_data, current_user.id)

@router.delete("/{event_id}")
def delete_event(event_id: int, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    return event_service.delete_event(db, event_id, current_user.id)

# PHẦN EVENT MEMBER

@router.post("/{event_id}/members", response_model=EventStaffResponse, status_code=status.HTTP_201_CREATED)
def add_event_member(event_id: int, staff_data: EventStaffCreate, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    return member_service.add_member(db, event_id, staff_data, current_user.id)

@router.get("/{event_id}/members", response_model=List[EventStaffResponse])
def get_event_members(event_id: int, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    return member_service.get_event_members(db, event_id, current_user.id)

@router.delete("/{event_id}/members/{user_id}")
def remove_event_member(event_id: int, user_id: int, db: Session = Depends(get_db), current_user: UserModel = Depends(get_current_user)):
    return member_service.remove_member(db, event_id, user_id, current_user.id)