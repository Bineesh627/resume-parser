"""
Pytest configuration and shared fixtures for resume-parser unit tests.
"""

import sys
from pathlib import Path
import pytest

# Ensure resume-parser package root is in sys.path
PARSER_ROOT = Path(__file__).resolve().parent.parent
if str(PARSER_ROOT) not in sys.path:
    sys.path.insert(0, str(PARSER_ROOT))


@pytest.fixture
def sample_resume_text():
    return """
    Jane Doe
    Email: jane.doe@example.com
    Phone: +1 555-123-4567
    LinkedIn: linkedin.com/in/janedoe
    GitHub: github.com/janedoe

    SUMMARY
    Senior Full Stack Engineer with over 6 years of experience building scalable web applications and AI microservices using Python, React, and AWS.

    WORK EXPERIENCE
    Senior Python Developer - TechCorp (Remote)
    2021-01 - Present
    - Developed microservices architecture using Flask and FastAPI serving 1M+ daily active users.
    - Integrated OpenAI API for automated document parsing and content generation.
    - Mentored junior engineers and improved CI/CD deployment times by 40%.

    Software Engineer - DevSolutions Inc.
    2018-06 - 2020-12
    - Built REST APIs in Python, PostgreSQL, and Docker.
    - Managed relational database migrations and queries.

    EDUCATION
    Bachelor of Science in Computer Science - State University
    2014 - 2018

    SKILLS
    Python, JavaScript, TypeScript, React, Flask, FastAPI, Docker, Kubernetes, PostgreSQL, AWS, Git, OpenAI, Microservices
    """


@pytest.fixture
def sample_candidate_dict():
    return {
        "personal": {
            "name": "Jane Doe",
            "email": "jane.doe@example.com",
            "phone": "+1 555-123-4567",
            "linkedin": "https://linkedin.com/in/janedoe",
            "github": "https://github.com/janedoe",
        },
        "summary": "Experienced engineer.",
        "skills": [{"name": "Python"}, {"name": "Docker"}],
        "experience": [
            {
                "company": "TechCorp",
                "title": "Senior Python Developer",
                "start_date": "2021-01",
                "end_date": "Present",
                "is_current": True,
                "bullet_points": ["Built microservices."]
            },
            {
                "company": "DevSolutions",
                "title": "Software Engineer",
                "start_date": "2018-06",
                "end_date": "2020-12",
                "is_current": False,
                "bullet_points": ["Built REST APIs."]
            }
        ],
        "education": [
            {
                "institution": "State University",
                "degree": "Bachelor of Science",
                "field_of_study": "Computer Science",
                "start_date": "2014",
                "end_date": "2018"
            }
        ]
    }
