from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.dependencies import get_db, get_current_user
from core.rate_limiter import rate_limiter
from schemas.auth import (
    SignupRequest, LoginRequest, TokenResponse, RefreshTokenRequest,
    VerifyEmailRequest, ForgotPasswordRequest, ResetPasswordRequest,
    OTPResponse, MessageResponse,
)
from services.auth import AuthService
from models.user import User

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=MessageResponse, status_code=201)
async def signup(body: SignupRequest, db: AsyncSession = Depends(get_db)):
    rate_limiter.check(f"signup:{body.email}")
    service = AuthService(db)
    await service.signup(
        email=body.email,
        password=body.password,
        full_name=body.full_name,
        organization_name=body.organization_name,
    )
    return {"message": "Account created. Please verify your email with the OTP sent."}


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    rate_limiter.check(f"login:{body.email}")
    service = AuthService(db)
    result = await service.login(email=body.email, password=body.password)
    return TokenResponse(**result)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(body: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    result = await service.refresh_token(refresh_token=body.refresh_token)
    return TokenResponse(**result)


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(body: VerifyEmailRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.verify_email(email=body.email, otp=body.otp)
    return {"message": "Email verified successfully"}


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(body: ForgotPasswordRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.forgot_password(email=body.email)
    return {"message": "If the email exists, an OTP has been sent"}


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(body: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    service = AuthService(db)
    await service.reset_password(email=body.email, otp=body.otp, new_password=body.new_password)
    return {"message": "Password reset successfully"}


@router.get("/me", response_model=dict)
async def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "organization_id": current_user.organization_id,
        "is_email_verified": current_user.is_email_verified,
    }
