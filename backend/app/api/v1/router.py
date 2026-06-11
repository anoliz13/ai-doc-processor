from fastapi import APIRouter
from app.api.v1.endpoints import documents, processing, search, export, auth

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(documents.router, prefix="/documents", tags=["Documents"])
api_router.include_router(processing.router, prefix="/processing", tags=["Processing"])
api_router.include_router(search.router, prefix="/search", tags=["Search"])
api_router.include_router(export.router, prefix="/export", tags=["Export"])
