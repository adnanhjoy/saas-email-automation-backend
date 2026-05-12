from pydantic import BaseModel
from datetime import date, datetime
from models.subscription import SubscriptionPlan


class SubscriptionResponse(BaseModel):
    id: int
    organization_id: int
    plan: SubscriptionPlan
    max_users: int
    start_date: date
    end_date: date | None
    is_active: bool
    price: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UpgradeSubscriptionRequest(BaseModel):
    plan: SubscriptionPlan
    stripe_subscription_id: str | None = None
