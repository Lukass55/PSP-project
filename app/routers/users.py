from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_account
from app.models import User
from app.schemas import UserCreate

router = APIRouter(tags=["Users"])


@router.get("/users")
def get_users(
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)

    users = db.query(User).filter(
        User.organization_id == account.organization_id
    ).order_by(User.id).all()

    return [
        {
            "id": user.id,
            "name": user.name,
            "surname": user.surname
        }
        for user in users
    ]


@router.post("/users", status_code=201)
def create_user(
    user: UserCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)

    name = user.name.strip()
    surname = user.surname.strip()

    if not name:
        raise HTTPException(
            400, "Vardas negali būti tuščias"
        )

    if not surname:
        raise HTTPException(
            400, "Pavardė negali būti tuščia"
        )

    new_user = User(
        name=name,
        surname=surname,
        account_id=account.id,
        organization_id=account.organization_id
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "id": new_user.id,
        "name": new_user.name,
        "surname": new_user.surname,
        "account_id": new_user.account_id
    }