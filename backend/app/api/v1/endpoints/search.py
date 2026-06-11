from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, func, and_
from datetime import datetime

from app.core.database import get_db
from app.models.document import Document, DocumentStatus
from app.models.processing import ProcessingResult
from app.schemas.processing import SearchRequest, SearchResponse, SearchResult

router = APIRouter()


@router.get("", response_model=SearchResponse)
async def search_documents(
    query: str = Query("", description="Search text"),
    start_date: str = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(None, description="End date (YYYY-MM-DD)"),
    status: str = Query(None, description="Filter by status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    base_query = (
        select(Document)
        .outerjoin(ProcessingResult, ProcessingResult.document_id == Document.id)
        .distinct()
    )

    conditions = []
    if query:
        search_pattern = f"%{query}%"
        conditions.append(
            or_(
                Document.original_filename.ilike(search_pattern),
                Document.extracted_text.ilike(search_pattern),
                ProcessingResult.processed_text.ilike(search_pattern),
                ProcessingResult.prompt_template.ilike(search_pattern),
            )
        )

    if start_date:
        try:
            dt_start = datetime.strptime(start_date, "%Y-%m-%d")
            conditions.append(Document.created_at >= dt_start)
        except ValueError:
            pass

    if end_date:
        try:
            dt_end = datetime.strptime(end_date, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            conditions.append(Document.created_at <= dt_end)
        except ValueError:
            pass

    if status:
        conditions.append(Document.status == status)

    if conditions:
        base_query = base_query.where(and_(*conditions))

    base_query = base_query.order_by(Document.created_at.desc())

    total_result = await db.execute(select(func.count()).select_from(base_query.subquery()))
    total = total_result.scalar() or 0

    base_query = base_query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(base_query)
    documents = result.scalars().all()

    items = []
    for doc in documents:
        items.append(SearchResult(
            id=str(doc.id),
            filename=doc.filename,
            original_filename=doc.original_filename,
            content_type=doc.content_type,
            status=doc.status.value if hasattr(doc.status, 'value') else str(doc.status),
            extracted_text=doc.extracted_text[:500] if doc.extracted_text else None,
            created_at=doc.created_at,
        ))

    return SearchResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, (total + page_size - 1) // page_size),
    )
