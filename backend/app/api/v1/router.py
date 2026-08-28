"""v1 路由聚合。"""
from fastapi import APIRouter

from app.api.v1 import admin, admin_community, admin_social, auth, community, creation, creator, operator, project, scenic, site, social, trade, user

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(user.router)
api_router.include_router(scenic.router)
api_router.include_router(creation.router)
api_router.include_router(project.router)
api_router.include_router(trade.router)
api_router.include_router(creator.router)
api_router.include_router(operator.router)
api_router.include_router(admin.router)
api_router.include_router(admin_community.router)
api_router.include_router(admin_social.router)
api_router.include_router(site.router)
api_router.include_router(community.router)
api_router.include_router(social.router)
