from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
import model
from auth import require_analyst

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@router.get("/summary")
def get_summary(db: Session = Depends(get_db), current_user = Depends(require_analyst)):
    records = db.query(model.FinancialRecord).all()
    total_income = sum(r.amount for r in records if r.type == "income")
    total_expense = sum(r.amount for r in records if r.type == "expense")
    net_balance = total_income - total_expense
    return {
        "total_income": round(total_income, 2),
        "total_expense": round(total_expense, 2),
        "net_balance": round(net_balance, 2),
        "total_records": len(records)
    }

@router.get("/category-totals")
def get_category_totals(db: Session = Depends(get_db), current_user = Depends(require_analyst)):
    records = db.query(model.FinancialRecord).all()
    category_data = {}
    for record in records:
        cat = record.category
        if cat not in category_data:
            category_data[cat] = {"income": 0, "expense": 0}
        if record.type == "income":
            category_data[cat]["income"] += record.amount
        else:
            category_data[cat]["expense"] += record.amount
    for cat in category_data:
        category_data[cat]["income"] = round(category_data[cat]["income"], 2)
        category_data[cat]["expense"] = round(category_data[cat]["expense"], 2)
    return {"category_totals": category_data}

@router.get("/recent-activity")
def get_recent_activity(db: Session = Depends(get_db), current_user = Depends(require_analyst)):
    records = db.query(model.FinancialRecord)\
        .order_by(model.FinancialRecord.created_at.desc())\
        .limit(10).all()
    result = []
    for r in records:
        result.append({
            "id": r.id,
            "amount": r.amount,
            "type": r.type,
            "category": r.category,
            "date": r.date,
            "notes": r.notes
        })
    return {"recent_activity": result}

@router.get("/monthly-trends")
def get_monthly_trends(db: Session = Depends(get_db), current_user = Depends(require_analyst)):
    records = db.query(model.FinancialRecord).all()
    monthly_data = {}
    for record in records:
        month_key = record.date.strftime("%Y-%m")
        if month_key not in monthly_data:
            monthly_data[month_key] = {"income": 0, "expense": 0}
        if record.type == "income":
            monthly_data[month_key]["income"] += record.amount
        else:
            monthly_data[month_key]["expense"] += record.amount
    for month in monthly_data:
        monthly_data[month]["income"] = round(monthly_data[month]["income"], 2)
        monthly_data[month]["expense"] = round(monthly_data[month]["expense"], 2)
    return {"monthly_trends": dict(sorted(monthly_data.items()))}

@router.get("/ratio")
def get_ratio(db: Session = Depends(get_db), current_user = Depends(require_analyst)):
    records = db.query(model.FinancialRecord).all()
    total_income = sum(r.amount for r in records if r.type == "income")
    total_expense = sum(r.amount for r in records if r.type == "expense")
    ratio = 0 if total_income == 0 else round((total_expense / total_income) * 100, 2)
    return {
        "income": round(total_income, 2),
        "expense": round(total_expense, 2),
        "expense_percentage_of_income": f"{ratio}%"
    }