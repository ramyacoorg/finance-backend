from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
import model, schemas
from auth import require_admin, get_current_user

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=schemas.UserResponse)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    existing = db.query(model.User).filter(model.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    if user.role not in ["admin", "analyst", "viewer"]:
        raise HTTPException(status_code=400, detail="Role must be admin, analyst or viewer")
    new_user = model.User(
        name=user.name,
        email=user.email,
        password=user.password,
        role=user.role,
        status="active"
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login")
def login(request: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(model.User).filter(model.User.email == request.email).first()
    if not user or user.password != request.password:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if user.status == "inactive":
        raise HTTPException(status_code=403, detail="Your account is inactive")
    return schemas.LoginResponse(
        message="Login successful",
        user_id=user.id,
        role=user.role,
        name=user.name
    )

@router.get("/all", response_model=list[schemas.UserResponse])
def get_all_users(db: Session = Depends(get_db), current_user = Depends(require_admin)):
    return db.query(model.User).all()

@router.get("/{user_id}", response_model=schemas.UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    if current_user.role == "viewer" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="You can only view your own profile")
    user = db.query(model.User).filter(model.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.put("/{user_id}", response_model=schemas.UserResponse)
def update_user(user_id: int, updates: schemas.UserUpdate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    user = db.query(model.User).filter(model.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if updates.role and updates.role not in ["admin", "analyst", "viewer"]:
        raise HTTPException(status_code=400, detail="Role must be admin, analyst or viewer")
    if updates.status and updates.status not in ["active", "inactive"]:
        raise HTTPException(status_code=400, detail="Status must be active or inactive")
    if updates.name:
        user.name = updates.name
    if updates.role:
        user.role = updates.role
    if updates.status:
        user.status = updates.status
    db.commit()
    db.refresh(user)
    return user

@router.delete("/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    user = db.query(model.User).filter(model.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"message": f"User {user.name} deleted successfully"}