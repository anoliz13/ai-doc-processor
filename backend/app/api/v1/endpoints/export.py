from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.core.database import get_db
from app.core.logging import get_logger
from app.services.export_service import ExportService
from app.schemas.processing import ExportRequest

router = APIRouter()
logger = get_logger()


@router.post("")
async def export_data(request: ExportRequest, db: AsyncSession = Depends(get_db)):
    export_service = ExportService(db)

    try:
        if request.format == "csv":
            content = await export_service.export_to_csv(
                document_ids=request.document_ids,
                start_date=request.start_date,
                end_date=request.end_date,
                status=request.status,
            )
            media_type = "text/csv"
            filename = f"export_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.csv"

        elif request.format == "json":
            content = await export_service.export_to_json(
                document_ids=request.document_ids,
                start_date=request.start_date,
                end_date=request.end_date,
                status=request.status,
            )
            media_type = "application/json"
            filename = f"export_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json"

        else:
            raise HTTPException(status_code=400, detail="Unsupported export format")

        logger.info(f"Export completed: {request.format}, {len(content)} bytes")

        return Response(
            content=content,
            media_type=media_type,
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )

    except Exception as e:
        logger.error(f"Export failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Export failed: {str(e)}")
