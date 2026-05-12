from fastapi import Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Generator, AsyncGenerator

from db.session import get_async_session
from core.security import decode_token
from core.exceptions import UnauthorizedException, ForbiddenException
from repositories.user import UserRepository
from models.user import User

security_scheme = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async for session in get_async_session():
        yield session


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not credentials:
        raise UnauthorizedException("Not authenticated")
    try:
        payload = decode_token(credentials.credentials)
        if payload.get("type") != "access":
            raise UnauthorizedException("Invalid token type")
        user_id = payload.get("sub")
        if not user_id:
            raise UnauthorizedException("Invalid token payload")
    except ValueError:
        raise UnauthorizedException("Invalid or expired token")

    repo = UserRepository(db)
    user = await repo.get_by_id(int(user_id))
    if not user:
        raise UnauthorizedException("User not found")
    if not user.is_active:
        raise ForbiddenException("Account is deactivated")
    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_email_verified:
        raise ForbiddenException("Email not verified")
    return current_user


def require_role(role: str):
    async def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if current_user.role != role and current_user.role != "admin":
            raise ForbiddenException(f"Requires role: {role}")
        return current_user
    return role_checker


async def get_organization_id(request: Request) -> int | None:
    org_id = request.headers.get("X-Organization-ID")
    if org_id:
        return int(org_id)
    return None
