from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.dependencies import get_db, get_current_user
from schemas.subscription import SubscriptionResponse, UpgradeSubscriptionRequest
from schemas.auth import MessageResponse
from services.subscription import SubscriptionService
from models.user import User

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


@router.get("/{org_id}", response_model=SubscriptionResponse)
async def get_subscription(
    org_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = SubscriptionService(db)
    sub = await service.get_subscription(org_id)
    if not sub:
        from core.exceptions import NotFoundException
        raise NotFoundException("No subscription found")
    return sub


@router.post("/{org_id}/upgrade", response_model=SubscriptionResponse)
async def upgrade_subscription(
    org_id: int,
    body: UpgradeSubscriptionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = SubscriptionService(db)
    sub = await service.upgrade_plan(
        organization_id=org_id,
        plan=body.plan,
        stripe_id=body.stripe_subscription_id,
    )
    return sub


@router.post("/{org_id}/cancel", response_model=SubscriptionResponse)
async def cancel_subscription(
    org_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = SubscriptionService(db)
    return await service.cancel_subscription(org_id)
