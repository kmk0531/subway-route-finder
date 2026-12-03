from fastapi import APIRouter
from app.api.v1.auth import router as auth_router
from app.api.v1.stations import router as stations_router
from app.api.v1.lines import router as lines_router
from app.api.v1.sections import router as sections_router
from app.api.v1.admin import router as admin_router
from app.api.v1.routes import router as routes_router
from app.api.v1.community import router as community_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(stations_router)
api_v1_router.include_router(lines_router)
api_v1_router.include_router(sections_router)
api_v1_router.include_router(admin_router)
api_v1_router.include_router(routes_router)
api_v1_router.include_router(community_router)

