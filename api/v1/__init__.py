from fastapi import APIRouter
from api.v1.auth import router as auth_router
from api.v1.organization import router as org_router
from api.v1.subscription import router as sub_router
from api.v1.email import router as email_router
from api.v1.traveler import router as traveler_router
from api.v1.session import router as session_router

v1_router = APIRouter(prefix="/api/v1")
v1_router.include_router(auth_router)
v1_router.include_router(org_router)
v1_router.include_router(sub_router)
v1_router.include_router(email_router)
v1_router.include_router(traveler_router)
v1_router.include_router(session_router)
