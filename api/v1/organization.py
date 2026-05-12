from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.dependencies import get_db, get_current_user
from schemas.organization import OrganizationResponse, UpdateOrganizationRequest
from schemas.auth import MessageResponse
from services.organization import OrganizationService
from models.user import User

router = APIRouter(prefix="/organizations", tags=["Organizations"])


@router.get("/{org_id}", response_model=OrganizationResponse)
async def get_organization(
    org_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = OrganizationService(db)
    return await service.get_organization(org_id)


@router.put("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: int,
    body: UpdateOrganizationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = OrganizationService(db)
    return await service.update_organization(org_id, name=body.name, user_id=current_user.id)


@router.get("/{org_id}/members")
async def list_members(
    org_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = OrganizationService(db)
    return await service.list_members(org_id)


@router.post("/{org_id}/members", response_model=dict, status_code=201)
async def add_member(
    org_id: int,
    email: str,
    full_name: str,
    role: str = "member",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = OrganizationService(db)
    return await service.add_member(org_id, email=email, full_name=full_name, role=role)
