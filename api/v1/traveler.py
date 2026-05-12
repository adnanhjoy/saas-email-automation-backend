from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.dependencies import get_db, get_current_user
from schemas.traveler import TravelerResponse
from services.traveler import TravelerService
from models.user import User

router = APIRouter(prefix="/travelers", tags=["Travelers"])


@router.get("", response_model=list[TravelerResponse])
async def list_travelers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TravelerService(db)
    return await service.list_travelers(current_user.organization_id, skip, limit)


@router.get("/{traveler_id}", response_model=TravelerResponse)
async def get_traveler(
    traveler_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TravelerService(db)
    return await service.get_traveler(traveler_id)
