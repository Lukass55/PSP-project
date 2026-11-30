from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_account
from app.schemas import GroupBalancesResponse
from app.services.balance_service import calculate_group_balances

router = APIRouter(tags=["Balances"])


@router.get(
    "/groups/{group_id}/balances",
    response_model=GroupBalancesResponse
)
def get_group_balances(
    group_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    account = get_current_account(request, db)

    return calculate_group_balances(
        db=db,
        organization_id=account.organization_id,
        group_id=group_id
    )