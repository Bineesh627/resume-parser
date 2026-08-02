"""
Docling Document Parser module.
Responsible for loading PDF, DOCX, TXT, and Image resumes and running Docling conversion.
"""

import tempfile
from pathlib import Path
from typing import Union, Dict, Any, Optional
from loguru import logger

from .config import DoclingConfig
from .utils import (
    validate_file_extension,
    read_file_bytes,
    is_pdf_password_protected,
    InvalidDocumentError,
    PasswordProtectedError,
    CorruptedFileError,
    UnsupportedFormatError,
)

# Attempt docling import with fallback handling for standard environments
HAS_DOCLING = False
try:
    from docling.document_converter import DocumentConverter, PdfFormatOption
    from docling.datamodel.base_models import InputFormat
    HAS_DOCLING = True
except ImportError:
    logger.warning("Docling SDK not found or failed to load. Operating in standard parser fallback mode.")


class DoclingParser:
    """
    Parser service utilizing Docling for converting heterogeneous document types (PDF, DOCX, Images, TXT)
    into structured document object representations.
    """

    def __init__(self, config: Optional[DoclingConfig] = None):
        self.config = config or DoclingConfig.from_env()
        self.converter = None
        if HAS_DOCLING:
            try:
                self.converter = DocumentConverter()
                logger.info("Docling DocumentConverter initialized successfully.")
            except Exception as e:
                logger.warning(f"Could not initialize Docling DocumentConverter instance: {e}")

    def parse(
        self,
        file_source: Union[str, Path, bytes],
        file_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Parses document source and returns standardized raw parsing result dict.

        :param file_source: Path to file, file string path, or raw bytes content.
        :param file_name: Optional file name if file_source is bytes.
        :return: Standardized raw parsed dict containing extracted text, tables, pages, and metadata.
        """
        logger.info("Starting document parsing execution.")
        
        # 1. Resolve content bytes and file extension
        content, resolved_name = read_file_bytes(file_source)
        target_name = file_name or resolved_name
        ext = validate_file_extension(target_name, self.config.supported_extensions)

        # 2. Check for PDF password protection
        if ext == ".pdf" and is_pdf_password_protected(content):
            logger.error(f"Failed parsing: File '{target_name}' is password protected.")
            raise PasswordProtectedError(f"PDF document '{target_name}' is password-protected or encrypted.")

        # 3. Check for file size limits
        size_mb = len(content) / (1024 * 1024)
        if size_mb > self.config.max_file_size_mb:
            raise InvalidDocumentError(
                f"File size ({size_mb:.2f} MB) exceeds maximum limit of {self.config.max_file_size_mb} MB."
            )

        # 4. Parse document using Docling if available, or robust native parser fallback
        parsed_result = self._execute_parse(content, target_name, ext)
        
        logger.info(f"Successfully parsed document '{target_name}' ({len(parsed_result.get('text', ''))} characters).")
        return parsed_result

    def _execute_parse(self, content: bytes, file_name: str, ext: str) -> Dict[str, Any]:
        """
        Executes Docling or fallback parsing strategy on document bytes.
        """
        # Save temporary file for converter execution
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as temp_file:
            temp_file.write(content)
            temp_path = Path(temp_file.name)

        try:
            if self.converter and HAS_DOCLING:
                try:
                    result = self.converter.convert(temp_path)
                    doc = result.document
                    markdown_content = doc.export_to_markdown() if hasattr(doc, "export_to_markdown") else ""
                    text_content = doc.export_to_text() if hasattr(doc, "export_to_text") else markdown_content

                    return {
                        "file_name": file_name,
                        "file_extension": ext,
                        "text": text_content,
                        "markdown": markdown_content,
                        "pages_count": getattr(doc, "num_pages", 1),
                        "tables": [t.export_to_dataframe().to_dict() for t in getattr(doc, "tables", []) if hasattr(t, "export_to_dataframe")],
                        "raw_doc": doc,
                        "parser_used": "docling"
                    }
                except Exception as docling_err:
                    logger.warning(f"Docling conversion encountered error: {docling_err}. Falling back to standard extractor.")

            # Fallback text extraction for TXT, DOCX, PDF, and text streams
            extracted_text = self._fallback_extract_text(temp_path, content, ext)
            return {
                "file_name": file_name,
                "file_extension": ext,
                "text": extracted_text,
                "markdown": extracted_text,
                "pages_count": 1,
                "tables": [],
                "raw_doc": None,
                "parser_used": "fallback"
            }

        except ResumeParserException:
            raise
        except Exception as e:
            logger.error(f"Unexpected parsing error for file '{file_name}': {str(e)}")
            raise CorruptedFileError(f"Failed to parse document '{file_name}': {str(e)}")
        finally:
            if temp_path.exists():
                try:
                    temp_path.unlink()
                except Exception:
                    pass

    def _fallback_extract_text(self, file_path: Path, content: bytes, ext: str) -> str:
        """
        Fallback parser for environment compatibility when docling native binaries are absent.
        """
        if ext == ".txt":
            try:
                return content.decode("utf-8")
            except UnicodeDecodeError:
                return content.decode("latin-1", errors="ignore")
        
        elif ext in (".png", ".jpg", ".jpeg", ".tiff", ".bmp"):
            # Image plain text fallback / OCR message
            return f"[Image Resume: {file_path.name}]"
        
        elif ext == ".docx":
            try:
                import docx
                doc = docx.Document(file_path)
                full_text = [p.text for p in doc.paragraphs if p.text]
                for table in doc.tables:
                    for row in table.rows:
                        full_text.append(" | ".join([cell.text.strip() for cell in row.cells if cell.text.strip()]))
                return "\n".join(full_text)
            except Exception as e:
                logger.warning(f"python-docx fallback failed: {e}")
                # String extract fallback from xml
                return content.decode("utf-8", errors="ignore")

        elif ext == ".pdf":
            try:
                import pypdf
                reader = pypdf.PdfReader(file_path)
                text_pages = [page.extract_text() or "" for page in reader.pages]
                return "\n".join(text_pages)
            except Exception as e:
                logger.warning(f"pypdf fallback failed: {e}")
                # Text extraction fallback
                text_matches = [line for line in content.decode("latin-1", errors="ignore").splitlines() if any(c.isalnum() for c in line)]
                return "\n".join(text_matches[:500])
        
        return content.decode("utf-8", errors="ignore")
