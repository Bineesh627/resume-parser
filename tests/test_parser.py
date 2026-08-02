"""
Unit tests for DoclingParser and exception handling.
"""

import pytest
from parser_core.parser import DoclingParser
from parser_core.utils import (
    UnsupportedFormatError,
    InvalidDocumentError,
    PasswordProtectedError,
)


def test_parser_txt_file(tmp_path):
    txt_file = tmp_path / "resume.txt"
    txt_file.write_text("John Doe\nSoftware Engineer\nEmail: john@example.com")

    parser = DoclingParser()
    result = parser.parse(txt_file)

    assert result["file_name"] == "resume.txt"
    assert result["file_extension"] == ".txt"
    assert "John Doe" in result["text"]


def test_parser_unsupported_extension():
    parser = DoclingParser()
    with pytest.raises(UnsupportedFormatError):
        parser.parse(b"dummy bytes content", file_name="resume.xyz")


def test_parser_empty_file(tmp_path):
    empty_file = tmp_path / "empty.txt"
    empty_file.write_bytes(b"")

    parser = DoclingParser()
    with pytest.raises(InvalidDocumentError):
        parser.parse(empty_file)


def test_parser_pdf_password_detection():
    encrypted_pdf_bytes = b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Encrypt 2 0 R >>\nendobj"
    parser = DoclingParser()
    with pytest.raises(PasswordProtectedError):
        parser.parse(encrypted_pdf_bytes, file_name="secret.pdf")
