"""
Storage Service module.
Handles local storage of uploaded resume files, temporary workspace management, and file validation.
"""

import os
import shutil
import tempfile
from pathlib import Path
from typing import Union, Tuple, Optional, Dict, Any
from loguru import logger

from parser_core.utils import InvalidDocumentError, read_file_bytes


class StorageService:
    """
    Manages physical file uploads, temporary file creation, and cleanup tasks.
    """

    def __init__(self, base_storage_dir: Optional[str] = None):
        self.base_dir = Path(base_storage_dir or os.getenv("STORAGE_PATH", "./uploads"))
        self.base_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"StorageService initialized with target storage directory: {self.base_dir.resolve()}")

    def save_upload(self, file_source: Union[str, Path, bytes], file_name: Optional[str] = None) -> Path:
        """
        Saves uploaded file content to storage directory.
        """
        content, resolved_name = read_file_bytes(file_source)
        target_name = file_name or resolved_name or "uploaded_document.pdf"
        
        target_path = self.base_dir / target_name
        try:
            with open(target_path, "wb") as f:
                f.write(content)
            logger.info(f"Successfully saved uploaded resume to {target_path}")
            return target_path
        except Exception as e:
            logger.error(f"Failed saving upload file '{target_name}': {str(e)}")
            raise InvalidDocumentError(f"Could not save uploaded document: {str(e)}")

    def save_text(self, content: str, file_name: str) -> Path:
        """
        Saves text content (e.g., raw text or markdown) to storage directory.
        """
        target_path = self.base_dir / file_name
        try:
            with open(target_path, "w", encoding="utf-8") as f:
                f.write(content)
            logger.info(f"Successfully saved text file to {target_path}")
            return target_path
        except Exception as e:
            logger.error(f"Failed saving text file '{file_name}': {str(e)}")
            raise InvalidDocumentError(f"Could not save text file: {str(e)}")

    def save_json(self, data: Dict[str, Any], file_name: str) -> Path:
        """
        Saves dictionary / candidate JSON data to storage directory.
        """
        import json
        target_path = self.base_dir / file_name
        try:
            with open(target_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Successfully saved JSON file to {target_path}")
            return target_path
        except Exception as e:
            logger.error(f"Failed saving JSON file '{file_name}': {str(e)}")
            raise InvalidDocumentError(f"Could not save JSON file: {str(e)}")

    def create_temp_file(self, content: bytes, suffix: str) -> Path:
        """
        Creates a temporary file with given binary content and suffix.
        """
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
        temp_file.write(content)
        temp_file.close()
        return Path(temp_file.name)

    def cleanup_file(self, file_path: Union[str, Path]) -> bool:
        """
        Deletes a file from storage if it exists.
        """
        path = Path(file_path)
        if path.exists():
            try:
                path.unlink()
                logger.info(f"Cleaned up temporary file {path}")
                return True
            except Exception as e:
                logger.warning(f"Could not delete temporary file {path}: {str(e)}")
        return False
