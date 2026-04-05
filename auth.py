from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from database import get_db
import model

def get_current_user(x_user_id: int = Header(...), db: Session = Depends(get_db)):
    user = db.query(model.User).filter(model.User.id == x_user_id).first()
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user.status == "inactive":
        raise HTTPException(status_code=403, detail="Your account is inactive")
    
    return user

def require_admin(current_user = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied! Only admins can do this")
    return current_user

def require_analyst(current_user = Depends(get_current_user)):
    if current_user.role not in ["admin", "analyst"]:
        raise HTTPException(status_code=403, detail="Access denied! Only admins and analysts can do this")
    return current_user

def require_viewer(current_user = Depends(get_current_user)):
    if current_user.role not in ["admin", "analyst", "viewer"]:
        raise HTTPException(status_code=403, detail="Access denied!")
    return current_user