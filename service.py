"""
Main entry point for Docling Resume Parser microservice (resume-parser).
Exposes public library functions for internal Python module calls and a Flask REST API for HTTP microservice requests.
"""

import sys
from pathlib import Path
from typing import Union, Dict, Any, Optional, List
from flask import Flask, request, jsonify
from loguru import logger

# Add root package directory to sys.path for direct module execution
SERVICE_DIR = Path(__file__).resolve().parent
if str(SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(SERVICE_DIR))

from parser_core.parser import DoclingParser
from parser_core.converter import DoclingConverter
from parser_core.extractor import ResumeExtractor
from parser_core.normalizer import ResumeNormalizer
from parser_core.validator import ResumeValidator
from parser_core.markdown import ResumeMarkdownGenerator
from parser_core.utils import ResumeParserException
from services.resume_service import ResumeService

# Configure Loguru logger
logger.remove()
logger.add(sys.stdout, format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>", level="INFO")

# Singleton Service Instances
_resume_service = ResumeService()
_docling_parser = DoclingParser()
_docling_converter = DoclingConverter()
_extractor = ResumeExtractor()
_normalizer = ResumeNormalizer()
_validator = ResumeValidator()


# ---------------------------------------------------------------------------
# REUSABLE LIBRARY FUNCTIONS (Python SDK / Module Interface)
# ---------------------------------------------------------------------------

def parse_resume(file_source: Union[str, Path, bytes], file_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Loads document (PDF, DOCX, TXT, Image), runs Docling parsing, and returns raw output structure.
    """
    logger.info("Executing library call: parse_resume()")
    return _docling_parser.parse(file_source, file_name=file_name)


def extract_resume(
    file_source: Union[str, Path, bytes],
    file_name: Optional[str] = None,
    save_artifacts: bool = True,
    **kwargs
) -> Dict[str, Any]:
    """
    Full pipeline extraction using Docling parser: document parsing -> entity extraction -> normalization -> validation.
    Returns structured JSON output response containing Markdown format.
    """
    logger.info("Executing library call: extract_resume()")
    return _resume_service.process_resume(
        file_source,
        file_name=file_name,
        save_artifacts=save_artifacts,
        **kwargs
    )


def resume_to_markdown(candidate_or_parsed_data: Dict[str, Any]) -> str:
    """
    Converts candidate extracted profile or raw parsed data into a clean Markdown string.
    """
    logger.info("Executing library call: resume_to_markdown()")
    if "markdown" in candidate_or_parsed_data:
        return candidate_or_parsed_data["markdown"]
    return ResumeMarkdownGenerator.generate(candidate_or_parsed_data)


def resume_to_json(candidate_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Converts extracted candidate data into standard platform candidate JSON format.
    """
    logger.info("Executing library call: resume_to_json()")
    if "candidate" in candidate_data:
        return candidate_data
    
    # If unnormalized raw extraction passed
    normalized = _normalizer.normalize(candidate_data)
    validated, _ = _validator.validate_candidate_data(normalized)
    
    return {
        "candidate": {
            "name": validated.get("personal", {}).get("name", ""),
            "email": validated.get("personal", {}).get("email", ""),
            "phone": validated.get("personal", {}).get("phone", ""),
            "summary": validated.get("summary", ""),
            "skills": validated.get("skills", []),
            "education": validated.get("education", []),
            "experience": validated.get("experience", []),
            "projects": validated.get("projects", []),
            "certifications": validated.get("certifications", []),
            "languages": validated.get("languages", []),
            "total_experience": validated.get("total_experience", 0.0),
            "embedding_status": False
        }
    }


def generate_summary(candidate_data: Dict[str, Any]) -> str:
    """
    Generates a concise candidate executive summary using candidate profile details.
    """
    logger.info("Executing library call: generate_summary()")
    summary = candidate_data.get("summary", "")
    if summary:
        return summary
    name = candidate_data.get("personal", {}).get("name", "Candidate")
    exp = candidate_data.get("total_experience", 0.0)
    return f"{name} - Professional profile with {exp} years of experience."


def validate_resume(candidate_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validates candidate fields, checks email/phone formats, and calculates total experience.
    """
    logger.info("Executing library call: validate_resume()")
    validated, warnings = _validator.validate_candidate_data(candidate_data)
    return {
        "is_valid": len(warnings) == 0,
        "warnings": warnings,
        "total_experience": validated.get("total_experience", 0.0),
        "validated_data": validated
    }


# ---------------------------------------------------------------------------
# FLASK REST API APP (Standalone Microservice Interface)
# ---------------------------------------------------------------------------

app = Flask(__name__)


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "healthy",
        "service": "resume-parser",
        "docling_available": True,
        "mode": "docling_only"
    }), 200


@app.route("/api/v1/parse", methods=["POST"])
def api_parse_resume():
    """REST Endpoint: Upload and parse resume into raw text/markdown using Docling."""
    file_bytes = None
    file_name = "document.pdf"

    if "file" in request.files:
        uploaded_file = request.files["file"]
        file_bytes = uploaded_file.read()
        file_name = uploaded_file.filename or file_name
    elif "file" in request.form:
        file_bytes = request.form["file"].encode("utf-8")

    if not file_bytes:
        return jsonify({"success": False, "error": "No file uploaded in request."}), 400
    
    try:
        raw_output = parse_resume(file_bytes, file_name=file_name)
        markdown_str = resume_to_markdown(raw_output)
        json_output = _docling_converter.to_json(raw_output)
        
        return jsonify({
            "success": True,
            "filename": file_name,
            "markdown": markdown_str,
            "parsed_json": json_output
        }), 200
    except ResumeParserException as e:
        return jsonify({"success": False, "error_code": e.code, "message": e.message}), 400
    except Exception as e:
        logger.error(f"Flask parse error: {e}")
        return jsonify({"success": False, "error_code": "SERVER_ERROR", "message": str(e)}), 500


@app.route("/api/v1/extract", methods=["POST"])
def api_extract_resume():
    """REST Endpoint: Parse resume file via Docling and return candidate JSON with Markdown."""
    file_bytes = None
    file_name = "resume.txt"

    if "file" in request.files:
        uploaded_file = request.files["file"]
        file_bytes = uploaded_file.read()
        file_name = uploaded_file.filename or file_name
    elif "file" in request.form:
        file_bytes = request.form["file"].encode("utf-8")
    elif request.is_json and "text" in (request.get_json(silent=True) or {}):
        file_bytes = request.get_json(silent=True)["text"].encode("utf-8")

    if not file_bytes:
        return jsonify({"success": False, "error": "No file uploaded."}), 400

    save_artifacts = request.args.get("save_artifacts", "true").lower() != "false"
    result = extract_resume(file_bytes, file_name=file_name, save_artifacts=save_artifacts)
    status_code = 200 if result.get("success") else 400
    return jsonify(result), status_code


@app.route("/api/v1/validate", methods=["POST"])
def api_validate_resume():
    """REST Endpoint: Validate candidate JSON data."""
    payload = request.get_json() or {}
    validation_result = validate_resume(payload)
    return jsonify(validation_result), 200


@app.route("/api/v1/summary", methods=["POST"])
def api_generate_summary():
    """REST Endpoint: Generate executive summary for candidate JSON payload."""
    payload = request.get_json() or {}
    summary_text = generate_summary(payload)
    return jsonify({"summary": summary_text}), 200


if __name__ == "__main__":
    logger.info("Starting TalentGrade AI resume-parser microservice on port 5001...")
    app.run(host="0.0.0.0", port=5001, debug=True)
