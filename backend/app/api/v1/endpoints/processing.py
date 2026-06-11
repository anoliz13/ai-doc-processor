from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.logging import get_logger
from app.core.config import get_settings
from app.models.document import Document, DocumentStatus
from app.models.processing import ProcessingResult
from app.services.ai_processor import AIProcessor
from app.schemas.processing import ProcessRequest, ProcessResponse, BatchProcessRequest, BatchProcessResponse
from app.tasks.document_tasks import process_document_batch

router = APIRouter()
settings = get_settings()
logger = get_logger()


@router.post("/process", response_model=ProcessResponse)
async def process_document(request: ProcessRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == request.document_id))
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    if not document.extracted_text:
        raise HTTPException(status_code=400, detail="Document text not extracted yet. Call /extract first.")

    provider = request.provider or settings.ai_provider
    model = request.model or settings.ai_model

    processor = AIProcessor(provider=provider, model=model)

    try:
        ai_result = await processor.process(document.extracted_text, request.prompt)

        processing_result = ProcessingResult(
            document_id=document.id,
            prompt_template=request.prompt,
            processed_text=ai_result["processed_text"],
            provider=ai_result["provider"],
            model=ai_result["model"],
            tokens_used=ai_result.get("tokens_used"),
            processing_time_ms=ai_result.get("processing_time_ms"),
            success=True,
        )
        db.add(processing_result)
        await db.commit()
        await db.refresh(processing_result)

        return ProcessResponse(
            id=str(processing_result.id),
            document_id=str(processing_result.document_id),
            prompt_template=processing_result.prompt_template,
            processed_text=processing_result.processed_text,
            provider=processing_result.provider,
            model=processing_result.model,
            tokens_used=processing_result.tokens_used,
            processing_time_ms=processing_result.processing_time_ms,
            created_at=processing_result.created_at,
        )

    except Exception as e:
        logger.error(f"Processing failed for document {request.document_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"AI processing failed: {str(e)}")


@router.post("/batch", response_model=BatchProcessResponse)
async def batch_process(request: BatchProcessRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document).where(Document.id.in_(request.document_ids))
    )
    documents = result.scalars().all()

    if not documents:
        raise HTTPException(status_code=404, detail="No valid documents found")

    valid_ids = [str(d.id) for d in documents if d.extracted_text]
    if not valid_ids:
        raise HTTPException(status_code=400, detail="None of the documents have extracted text")

    task = process_document_batch.delay(
        document_ids=valid_ids,
        prompt=request.prompt,
        provider=request.provider or settings.ai_provider,
        model=request.model or settings.ai_model,
    )

    logger.info(f"Batch processing queued: {len(valid_ids)} docs, task_id={task.id}")

    return BatchProcessResponse(
        task_id=task.id,
        total_documents=len(valid_ids),
        message=f"Processing {len(valid_ids)} documents",
    )


@router.get("/results/{document_id}", response_model=list[ProcessResponse])
async def get_processing_results(document_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ProcessingResult)
        .where(ProcessingResult.document_id == document_id)
        .order_by(ProcessingResult.created_at.desc())
    )
    results = result.scalars().all()

    return [
        ProcessResponse(
            id=str(r.id),
            document_id=str(r.document_id),
            prompt_template=r.prompt_template,
            processed_text=r.processed_text or "",
            provider=r.provider,
            model=r.model,
            tokens_used=r.tokens_used,
            processing_time_ms=r.processing_time_ms,
            created_at=r.created_at,
        )
        for r in results
    ]


@router.get("/task/{task_id}")
async def get_task_status(task_id: str):
    from celery.result import AsyncResult
    from app.tasks.celery_app import celery_app

    task = AsyncResult(task_id, app=celery_app)
    return {
        "task_id": task_id,
        "status": task.status,
        "result": task.result if task.ready() else None,
    }
