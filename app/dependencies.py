from fastapi import HTTPException, Request
from sqlalchemy.orm import Session

from app.models import Account


def get_current_account(request: Request, db: Session):
    account_id = request.session.get("account_id")

    if account_id is None:
        raise HTTPException(401, "Turite prisijungti")

    account = db.query(Account).filter(
        Account.id == account_id
    ).first()

    if account is None:
        request.session.clear()
        raise HTTPException(401, "Paskyra nerasta")

    return account

def require_admin(account: Account):
    if account.role != "admin":
        raise HTTPException(
            403, "Šį veiksmą gali atlikti tik administratorius"
        )