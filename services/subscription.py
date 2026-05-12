from sqlalchemy.ext.asyncio import AsyncSession
from datetime import date

from repositories.subscription import SubscriptionRepository
from repositories.user import UserRepository
from core.exceptions import ForbiddenException, NotFoundException
from core.config import settings
from models.subscription import Subscription, SubscriptionPlan


class SubscriptionService:
    def __init__(self, db: AsyncSession):
        self.sub_repo = SubscriptionRepository(db)
        self.user_repo = UserRepository(db)

    async def get_subscription(self, organization_id: int) -> Subscription | None:
        return await self.sub_repo.get_by_organization(organization_id)

    async def upgrade_plan(self, organization_id: int, plan: SubscriptionPlan, stripe_id: str | None = None) -> Subscription:
        sub = await self.sub_repo.get_by_organization(organization_id)
        max_users = settings.PREMIUM_PLAN_MAX_USERS if plan == SubscriptionPlan.PREMIUM else settings.FREE_PLAN_MAX_USERS
        price = 99.0 if plan == SubscriptionPlan.PREMIUM else 0.0

        if sub:
            sub = await self.sub_repo.update(
                sub,
                plan=plan,
                max_users=max_users,
                price=price,
                stripe_subscription_id=stripe_id or sub.stripe_subscription_id,
            )
        else:
            sub = await self.sub_repo.create(
                organization_id=organization_id,
                plan=plan,
                max_users=max_users,
                start_date=date.today(),
                is_active=True,
                price=price,
                stripe_subscription_id=stripe_id,
            )
        return sub

    async def enforce_plan_limit(self, organization_id: int) -> None:
        sub = await self.sub_repo.get_by_organization(organization_id)
        if not sub:
            return
        current_count = await self.user_repo.count_by_organization(organization_id)
        if current_count >= sub.max_users:
            raise ForbiddenException(
                f"Plan limit reached. Maximum {sub.max_users} users allowed. "
                f"Upgrade to premium for up to {settings.PREMIUM_PLAN_MAX_USERS} users."
            )

    async def cancel_subscription(self, organization_id: int) -> Subscription:
        sub = await self.sub_repo.get_by_organization(organization_id)
        if not sub:
            raise NotFoundException("No active subscription")
        sub = await self.sub_repo.update(
            sub,
            is_active=False,
            end_date=date.today(),
        )
        return sub
