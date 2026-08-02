"""
Unit tests for ResumeNormalizer field standardization.
"""

from parser_core.normalizer import ResumeNormalizer


def test_normalize_job_title():
    normalizer = ResumeNormalizer()
    assert normalizer.normalize_job_title("python developer") == "Software Engineer"
    assert normalizer.normalize_job_title("sr. full stack developer") == "Senior Full Stack Engineer"


def test_normalize_degree():
    normalizer = ResumeNormalizer()
    assert normalizer.normalize_degree("b.s. in computer science") == "Bachelor of Science"
    assert normalizer.normalize_degree("m.s.") == "Master of Science"


def test_normalize_date_string():
    normalizer = ResumeNormalizer()
    assert normalizer.normalize_date_string("Jan 2021") == "2021-01"
    assert normalizer.normalize_date_string("2018") == "2018"
    assert normalizer.normalize_date_string("Present") == "Present"


def test_normalize_skills_deduplication():
    normalizer = ResumeNormalizer()
    raw_skills = [{"name": "python"}, {"name": "Python"}, {"name": "PYTHON"}, {"name": "Docker"}]
    normalized = normalizer.normalize_skills(raw_skills)

    assert len(normalized) == 2
    names = [s["name"] for s in normalized]
    assert "PYTHON" in names or "Python" in names
    assert "Docker" in names
