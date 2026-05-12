from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from core.dependencies import get_db, get_current_user
from schemas.email import (
    ConnectGmailRequest, ConnectIMAPRequest,
    EmailAccountResponse, EmailResponse,
)
from schemas.auth import MessageResponse
from services.email import EmailService
from models.user import User

router = APIRouter(prefix="/email", tags=["Email"])


@router.get("/auth/gmail")
async def gmail_auth_url(current_user: User = Depends(get_current_user)):
    url = EmailService.get_gmail_auth_url()
    return {"auth_url": url}


@router.post("/connect/gmail", response_model=EmailAccountResponse)
async def connect_gmail(
    body: ConnectGmailRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = EmailService(db)
    account = await service.connect_gmail(
        organization_id=current_user.organization_id,
        authorization_code=body.authorization_code,
    )
    return account


@router.post("/connect/imap", response_model=EmailAccountResponse)
async def connect_imap(
    body: ConnectIMAPRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = EmailService(db)
    account = await service.connect_imap(
        organization_id=current_user.organization_id,
        email_address=body.email_address,
        imap_host=body.imap_host,
        imap_port=body.imap_port,
        imap_username=body.imap_username,
        imap_password=body.imap_password,
    )
    return account


@router.get("/accounts", response_model=list[EmailAccountResponse])
async def list_accounts(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = EmailService(db)
    return await service.list_accounts(current_user.organization_id)


@router.delete("/accounts/{account_id}", response_model=MessageResponse)
async def disconnect_account(
    account_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = EmailService(db)
    await service.disconnect_account(account_id, current_user.organization_id)
    return {"message": "Account disconnected"}


@router.post("/accounts/{account_id}/fetch", response_model=MessageResponse)
async def fetch_emails(
    account_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = EmailService(db)
    count = await service.fetch_and_store_emails(account_id)
    return {"message": f"Fetched and stored {count} new emails"}


@router.get("/emails", response_model=list[EmailResponse])
async def list_emails(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = EmailService(db)
    return await service.list_emails(current_user.organization_id, skip, limit)
