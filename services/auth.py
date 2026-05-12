import secrets
from sqlalchemy.ext.asyncio import AsyncSession

from repositories.user import UserRepository
from repositories.organization import OrganizationRepository
from repositories.subscription import SubscriptionRepository
from services.notification import NotificationService
from core.security import hash_password, verify_password, create_access_token, create_refresh_token
from core.exceptions import ConflictException, UnauthorizedException, NotFoundException
from models.subscription import SubscriptionPlan, Subscription
from models.user import User
from datetime import date, datetime, timezone
from integrations.redis import store_otp, verify_otp


class AuthService:
    def __init__(self, db: AsyncSession):
        self.user_repo = UserRepository(db)
        self.org_repo = OrganizationRepository(db)
        self.sub_repo = SubscriptionRepository(db)
        self.notification = NotificationService()

    async def signup(self, email: str, password: str, full_name: str, organization_name: str) -> User:
        existing = await self.user_repo.get_by_email(email)
        if existing:
            raise ConflictException("Email already registered")

        slug = organization_name.lower().replace(" ", "-") + "-" + secrets.token_hex(4)
        org = await self.org_repo.create(name=organization_name, slug=slug)
        await self.sub_repo.create(
            organization_id=org.id,
            plan=SubscriptionPlan.FREE,
            max_users=5,
            start_date=date.today(),
            is_active=True,
        )
        user = await self.user_repo.create(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            role="owner",
            organization_id=org.id,
        )
        otp = self._generate_otp()
        await store_otp(email, otp)
        await self.notification.send_otp_email(email, otp)
        return user

    async def login(self, email: str, password: str) -> dict:
        user = await self.user_repo.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedException("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedException("Account is deactivated")
        access = create_access_token(user.id, {"org_id": user.organization_id, "role": user.role})
        refresh = create_refresh_token(user.id)
        return {"access_token": access, "refresh_token": refresh}

    async def refresh_token(self, refresh_token: str) -> dict:
        from core.security import decode_token
        try:
            payload = decode_token(refresh_token)
            if payload.get("type") != "refresh":
                raise UnauthorizedException("Invalid token type")
            user_id = payload.get("sub")
        except ValueError:
            raise UnauthorizedException("Invalid or expired refresh token")
        user = await self.user_repo.get_by_id(int(user_id))
        if not user:
            raise NotFoundException("User not found")
        access = create_access_token(user.id, {"org_id": user.organization_id, "role": user.role})
        return {"access_token": access, "refresh_token": refresh_token}

    async def verify_email(self, email: str, otp: str) -> None:
        valid = await verify_otp(email, otp)
        if not valid:
            raise UnauthorizedException("Invalid or expired OTP")
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise NotFoundException("User not found")
        await self.user_repo.update(user, is_email_verified=True)

    async def forgot_password(self, email: str) -> None:
        user = await self.user_repo.get_by_email(email)
        if not user:
            return
        otp = self._generate_otp()
        await store_otp(email, otp)
        await self.notification.send_otp_email(email, otp)

    async def reset_password(self, email: str, otp: str, new_password: str) -> None:
        valid = await verify_otp(email, otp)
        if not valid:
            raise UnauthorizedException("Invalid or expired OTP")
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise NotFoundException("User not found")
        await self.user_repo.update(user, password_hash=hash_password(new_password))

    async def get_current_user(self, user_id: int) -> User | None:
        return await self.user_repo.get_by_id(user_id)

    def _generate_otp(self) -> str:
        return str(secrets.randbelow(900000) + 100000)
