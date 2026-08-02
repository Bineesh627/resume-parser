"""
Pydantic schema for Candidate Work Experience.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class Experience(BaseModel):
    """
    Represents a work experience entry.
    """
    company: str = Field(..., description="Name of the employing company or organization")
    title: str = Field(..., description="Job title or role designation")
    location: Optional[str] = Field(None, description="Job location (City, State, Country, or Remote)")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM or YYYY)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM, YYYY), or 'Present'")
    is_current: bool = Field(default=False, description="Flag indicating if this is the current job")
    description: Optional[str] = Field(None, description="Overall summary of responsibilities and achievements")
    bullet_points: List[str] = Field(default_factory=list, description="Key bullet points / achievements")
    skills_used: List[str] = Field(default_factory=list, description="Technologies and skills used in this position")
    duration_months: Optional[int] = Field(None, description="Calculated duration of this experience in months")
