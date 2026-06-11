import os
import uuid
import time
import aiofiles
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete

from app.core.database import get_db
from app.core.config import get_settings
from app.core.logging import get_logger
from app.models.document import Document, DocumentStatus
from app.services.extractor import DocumentExtractor
from app.schemas.document import DocumentResponse, DocumentListResponse, UploadResponse, ExtractResponse

router = APIRouter()
settings = get_settings()
logger = get_logger()


@router.post("/upload", response_model=UploadResponse, status_code=201)
async def upload_document(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}. Allowed: {', '.join(settings.allowed_extensions)}")

    content = await file.read()
    if len(content) > settings.max_upload_size_mb * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"File exceeds {settings.max_upload_size_mb}MB limit")

    os.makedirs(settings.upload_dir, exist_ok=True)
    unique_name = f"{uuid.uuid4()}{ext}"
    file_path = os.path.join(settings.upload_dir, unique_name)

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    document = Document(
        filename=unique_name,
        original_filename=file.filename,
        file_path=file_path,
        file_size=len(content),
        mime_type=file.content_type or "application/octet-stream",
        content_type=ext.lstrip("."),
        status=DocumentStatus.PENDING,
    )
    db.add(document)
    await db.commit()
    await db.refresh(document)

    logger.info(f"Uploaded document: {file.filename} ({len(content)} bytes)")

    return UploadResponse(
        id=str(document.id),
        filename=file.filename,
        status=document.status.value,
    )


@router.post("/upload/batch", response_model=list[UploadResponse], status_code=201)
async def upload_multiple(files: list[UploadFile] = File(...), db: AsyncSession = Depends(get_db)):
    if len(files) > 20:
        raise HTTPException(status_code=400, detail="Maximum 20 files per batch")

    results = []
    for file in files:
        try:
            result = await upload_document(file, db)
            results.append(result)
        except HTTPException as e:
            results.append(UploadResponse(
                id="",
                filename=file.filename,
                status="failed",
                message=e.detail,
            ))

    return results


@router.post("/{document_id}/extract", response_model=ExtractResponse)
async def extract_text(document_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        extracted = await DocumentExtractor.extract(document.file_path, document.content_type)

        document.extracted_text = extracted["text"]
        document.page_count = extracted["page_count"]
        document.processing_time_ms = extracted["processing_time_ms"]
        document.status = DocumentStatus.COMPLETED
        await db.commit()

        return ExtractResponse(
            id=str(document.id),
            filename=document.original_filename,
            extracted_text=extracted["text"],
            page_count=extracted["page_count"],
            processing_time_ms=extracted["processing_time_ms"],
        )

    except Exception as e:
        document.status = DocumentStatus.FAILED
        document.error_message = str(e)
        await db.commit()
        logger.error(f"Extraction failed for document {document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Text extraction failed: {str(e)}")


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: str = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
):
    query = select(Document)
    if status_filter:
        query = query.where(Document.status == status_filter)
    query = query.order_by(Document.created_at.desc())

    total_result = await db.execute(select(func.count()).select_from(query.subquery()))
    total = total_result.scalar() or 0

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    documents = result.scalars().all()

    return DocumentListResponse(
        items=[DocumentResponse.model_validate(d) for d in documents],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, (total + page_size - 1) // page_size),
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentResponse.model_validate(document)


@router.delete("/{document_id}", status_code=204)
async def delete_document(document_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if os.path.exists(document.file_path):
        os.remove(document.file_path)

    await db.execute(delete(Document).where(Document.id == document_id))
    await db.commit()
    logger.info(f"Deleted document: {document.original_filename}")
