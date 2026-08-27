from sqlalchemy.orm import Session
from fastapi import HTTPException
from models.event import EventModel
from models.event_staff import EventStaffModel, StaffRole
from models.user import UserModel
from schemas.event_staff import EventStaffCreate

def add_member(db: Session, event_id: int, staff_data: EventStaffCreate, current_user_id: int):
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Không tìm thấy sự kiện")
        
    # Phân quyền: Owner mới được thêm người
    if event.owner_id != current_user_id:
        raise HTTPException(status_code=403, detail="Chỉ Owner mới có quyền thêm thành viên")
        
    # Kiểm tra user có tồn tại hệ thống không
    user_to_add = db.query(UserModel).filter(UserModel.id == staff_data.user_id).first()
    if not user_to_add:
        raise HTTPException(status_code=404, detail="Không tìm thấy người dùng này trên hệ thống")
        
    # Kiểm tra đã vào event chưa
    existing_staff = db.query(EventStaffModel).filter(
        EventStaffModel.event_id == event_id,
        EventStaffModel.user_id == staff_data.user_id
    ).first()
    if existing_staff:
        raise HTTPException(status_code=400, detail="Người dùng đã là thành viên của sự kiện này")
        
    new_staff = EventStaffModel(
        event_id=event_id,
        user_id=staff_data.user_id,
        role=staff_data.role
    )
    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)
    return new_staff


def get_event_members(db: Session, event_id: int, current_user_id: int):
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Không tìm thấy sự kiện")
    
    # Chỉ thành viên của sự kiện mới được xem danh sách thành viên
    is_member = db.query(EventStaffModel).filter(
        EventStaffModel.event_id == event_id,
        EventStaffModel.user_id == current_user_id
    ).first()
    if not is_member:
        raise HTTPException(status_code=403, detail="Bạn không phải là thành viên của sự kiện này")
        
    members = db.query(EventStaffModel).filter(EventStaffModel.event_id == event_id).all()
    
    if not members:
        raise HTTPException(
            status_code=404, 
            detail="Không có thành viên nào trong sự kiện này."
        )
        
    return members

def remove_member(db: Session, event_id: int, user_id_to_remove: int, current_user_id: int):
    event = db.query(EventModel).filter(EventModel.id == event_id).first()
    if not event:
        raise HTTPException(status_code=404, detail="Không tìm thấy sự kiện")
        
    # 1. Kiểm tra quyền: Người đang thao tác (current_user_id) có phải là OWNER không?
    current_staff = db.query(EventStaffModel).filter(
        EventStaffModel.event_id == event_id,
        EventStaffModel.user_id == current_user_id
    ).first()
    
    if not current_staff or current_staff.role != StaffRole.OWNER:
        raise HTTPException(status_code=403, detail="Chỉ Owner mới có quyền xóa thành viên")
        
    # 2. Tìm người cần bị xóa
    staff_to_remove = db.query(EventStaffModel).filter(
        EventStaffModel.event_id == event_id,
        EventStaffModel.user_id == user_id_to_remove
    ).first()
    
    if not staff_to_remove:
        raise HTTPException(status_code=404, detail="Thành viên này không tồn tại trong sự kiện")
        
    # 3. LOGIC NGHIỆP VỤ: Xử lý khi người bị xóa có quyền OWNER
    if staff_to_remove.role == StaffRole.OWNER:
        # Đếm tổng số lượng OWNER hiện tại của sự kiện này
        owner_count = db.query(EventStaffModel).filter(
            EventStaffModel.event_id == event_id,
            EventStaffModel.role == StaffRole.OWNER
        ).count()
        
        # Nếu chỉ có 1 Owner duy nhất -> Chặn không cho xóa
        if owner_count <= 1:
            raise HTTPException(status_code=400, detail="Không thể xóa Owner duy nhất của sự kiện")
            
        # Nếu có từ 2 Owner trở lên, và người bị xóa lại chính là 'owner_id' (Người tạo gốc) trong bảng events
        if event.owner_id == user_id_to_remove:
            # Tìm một Owner khác còn lại để "chuyển quyền sở hữu"
            another_owner = db.query(EventStaffModel).filter(
                EventStaffModel.event_id == event_id,
                EventStaffModel.role == StaffRole.OWNER,
                EventStaffModel.user_id != user_id_to_remove
            ).first()
            
            # Gán lại owner_id cho sự kiện
            event.owner_id = another_owner.user_id 
            
    # 4. Thực thi xóa khỏi bảng nhân sự
    db.delete(staff_to_remove)
    db.commit()
    
    return {"message": "Đã xóa thành viên thành công"}