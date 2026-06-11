import asyncio
import time
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.tasks.celery_app import celery_app
from app.core.database import async_session_factory
from app.core.logging import get_logger
from app.core.config import get_settings
from app.models.document import Document, DocumentStatus
from app.models.processing import ProcessingResult
from app.services.ai_processor import AIProcessor

logger = get_logger()


@celery_app.task(bind=True, max_retries=3)
def process_document_batch(self, document_ids: list[str], prompt: str, provider: str, model: str):
    return _run_async(self, document_ids, prompt, provider, model)


def _run_async(task, document_ids, prompt, provider, model):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(
            _process_batch(task, document_ids, prompt, provider, model)
        )
    finally:
        loop.close()


async def _process_batch(task, document_ids: list[str], prompt: str, provider: str, model: str):
    settings = get_settings()
    results = []
    total_start = time.time()

    async with async_session_factory() as db:
        for idx, doc_id in enumerate(document_ids):
            try:
                start_time = time.time()
                task.update_state(
                    state="PROCESSING",
                    meta={"current": idx + 1, "total": len(document_ids), "document_id": doc_id},
                )

                from sqlalchemy import select
                result = await db.execute(select(Document).where(Document.id == doc_id))
                document = result.scalar_one_or_none()

                if not document or not document.extracted_text:
                    results.append({"document_id": doc_id, "status": "skipped", "error": "No text extracted"})
                    continue

                processor = AIProcessor(provider=provider, model=model)
                ai_result = await processor.process(document.extracted_text, prompt)

                processing_result = ProcessingResult(
                    document_id=document.id,
                    prompt_template=prompt,
                    processed_text=ai_result["processed_text"],
                    provider=ai_result["provider"],
                    model=ai_result["model"],
                    tokens_used=ai_result.get("tokens_used"),
                    processing_time_ms=ai_result.get("processing_time_ms"),
                    success=True,
                )
                db.add(processing_result)

                elapsed = int((time.time() - start_time) * 1000)
                results.append({
                    "document_id": doc_id,
                    "filename": document.original_filename,
                    "status": "completed",
                    "processing_time_ms": elapsed,
                })

                logger.info(f"Batch doc {idx + 1}/{len(document_ids)}: {document.original_filename} - OK ({elapsed}ms)")

            except Exception as e:
                logger.error(f"Batch processing failed for {doc_id}: {str(e)}")
                results.append({"document_id": doc_id, "status": "failed", "error": str(e)})
                if hasattr(task, 'retry'):
                    try:
                        raise task.retry(exc=e, countdown=60)
                    except Exception:
                        pass

        await db.commit()

    total_time = int((time.time() - total_start) * 1000)
    logger.info(f"Batch complete: {sum(1 for r in results if r['status'] == 'completed')}/{len(document_ids)} docs, {total_time}ms")

    return {
        "results": results,
        "total": len(document_ids),
        "completed": sum(1 for r in results if r['status'] == 'completed'),
        "failed": sum(1 for r in results if r['status'] == 'failed'),
        "total_time_ms": total_time,
    }
