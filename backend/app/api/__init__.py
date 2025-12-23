from fastapi import APIRouter
from app.api.endpoints import properties, leads, deals, lists, analytics, imports

api_router = APIRouter()

api_router.include_router(properties.router, prefix="/properties", tags=["properties"])
api_router.include_router(leads.router, prefix="/leads", tags=["leads"])
api_router.include_router(deals.router, prefix="/deals", tags=["deals"])
api_router.include_router(lists.router, prefix="/lists", tags=["lists"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(imports.router, prefix="/import", tags=["import"])
