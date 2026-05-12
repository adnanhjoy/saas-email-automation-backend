from sqlalchemy.ext.asyncio import AsyncSession
from repositories.organization import OrganizationRepository
from repositories.user import UserRepository
from core.exceptions import NotFoundException, ForbiddenException


class OrganizationService:
    def __init__(self, db: AsyncSession):
        self.org_repo = OrganizationRepository(db)
        self.user_repo = UserRepository(db)

    async def get_organization(self, org_id: int) -> dict:
        org = await self.org_repo.get_by_id(org_id)
        if not org:
            raise NotFoundException("Organization not found")
        user_count = await self.user_repo.count_by_organization(org_id)
        return {
            "id": org.id,
            "name": org.name,
            "slug": org.slug,
            "is_active": org.is_active,
            "user_count": user_count,
            "created_at": org.created_at,
            "updated_at": org.updated_at,
        }

    async def update_organization(self, org_id: int, name: str | None, user_id: int) -> dict:
        org = await self.org_repo.get_by_id(org_id)
        if not org:
            raise NotFoundException("Organization not found")
        user = await self.user_repo.get_by_id(user_id)
        if not user or user.organization_id != org_id:
            raise ForbiddenException("Access denied")
        if name:
            org = await self.org_repo.update(org, name=name)
        return {
            "id": org.id,
            "name": org.name,
            "slug": org.slug,
            "is_active": org.is_active,
        }

    async def list_members(self, org_id: int) -> list[dict]:
        users = await self.user_repo.list(organization_id=org_id)
        return [
            {
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "role": u.role,
                "is_active": u.is_active,
                "is_email_verified": u.is_email_verified,
            }
            for u in users
        ]

    async def add_member(self, org_id: int, email: str, full_name: str, role: str = "member") -> dict:
        from services.subscription import SubscriptionService
        sub_service = SubscriptionService(self.org_repo.session)
        await sub_service.enforce_plan_limit(org_id)

        from core.security import hash_password
        import secrets
        temp_password = secrets.token_urlsafe(12)
        user = await self.user_repo.create(
            email=email,
            password_hash=hash_password(temp_password),
            full_name=full_name,
            role=role,
            organization_id=org_id,
        )
        return {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "temp_password": temp_password,
        }
