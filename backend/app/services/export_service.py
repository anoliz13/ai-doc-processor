import csv
import json
import io
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from app.core.logging import get_logger

logger = get_logger()


class ExportService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def export_to_csv(self, document_ids: Optional[list[str]] = None,
                            start_date: Optional[str] = None,
                            end_date: Optional[str] = None,
                            status: Optional[str] = None) -> str:
        results = await self._query_results(document_ids, start_date, end_date, status)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["ID", "Filename", "Type", "Status", "Page Count", "Prompt", "Processed Text", "Provider", "Tokens Used", "Created At"])

        for row in results:
            writer.writerow([
                str(row["id"]),
                row["filename"],
                row["content_type"],
                row["status"],
                row["page_count"],
                row["prompt_template"],
                row["processed_text"][:1000] if row["processed_text"] else "",
                row.get("provider", ""),
                row.get("tokens_used", ""),
                row["created_at"].isoformat() if row["created_at"] else "",
            ])

        return output.getvalue()

    async def export_to_json(self, document_ids: Optional[list[str]] = None,
                             start_date: Optional[str] = None,
                             end_date: Optional[str] = None,
                             status: Optional[str] = None) -> str:
        results = await self._query_results(document_ids, start_date, end_date, status)
        return json.dumps(results, default=str, indent=2, ensure_ascii=False)

    async def _query_results(self, document_ids, start_date, end_date, status):
        query = text("""
            SELECT
                d.id, d.filename, d.original_filename, d.content_type,
                d.status, d.page_count, d.extracted_text,
                pr.prompt_template, pr.processed_text, pr.provider,
                pr.tokens_used, d.created_at
            FROM documents d
            LEFT JOIN processing_results pr ON pr.document_id = d.id
            WHERE 1=1
        """)
        params = {}

        if document_ids:
            placeholders = [f":id_{i}" for i in range(len(document_ids))]
            query = text(query.text + f" AND d.id IN ({','.join(placeholders)})")
            for i, doc_id in enumerate(document_ids):
                params[f"id_{i}"] = doc_id

        if start_date:
            query = text(query.text + " AND d.created_at >= :start_date")
            params["start_date"] = start_date

        if end_date:
            query = text(query.text + " AND d.created_at <= :end_date")
            params["end_date"] = end_date

        if status:
            query = text(query.text + " AND d.status = :status")
            params["status"] = status

        query = text(query.text + " ORDER BY d.created_at DESC")

        result = await self.db.execute(query, params)
        rows = result.mappings().all()
        return [dict(row) for row in rows]
