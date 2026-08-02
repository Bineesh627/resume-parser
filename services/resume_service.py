"""
Resume Service Orchestrator.
Coordinates full end-to-end resume processing pipeline:
Document Ingestion -> Docling Parser -> Converter -> Extractor -> Normalizer -> Validator -> Markdown & Structured Response.
"""

import time
from pathlib import Path
from typing import Union, Dict, Any, Optional
from loguru import logger

from parser_core.parser import DoclingParser
from parser_core.converter import DoclingConverter
from parser_core.extractor import ResumeExtractor
from parser_core.normalizer import ResumeNormalizer
from parser_core.validator import ResumeValidator
from parser_core.markdown import ResumeMarkdownGenerator
from parser_core.utils import ResumeParserException
from schemas.candidate import Candidate, CandidateResponse, RecruiterInsights
from schemas.skill import Skill, Certification, Language
from schemas.education import Education
from schemas.experience import Experience
from schemas.project import Project
from services.storage_service import StorageService


class ResumeService:
    """
    Main orchestration service for Resume Parser microservice using Docling.
    """

    def __init__(
        self,
        parser: Optional[DoclingParser] = None,
        extractor: Optional[ResumeExtractor] = None,
        normalizer: Optional[ResumeNormalizer] = None,
        validator: Optional[ResumeValidator] = None,
        storage_service: Optional[StorageService] = None,
    ):
        self.parser = parser or DoclingParser()
        self.converter = DoclingConverter()
        self.extractor = extractor or ResumeExtractor()
        self.normalizer = normalizer or ResumeNormalizer()
        self.validator = validator or ResumeValidator()
        self.storage_service = storage_service or StorageService()

    def process_resume(
        self,
        file_source: Union[str, Path, bytes],
        file_name: Optional[str] = None,
        save_artifacts: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Executes end-to-end resume parsing using Docling and returns Markdown and structured candidate output.
        """
        start_time = time.time()
        logger.info("Upload started: Beginning Docling resume processing workflow.")

        try:
            # 0. Save uploaded document to storage directory (only if save_artifacts is True)
            if self.storage_service and file_source and save_artifacts:
                try:
                    saved_path = self.storage_service.save_upload(file_source, file_name=file_name)
                    logger.info(f"Saved uploaded resume copy to storage: {saved_path}")
                except Exception as e:
                    logger.warning(f"Could not save copy to upload storage: {e}")

            # 1. Parse document using Docling / native parser fallback
            parsed_output = self.parser.parse(file_source, file_name=file_name)
            logger.info("Docling parsing completed successfully.")

            # 2. Extract plain text and markdown content directly from Docling
            raw_text = self.converter.to_plain_text(parsed_output)
            markdown_content = self.converter.to_markdown(parsed_output)

            # 3. Entity Extraction using regex & section pattern extractor (No AI/LLM)
            extracted = self.extractor.extract(raw_text or markdown_content)
            logger.info("Extraction completed successfully.")

            # 4. Data Normalization
            normalized = self.normalizer.normalize(extracted)

            # 5. Data Validation & Experience Calculation
            validated, validation_warnings = self.validator.validate_candidate_data(normalized)
            logger.info("Validation completed successfully.")

            # 6. Assemble Candidate Pydantic Model
            candidate_model = self._build_candidate_model(validated, recruiter_insights=None, embedding_status=False)
            standard_dict = candidate_model.to_standard_dict()

            # Ensure markdown content includes top-level Candidate Name heading
            markdown_content = self.converter.to_markdown(parsed_output, candidate_name=candidate_model.name)
            standard_dict["markdown"] = markdown_content

            # 7. Save extracted output artifacts (.txt, .md, .json) to storage directory (only if save_artifacts is True)
            if self.storage_service and save_artifacts:
                try:
                    base_stem = Path(file_name or "resume").stem
                    if raw_text:
                        self.storage_service.save_text(raw_text, f"{base_stem}.txt")
                    if markdown_content:
                        self.storage_service.save_text(markdown_content, f"{base_stem}.md")
                    if standard_dict:
                        self.storage_service.save_json(standard_dict, f"{base_stem}.json")
                    logger.info(f"Saved parsed output files ({base_stem}.txt, {base_stem}.md, {base_stem}.json) to storage directory.")
                except Exception as e:
                    logger.warning(f"Could not save output artifacts to storage: {e}")

            processing_time = round(time.time() - start_time, 3)
            logger.info(f"Processing time: {processing_time} seconds.")

            return CandidateResponse(
                success=True,
                message="Resume processed successfully",
                processing_time_seconds=processing_time,
                data=standard_dict,
                errors=validation_warnings
            ).model_dump()

        except ResumeParserException as e:
            processing_time = round(time.time() - start_time, 3)
            logger.error(f"Resume processing failed ({e.code}): {e.message}")
            return {
                "success": False,
                "message": e.message,
                "error_code": e.code,
                "processing_time_seconds": processing_time,
                "data": {},
                "errors": [e.message]
            }
        except Exception as e:
            processing_time = round(time.time() - start_time, 3)
            logger.error(f"Unexpected error during resume processing: {str(e)}")
            return {
                "success": False,
                "message": f"Processing error: {str(e)}",
                "error_code": "INTERNAL_ERROR",
                "processing_time_seconds": processing_time,
                "data": {},
                "errors": [str(e)]
            }

    def _build_candidate_model(
        self,
        data: Dict[str, Any],
        recruiter_insights: Optional[RecruiterInsights],
        embedding_status: bool
    ) -> Candidate:
        """Constructs Candidate Pydantic instance from normalized dict."""
        personal = data.get("personal", {})
        
        skills_objs = [
            Skill(**s) if isinstance(s, dict) else Skill(name=str(s))
            for s in data.get("skills", [])
        ]
        
        education_objs = [
            Education(**e) if isinstance(e, dict) else Education(institution=str(e), degree="Degree")
            for e in data.get("education", [])
        ]
        
        experience_objs = [
            Experience(**exp) if isinstance(exp, dict) else Experience(company=str(exp), title="Role")
            for exp in data.get("experience", [])
        ]
        
        project_objs = [
            Project(**p) if isinstance(p, dict) else Project(name=str(p))
            for p in data.get("projects", [])
        ]

        cert_objs = [
            Certification(**c) if isinstance(c, dict) else Certification(name=str(c))
            for c in data.get("certifications", [])
        ]

        lang_objs = [
            Language(**l) if isinstance(l, dict) else Language(language=str(l))
            for l in data.get("languages", [])
        ]

        return Candidate(
            name=personal.get("name", ""),
            email=personal.get("email", ""),
            phone=personal.get("phone", ""),
            location=personal.get("location", ""),
            linkedin=personal.get("linkedin", ""),
            github=personal.get("github", ""),
            portfolio=personal.get("portfolio", ""),
            summary=data.get("summary", ""),
            skills=skills_objs,
            education=education_objs,
            experience=experience_objs,
            projects=project_objs,
            certifications=cert_objs,
            languages=lang_objs,
            publications=data.get("publications", []),
            total_experience=data.get("total_experience", 0.0),
            years_of_experience=data.get("years_of_experience", 0.0),
            embedding_status=embedding_status,
            recruiter_insights=recruiter_insights
        )
