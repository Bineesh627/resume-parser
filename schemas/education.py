"""
Pydantic schema for Candidate Education.
"""

from typing import Optional
from pydantic import BaseModel, Field


class Education(BaseModel):
    """
    Represents an educational degree or qualification.
    """
    institution: str = Field(..., description="Name of the university, college, or school")
    degree: str = Field(..., description="Degree type (e.g., Bachelor of Science, Master of Science, Ph.D.)")
    field_of_study: Optional[str] = Field(None, description="Major, field of study, or specialization")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM or YYYY)")
    end_date: Optional[str] = Field(None, description="End or graduation date (YYYY-MM or YYYY), or 'Present'")
    gpa: Optional[str] = Field(None, description="GPA or grade score if provided")
    location: Optional[str] = Field(None, description="City, State, or Country of the institution")
    honors: Optional[str] = Field(None, description="Honors, awards, or distinctions (e.g., Cum Laude)")
