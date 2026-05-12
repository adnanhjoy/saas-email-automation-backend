from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from models.email_account import AccountType


class ConnectGmailRequest(BaseModel):
    authorization_code: str


class ConnectIMAPRequest(BaseModel):
    email_address: EmailStr
    imap_host: str
    imap_port: int = 993
    imap_username: str
    imap_password: str


class EmailAccountResponse(BaseModel):
    id: int
    organization_id: int
    email_address: str
    account_type: AccountType
    is_active: bool
    last_synced_at: str | None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EmailResponse(BaseModel):
    id: int
    account_id: int
    subject: str | None
    sender: str | None
    received_at: datetime | None
    is_processed: bool
    is_booking: bool | None

    class Config:
        from_attributes = True


class EmailDetailResponse(EmailResponse):
    recipients: str | None
    body_text: str | None
    body_html: str | None
