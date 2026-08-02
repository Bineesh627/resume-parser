"""
Unit tests for DoclingConverter output conversions.
"""

from parser_core.converter import DoclingConverter


def test_converter_markdown():
    parsed_output = {
        "file_name": "test.txt",
        "markdown": "# John Doe\n\nSoftware Engineer",
        "text": "John Doe Software Engineer"
    }
    md = DoclingConverter.to_markdown(parsed_output)
    assert "# John Doe" in md


def test_converter_plain_text():
    parsed_output = {
        "file_name": "test.txt",
        "text": "Line 1\n\nLine 2"
    }
    txt = DoclingConverter.to_plain_text(parsed_output)
    assert txt == "Line 1\nLine 2"


def test_converter_json():
    parsed_output = {
        "file_name": "test.pdf",
        "file_extension": ".pdf",
        "pages_count": 2,
        "text": "Resume content",
        "markdown": "# Resume content",
        "tables": []
    }
    json_data = DoclingConverter.to_json(parsed_output)
    assert json_data["metadata"]["file_name"] == "test.pdf"
    assert json_data["content"]["plain_text"] == "Resume content"
