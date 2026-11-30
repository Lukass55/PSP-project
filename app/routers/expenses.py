from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_account, require_admin
from app.models import Group, Expense, ExpenseShare
from app.schemas import ExpenseCreate
from app.services.expense_service import (
    create_expense as create_expense_service
)

router = APIRouter(tags=["Expenses"])


@router.post("/groups/{group_id}/expenses")
def create_expense(
    group_id: int,
    expense: ExpenseCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)

    return create_expense_service(
        db=db,
        organization_id=account.organization_id,
        group_id=group_id,
        expense=expense
    )


@router.delete("/groups/{group_id}/expenses")
def reset_group_expenses(
    group_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)

    group = db.query(Group).filter(
        Group.id == group_id,
        Group.organization_id == account.organization_id
    ).first()

    if group is None:
        raise HTTPException(404, "Grupė nerasta")

    require_admin(account)

    expense_ids = [
        expense.id
        for expense in db.query(Expense).filter(
            Expense.group_id == group_id
        ).all()
    ]

    try:
        if expense_ids:
            db.query(ExpenseShare).filter(
                ExpenseShare.expense_id.in_(expense_ids)
            ).delete(synchronize_session=False)

            db.query(Expense).filter(
                Expense.id.in_(expense_ids)
            ).delete(synchronize_session=False)

        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Grupės išlaidos išvalytos",
        "deleted_expenses": len(expense_ids)
    }