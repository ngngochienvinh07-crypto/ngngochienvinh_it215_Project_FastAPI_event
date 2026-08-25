from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.event import EventModel
from models.event_staff import EventStaffModel, StaffRole
from schemas.event import EventCreate, EventUpdate

def create_event(db: Session, event_data: EventCreate, current_user_id: int):
    # Validate logic nghiệp vụ
    if not event_data.name.strip():
        raise HTTPException(status_code=400, detail="Tên sự kiện không được để trống")
    if len(event_data.name) > 150:
        raise HTTPException(status_code=400, detail="Tên sự kiện không được vượt quá 150 ký tự")

    # 1. Tạo sự kiện mới
    new_event = EventModel(
        name=event_data.name,
        description=event_data.description,
        owner_id=current_user_id
    )
    db.add(new_event)
    db.commit()
    db.refresh(new_event)
    
    # 2. Tự động thêm chính người tạo vào danh sách thành viên với quyền OWNER
    owner_staff = EventStaffModel(
        event_id=new_event.id,
        user_id=current_user_id,
        role=StaffRole.OWNER
    )
    db.add(owner_staff)
    db.commit()
    
    return new_event

def get_events(db: Session, current_user_id: int, search: str | None = None):
    # Dùng Join để tìm các sự kiện mà user này có trong danh sách staff
    query = db.query(EventModel).join(EventStaffModel).filter(EventStaffModel.user_id == current_user_id)
    
    if search:
        query = query.filter(EventModel.name.ilike(f"%{search}%"))
        
    events = query.all()
    
    # Kiểm tra nếu danh sách rỗng thì ném ra thông báo
    if not events:
        raise HTTPException(
            status_code=404, 
            detail="Bạn chưa tham gia hoặc sở hữu sự kiện nào phù hợp với tìm kiếm."
        )
        
    return events

def get_event_detail(db: Session, event_id: int, current_user_id: int):
    # Chỉ thành viên mới được xem
    staff = db.query(EventStaffModel).filter(
        EventStaffModel.event_id == event_id,
        EventStaffModel.user_id == current_user_id
    ).first()
    
    if not staff:
        raise HTTPException(status_code=403, detail="Bạn không phải là thành viên của sự kiện này")
        
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Không tìm thấy sự kiện")
    return event

def update_event(db: Session, event_id: int, event_data: EventUpdate, current_user_id: int):
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Không tìm thấy sự kiện")
        
    # Phân quyền: Chỉ Owner mới được sửa
    staff = db.query(EventStaffModel).filter(
        EventStaffModel.event_id == event_id,
        EventStaffModel.user_id == current_user_id
    ).first()
    
    if not staff or staff.role != StaffRole.OWNER:
        raise HTTPException(status_code=403, detail="Chỉ Owner mới được cập nhật sự kiện")
        
    if event_data.name is not None:
        if not event_data.name.strip():
            raise HTTPException(status_code=400, detail="Tên sự kiện không được để trống")
        event.name = event_data.name
    if event_data.description is not None:
        event.description = event_data.description
        
    db.commit()
    db.refresh(event)
    return event

def delete_event(db: Session, event_id: int, current_user_id: int):
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Không tìm thấy sự kiện")
        
    # Phân quyền: Chỉ Owner mới được xóa
    staff = db.query(EventStaffModel).filter(
        EventStaffModel.event_id == event_id,
        EventStaffModel.user_id == current_user_id
    ).first()
    
    if not staff or staff.role != StaffRole.OWNER:
        raise HTTPException(status_code=403, detail="Chỉ Owner mới được xóa sự kiện")
        
    db.delete(event)
    db.commit()
    return {"message": "Đã xóa sự kiện thành công"}