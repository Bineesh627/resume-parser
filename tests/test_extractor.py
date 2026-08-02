"""
Unit tests for ResumeExtractor entity extraction.
"""

from parser_core.extractor import ResumeExtractor


def test_extractor_personal_info(sample_resume_text):
    extractor = ResumeExtractor()
    extracted = extractor.extract(sample_resume_text)

    personal = extracted["personal"]
    assert "jane.doe@example.com" in personal["email"]
    assert "555-123-4567" in personal["phone"]
    assert "linkedin.com/in/janedoe" in personal["linkedin"]
    assert "github.com/janedoe" in personal["github"]
    assert "Jane Doe" in personal["name"]


def test_extractor_skills(sample_resume_text):
    extractor = ResumeExtractor()
    extracted = extractor.extract(sample_resume_text)

    skills = [s["name"].lower() for s in extracted["skills"]]
    assert "python" in skills
    assert "docker" in skills
    assert "react" in skills


def test_extractor_experience(sample_resume_text):
    extractor = ResumeExtractor()
    extracted = extractor.extract(sample_resume_text)

    exp = extracted["experience"]
    assert len(exp) >= 1
