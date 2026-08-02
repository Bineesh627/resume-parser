"""
Configuration options for Docling document parsing.
"""

import os
from typing import Set
from pydantic import BaseModel, Field


class DoclingConfig(BaseModel):
    """
    Configuration model for Docling parsing behavior.
    """
    supported_extensions: Set[str] = Field(
        default={".pdf", ".docx", ".doc", ".txt", ".png", ".jpg", ".jpeg", ".tiff", ".bmp"},
        description="Set of supported file extensions"
    )
    max_file_size_mb: float = Field(
        default=25.0,
        description="Maximum allowed file size in Megabytes"
    )
    enable_ocr: bool = Field(
        default=True,
        description="Enable OCR processing for scanned images and PDF pages"
    )
    ocr_language: str = Field(
        default="eng",
        description="Language code for OCR processing"
    )
    timeout_seconds: int = Field(
        default=120,
        description="Maximum timeout in seconds for document processing"
    )
    max_pages: int = Field(
        default=30,
        description="Maximum page count allowed for single resume"
    )

    @classmethod
    def from_env(cls) -> "DoclingConfig":
        """
        Load configuration from environment variables.
        """
        return cls(
            max_file_size_mb=float(os.getenv("DOCLING_MAX_FILE_SIZE_MB", "25.0")),
            enable_ocr=os.getenv("DOCLING_ENABLE_OCR", "true").lower() in ("true", "1", "yes"),
            ocr_language=os.getenv("DOCLING_OCR_LANGUAGE", "eng"),
            timeout_seconds=int(os.getenv("DOCLING_TIMEOUT_SECONDS", "120")),
            max_pages=int(os.getenv("DOCLING_MAX_PAGES", "30")),
        )
