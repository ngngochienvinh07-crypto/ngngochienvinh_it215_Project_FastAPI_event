from sqlalchemy.orm import Session
from fastapi import HTTPException
from models.user import UserModel
from schemas.user import UserCreate, UserLogin
from core.security import get_password_hash, verify_password, create_access_token

def register_user(db: Session, user_data: UserCreate):
    # Kiểm tra email trùng
    existing_user = db.query(UserModel).filter(UserModel.email == user_data.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email này đã được sử dụng")
    
    # Hash password và lưu
    hashed_password = get_password_hash(user_data.password)
    new_user = UserModel(
        email=user_data.email,
        full_name=user_data.full_name,
        password_hash=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def authenticate_user(db: Session, login_data: UserLogin):
    user = db.query(UserModel).filter(UserModel.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không chính xác")
        
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Tài khoản đã bị vô hiệu hóa")
        
    access_token = create_access_token(data={"sub": str(user.id)})
    return {"access_token": access_token, "token_type": "bearer"}