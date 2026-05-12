from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.dependencies import get_db, get_current_user
from schemas.session import (
    SessionResponse, UpdateSessionStatusRequest,
    SessionTravelerResponse, JoinSessionResponse,
)
from schemas.auth import MessageResponse
from services.session import SessionService
from models.user import User
from models.session import SessionStatus

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.get("", response_model=list[SessionResponse])
async def list_sessions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = SessionService(db)
    return await service.list_sessions(current_user.organization_id, skip, limit)


@router.get("/{session_id}")
async def get_session(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = SessionService(db)
    return await service.get_session_detail(session_id, current_user.organization_id)


@router.post("/{session_id}/activate", response_model=MessageResponse)
async def activate_session(
    session_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = SessionService(db)
    await service.activate_session(session_id, current_user.organization_id)
    return {"message": "Session activated and invites sent"}


@router.patch("/{session_id}/status", response_model=MessageResponse)
async def update_session_status(
    session_id: int,
    body: UpdateSessionStatusRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = SessionService(db)
    await service.update_status(session_id, current_user.organization_id, body.status)
    return {"message": f"Session status updated to {body.status.value}"}


@router.get("/join/{join_token}", response_model=JoinSessionResponse)
async def join_session(
    join_token: str,
    db: AsyncSession = Depends(get_db),
):
    service = SessionService(db)
    return await service.join_session(join_token)
