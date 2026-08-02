"""
Utility functions and custom exception classes for Docling resume parser.
"""

import os
import sys
import logging
from pathlib import Path
from typing import Union, Tuple

try:
    from loguru import logger
except ImportError:
    logger = logging.getLogger("resume-parser")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(name)s - %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)


class ResumeParserException(Exception):
    """Base exception for resume parser errors."""
    def __init__(self, message: str, code: str = "INTERNAL_ERROR"):
        super().__init__(message)
        self.message = message
        self.code = code


class InvalidDocumentError(ResumeParserException):
    """Raised when a document is empty or invalid."""
    def __init__(self, message: str = "Invalid or empty document provided."):
        super().__init__(message, code="INVALID_DOCUMENT")


class PasswordProtectedError(ResumeParserException):
    """Raised when a document is encrypted or password-protected."""
    def __init__(self, message: str = "Document is password protected or encrypted."):
        super().__init__(message, code="PASSWORD_PROTECTED")


class CorruptedFileError(ResumeParserException):
    """Raised when a document binary format is corrupted."""
    def __init__(self, message: str = "Document file is corrupted or unreadable."):
        super().__init__(message, code="CORRUPTED_FILE")


class UnsupportedFormatError(ResumeParserException):
    """Raised when an unsupported file format is encountered."""
    def __init__(self, message: str = "Unsupported file extension or format."):
        super().__init__(message, code="UNSUPPORTED_FORMAT")


def validate_file_extension(file_name_or_path: Union[str, Path], allowed_extensions: set) -> str:
    """
    Validates and returns normalized lowercase extension.
    """
    ext = Path(file_name_or_path).suffix.lower()
    if not ext or ext not in allowed_extensions:
        logger.warning(f"File extension '{ext}' is unsupported.")
        raise UnsupportedFormatError(f"File format '{ext}' is not supported. Allowed formats: {sorted(list(allowed_extensions))}")
    return ext


def read_file_bytes(source: Union[str, Path, bytes]) -> Tuple[bytes, str]:
    """
    Reads source input and returns (bytes_content, extension_or_filename).
    """
    if isinstance(source, bytes):
        if len(source) == 0:
            raise InvalidDocumentError("Provided byte payload is empty.")
        return source, "document.pdf"
    
    path = Path(source)
    if not path.exists():
        raise InvalidDocumentError(f"File path does not exist: {path}")
    
    if path.stat().st_size == 0:
        raise InvalidDocumentError(f"File is empty: {path}")
    
    try:
        with open(path, "rb") as f:
            content = f.read()
        return content, path.name
    except Exception as e:
        logger.error(f"Failed to read file at {path}: {str(e)}")
        raise CorruptedFileError(f"Failed to read file content: {str(e)}")


def is_pdf_password_protected(content: bytes) -> bool:
    """
    Inspects raw PDF bytes to detect encryption flags.
    """
    if not content.startswith(b"%PDF"):
        return False
    
    if b"/Encrypt" in content:
        return True
    return False
