"""
Life Archive — Service functions for expense records.
"""
from datetime import date
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from app.models.expense import Expense
from app.schemas.expense import ExpenseCreate, ExpenseUpdate


def create_expense(db: Session, schema: ExpenseCreate) -> Expense:
    expense = Expense(**schema.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def get_expense(db: Session, expense_id: int) -> Optional[Expense]:
    return db.query(Expense).filter(Expense.id == expense_id).first()


def update_expense(db: Session, expense: Expense, schema: ExpenseUpdate) -> Expense:
    for field, value in schema.model_dump(exclude_unset=True).items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


def list_expenses(db: Session, category: Optional[str] = None,
                  expense_type: Optional[str] = None,
                  start_date: Optional[date] = None,
                  end_date: Optional[date] = None,
                  limit: int = 100, offset: int = 0):
    q = db.query(Expense)
    if category:
        q = q.filter(Expense.category == category)
    if expense_type:
        q = q.filter(Expense.type == expense_type)
    if start_date:
        q = q.filter(Expense.date >= start_date)
    if end_date:
        q = q.filter(Expense.date <= end_date)
    return q.order_by(Expense.date.desc()).limit(limit).offset(offset).all()


def get_monthly_summary(db: Session, year: int, month: int) -> Dict[str, Any]:
    """Get financial summary for a specific month."""
    from datetime import datetime
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1)
    else:
        end = date(year, month + 1, 1)

    expenses = db.query(Expense).filter(
        Expense.type == "expense",
        Expense.date >= start,
        Expense.date < end
    ).all()
    incomes = db.query(Expense).filter(
        Expense.type == "income",
        Expense.date >= start,
        Expense.date < end
    ).all()

    total_expense = sum(e.amount for e in expenses)
    total_income = sum(i.amount for i in incomes)

    # Group by category
    categories: Dict[str, float] = {}
    for e in expenses:
        categories[e.category] = categories.get(e.category, 0) + e.amount

    return {
        "year": year,
        "month": month,
        "total_expense": round(total_expense, 2),
        "total_income": round(total_income, 2),
        "balance": round(total_income - total_expense, 2),
        "categories": categories,
        "expense_count": len(expenses),
        "income_count": len(incomes),
    }
