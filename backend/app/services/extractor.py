import os
import time
import tempfile
from pathlib import Path
from typing import Optional

from app.core.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger()


class DocumentExtractor:
    SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}

    @classmethod
    def validate_extension(cls, filename: str) -> bool:
        ext = Path(filename).suffix.lower()
        return ext in cls.SUPPORTED_EXTENSIONS

    @classmethod
    async def extract(cls, file_path: str, content_type: str) -> dict:
        start_time = time.time()
        ext = Path(file_path).suffix.lower()

        try:
            if ext == ".pdf":
                text, page_count = cls._extract_pdf(file_path)
            elif ext == ".docx":
                text, page_count = cls._extract_docx(file_path)
            elif ext == ".txt":
                text, page_count = cls._extract_txt(file_path)
            else:
                raise ValueError(f"Unsupported file type: {ext}")

            processing_time = int((time.time() - start_time) * 1000)
            logger.info(f"Extracted text from {file_path}: {len(text)} chars, {page_count} pages, {processing_time}ms")

            return {
                "text": text,
                "page_count": page_count,
                "processing_time_ms": processing_time,
            }

        except Exception as e:
            logger.error(f"Extraction failed for {file_path}: {str(e)}")
            raise

    @staticmethod
    def _extract_pdf(file_path: str) -> tuple[str, int]:
        import fitz
        doc = fitz.open(file_path)
        text_parts = []
        for page_num, page in enumerate(doc, 1):
            page_text = page.get_text()
            if page_text.strip():
                text_parts.append(f"--- Page {page_num} ---\n{page_text}")
        doc.close()
        return "\n\n".join(text_parts), len(doc)

    @staticmethod
    def _extract_docx(file_path: str) -> tuple[str, int]:
        from docx import Document
        doc = Document(file_path)
        text_parts = [p.text for p in doc.paragraphs if p.text.strip()]
        text = "\n".join(text_parts)
        page_count = len(doc.sections)
        return text, max(page_count, 1)

    @staticmethod
    def _extract_txt(file_path: str) -> tuple[str, int]:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        page_count = max(1, len(text) // 3000 + 1)
        return text, page_count
