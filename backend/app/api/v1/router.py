"""
Shiksha Nigrani - API v1 Master Router
"""
from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.schools import router as schools_router
from app.api.v1.reports import router as reports_router
from app.api.v1.verification import router as verification_router
from app.api.v1.authorities import router as authorities_router
from app.api.v1.representations import router as representations_router
from app.api.v1.representatives import router as representatives_router
from app.api.v1.polls import router as polls_router
from app.api.v1.volunteers import router as volunteers_router
from app.api.v1.finance import router as finance_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.admin import router as admin_router

api_v1_router = APIRouter()

api_v1_router.include_router(auth_router)
api_v1_router.include_router(schools_router)
api_v1_router.include_router(reports_router)
api_v1_router.include_router(verification_router)
api_v1_router.include_router(authorities_router)
api_v1_router.include_router(representations_router)
api_v1_router.include_router(representatives_router)
api_v1_router.include_router(polls_router)
api_v1_router.include_router(volunteers_router)
api_v1_router.include_router(finance_router)
api_v1_router.include_router(analytics_router)
api_v1_router.include_router(admin_router)
