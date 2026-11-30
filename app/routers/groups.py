from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_account, require_admin
from app.models import User, Group, GroupMember, Expense, ExpenseShare
from app.schemas import GroupCreate

router = APIRouter(tags=["Groups"])


@router.get("/groups")
def get_groups(
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)

    groups = db.query(Group).filter(
        Group.organization_id == account.organization_id
    ).order_by(Group.id).all()

    return [
        {"id": group.id, "name": group.name}
        for group in groups
    ]


@router.post("/groups", status_code=201)
def create_group(
    group: GroupCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)

    name = group.name.strip()

    if not name:
        raise HTTPException(
            400, "Grupės pavadinimas negali būti tuščias"
        )

    if account.user_id is None:
        raise HTTPException(
            400, "Paskyra neturi susieto vartotojo"
        )

    if len(group.member_ids) != len(set(group.member_ids)):
        raise HTTPException(
            400, "Tas pats žmogus negali kartotis"
        )

    member_ids = set(group.member_ids)
    member_ids.add(account.user_id)

    if len(member_ids) < 2:
        raise HTTPException(
            400, "Grupėje turi būti bent 2 žmonės"
        )

    users = db.query(User).filter(
        User.id.in_(member_ids),
        User.organization_id == account.organization_id
    ).all()

    if len(users) != len(member_ids):
        raise HTTPException(
            400, "Pasirinkti žmonės nepriklauso jūsų organizacijai"
        )

    new_group = Group(
        name=name,
        account_id=account.id,
        organization_id=account.organization_id
    )

    db.add(new_group)
    db.flush()

    for user in users:
        db.add(GroupMember(
            group_id=new_group.id,
            user_id=user.id
        ))

    db.commit()
    db.refresh(new_group)

    return {
        "id": new_group.id,
        "name": new_group.name,
        "account_id": account.id,
        "member_ids": sorted(member_ids)
    }

@router.delete("/groups/{group_id}")
def delete_group(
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
                Expense.group_id == group_id
            ).delete(synchronize_session=False)

        db.query(GroupMember).filter(
            GroupMember.group_id == group_id
        ).delete(synchronize_session=False)

        db.delete(group)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {"message": "Grupė sėkmingai ištrinta"}