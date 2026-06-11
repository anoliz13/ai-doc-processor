from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.security import generate_api_key, hash_api_key
from app.core.logging import get_logger
from app.models.processing import APIKey

router = APIRouter()
logger = get_logger()


class APIKeyCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class APIKeyCreateResponse(BaseModel):
    api_key: str
    name: str
    message: str = "Save this API key - it won't be shown again."


class APIKeyListResponse(BaseModel):
    id: str
    name: str
    key_prefix: str
    is_active: bool
    created_at: str


@router.post("/keys", response_model=APIKeyCreateResponse, status_code=201)
async def create_api_key(request: APIKeyCreateRequest, db: AsyncSession = Depends(get_db)):
    raw_key = generate_api_key()
    key_hash = hash_api_key(raw_key)
    key_prefix = raw_key[:10]

    api_key = APIKey(
        key_prefix=key_prefix,
        key_hash=key_hash,
        name=request.name,
    )
    db.add(api_key)
    await db.commit()

    logger.info(f"Created API key: {key_prefix} ({request.name})")

    return APIKeyCreateResponse(
        api_key=raw_key,
        name=request.name,
    )


@router.get("/keys", response_model=list[APIKeyListResponse])
async def list_api_keys(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(APIKey).order_by(APIKey.created_at.desc()))
    keys = result.scalars().all()

    return [
        APIKeyListResponse(
            id=str(k.id),
            name=k.name,
            key_prefix=k.key_prefix,
            is_active=k.is_active,
            created_at=k.created_at.isoformat() if k.created_at else "",
        )
        for k in keys
    ]


@router.delete("/keys/{key_id}", status_code=204)
async def delete_api_key(key_id: str, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(APIKey).where(APIKey.id == key_id))
    api_key = result.scalar_one_or_none()

    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")

    await db.delete(api_key)
    await db.commit()
    logger.info(f"Deleted API key: {api_key.key_prefix}")
