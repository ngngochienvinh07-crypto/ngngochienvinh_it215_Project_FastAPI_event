from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from db.database import get_db
from models.user import UserModel
from schemas.user import UserResponse
from dependencies.dependencies import get_current_user, get_admin_user 
from services import user_service

router = APIRouter(prefix="/users", tags=["User"])

@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: UserModel = Depends(get_current_user)):
    return current_user

@router.get("", response_model=List[UserResponse])
def get_all_users(
    search: str | None = Query(None, description="Tìm theo tên hoặc email"),
    is_active: bool | None = Query(None, description="Lọc theo trạng thái"),
    db: Session = Depends(get_db),
    admin_user: UserModel = Depends(get_admin_user)
):
    return user_service.get_users(db, search=search, is_active=is_active)