"""
Integration tests for service.py module functions and Flask REST endpoints.
"""

import json
import io
import pytest
from service import (
    parse_resume,
    extract_resume,
    resume_to_markdown,
    resume_to_json,
    generate_summary,
    validate_resume,
    app,
)


def test_service_functions(tmp_path, sample_resume_text):
    resume_file = tmp_path / "resume.txt"
    resume_file.write_text(sample_resume_text)

    # 1. parse_resume
    parsed = parse_resume(resume_file)
    assert parsed["file_name"] == "resume.txt"

    # 2. extract_resume
    result = extract_resume(resume_file)
    assert result["success"] is True
    candidate_data = result["data"]["candidate"]
    assert candidate_data["name"] == "Jane Doe"
    assert candidate_data["email"] == "jane.doe@example.com"
    assert "markdown" in result["data"]

    # 3. resume_to_markdown
    md = resume_to_markdown(result["data"])
    assert "Jane Doe" in md

    # 4. validate_resume
    val_res = validate_resume(candidate_data)
    assert val_res["is_valid"] is True


def test_flask_api_endpoints(sample_resume_text):
    client = app.test_client()

    # Health check
    res = client.get("/health")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert data["mode"] == "docling_only"

    # Extract endpoint
    res = client.post(
        "/api/v1/extract",
        data={"file": (io.BytesIO(sample_resume_text.encode("utf-8")), "resume.txt")},
        content_type="multipart/form-data"
    )
    assert res.status_code == 200
    resp_data = res.get_json()
    assert resp_data["success"] is True
    assert resp_data["data"]["candidate"]["name"] == "Jane Doe"
    assert "markdown" in resp_data["data"]
