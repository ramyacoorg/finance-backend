from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
import model, schemas
from auth import require_admin, require_analyst
from datetime import datetime
from typing import Optional

router = APIRouter(prefix="/records", tags=["Financial Records"])

@router.post("/", response_model=schemas.RecordResponse)
def create_record(record: schemas.RecordCreate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    if record.type not in ["income", "expense"]:
        raise HTTPException(status_code=400, detail="Type must be income or expense")
    if record.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be greater than 0")
    new_record = model.FinancialRecord(
        amount=record.amount,
        type=record.type,
        category=record.category,
        date=record.date,
        notes=record.notes,
        user_id=current_user.id
    )
    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return new_record

@router.get("/", response_model=list[schemas.RecordResponse])
def get_all_records(
    type: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    db: Session = Depends(get_db),
    current_user = Depends(require_analyst)
):
    query = db.query(model.FinancialRecord)
    if type:
        query = query.filter(model.FinancialRecord.type == type)
    if category:
        query = query.filter(model.FinancialRecord.category == category)
    if start_date:
        query = query.filter(model.FinancialRecord.date >= start_date)
    if end_date:
        query = query.filter(model.FinancialRecord.date <= end_date)
    return query.all()

@router.get("/{record_id}", response_model=schemas.RecordResponse)
def get_record(record_id: int, db: Session = Depends(get_db), current_user = Depends(require_analyst)):
    record = db.query(model.FinancialRecord).filter(model.FinancialRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    return record

@router.put("/{record_id}", response_model=schemas.RecordResponse)
def update_record(record_id: int, updates: schemas.RecordUpdate, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    record = db.query(model.FinancialRecord).filter(model.FinancialRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    if updates.type and updates.type not in ["income", "expense"]:
        raise HTTPException(status_code=400, detail="Type must be income or expense")
    if updates.amount and updates.amount <= 0:
        raise HTTPException(status_code=400, detail="Amount must be greater than 0")
    if updates.amount:
        record.amount = updates.amount
    if updates.type:
        record.type = updates.type
    if updates.category:
        record.category = updates.category
    if updates.date:
        record.date = updates.date
    if updates.notes:
        record.notes = updates.notes
    db.commit()
    db.refresh(record)
    return record

@router.delete("/{record_id}")
def delete_record(record_id: int, db: Session = Depends(get_db), current_user = Depends(require_admin)):
    record = db.query(model.FinancialRecord).filter(model.FinancialRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")
    db.delete(record)
    db.commit()
    return {"message": "Record deleted successfully"}