"""
Unit tests for ResumeValidator and experience duration calculations.
"""

from parser_core.validator import ResumeValidator


def test_email_validation():
    validator = ResumeValidator()
    assert validator.is_valid_email("test@example.com") is True
    assert validator.is_valid_email("invalid-email") is False


def test_experience_calculation(sample_candidate_dict):
    validator = ResumeValidator()
    validated, warnings = validator.validate_candidate_data(sample_candidate_dict)

    # 2018-06 to 2020-12 (~2.5 years) + 2021-01 to Present (~5.5 years in 2026) -> ~8+ years
    assert validated["total_experience"] > 5.0
    assert validated["years_of_experience"] == validated["total_experience"]


def test_invalid_date_order():
    validator = ResumeValidator()
    experiences = [{
        "company": "BadCorp",
        "title": "Developer",
        "start_date": "2023-01",
        "end_date": "2021-01",
        "is_current": False
    }]
    months, warnings = validator.calculate_total_experience_months(experiences)
    assert len(warnings) > 0
    assert "start date after end date" in warnings[0]
