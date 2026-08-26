from sqlalchemy.orm import Session
from fastapi import HTTPException
from models.user import UserModel

def get_users(db: Session, search: str | None = None, is_active: bool | None = None):
    query = db.query(UserModel)
    
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (UserModel.full_name.ilike(search_filter)) | 
            (UserModel.email.ilike(search_filter))
        )
        
    if is_active is not None:
        query = query.filter(UserModel.is_active == is_active)

    users = query.all()
    if not users:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng nào phù hợp.")
    return users