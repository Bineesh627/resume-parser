"""
Pydantic schema for Candidate Projects.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class Project(BaseModel):
    """
    Represents a project undertaken by the candidate.
    """
    name: str = Field(..., description="Project title or name")
    description: Optional[str] = Field(None, description="Summary description of the project")
    technologies: List[str] = Field(default_factory=list, description="Technologies and frameworks utilized")
    link: Optional[str] = Field(None, description="URL or repository link to the project")
    start_date: Optional[str] = Field(None, description="Start date (YYYY-MM or YYYY)")
    end_date: Optional[str] = Field(None, description="End date (YYYY-MM or YYYY)")
    highlights: List[str] = Field(default_factory=list, description="Key achievements or responsibilities")
