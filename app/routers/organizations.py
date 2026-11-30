from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from app.database import get_db
from app.dependencies import get_current_account, require_admin
from app.models import Account, User, Organization
from app.schemas import MemberCreate, OrganizationSettingsUpdate

router = APIRouter(tags=["Organizations"])
password_hash = PasswordHash.recommended()


@router.get("/organization")
def get_organization(
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)
    organization = db.get(Organization, account.organization_id)

    if organization is None:
        raise HTTPException(404, "Organizacija nerasta")

    return {
        "id": organization.id,
        "name": organization.name,
        "expense_limit": str(organization.expense_limit),
        "role": account.role
    }


@router.put("/organization/settings")
def update_settings(
    data: OrganizationSettingsUpdate,
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)
    require_admin(account)

    organization = db.get(Organization, account.organization_id)

    if organization is None:
        raise HTTPException(404, "Organizacija nerasta")

    organization.expense_limit = data.expense_limit

    db.commit()

    return {
        "message": "Nustatymai atnaujinti",
        "expense_limit": str(organization.expense_limit)
    }


@router.post("/organization/members", status_code=201)
def create_member(
    data: MemberCreate,
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)
    require_admin(account)

    username = data.username.strip()
    name = data.name.strip()
    surname = data.surname.strip()

    if len(username) < 3 or not name or not surname:
        raise HTTPException(400, "Neteisingi nario duomenys")

    existing = db.query(Account).filter(
        Account.username == username
    ).first()

    if existing:
        raise HTTPException(409, "Naudotojo vardas jau užimtas")

    member = Account(
        username=username,
        password_hash=password_hash.hash(data.password),
        name=name,
        surname=surname,
        organization_id=account.organization_id,
        role="member"
    )

    db.add(member)
    db.flush()

    user = User(
        name=name,
        surname=surname,
        account_id=member.id,
        organization_id=account.organization_id
    )

    db.add(user)
    db.flush()

    member.user_id = user.id

    db.commit()

    return {
        "id": member.id,
        "username": member.username,
        "organization_id": member.organization_id,
        "role": member.role
    }