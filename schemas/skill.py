"""
Pydantic schemas for Candidate Skills, Certifications, and Languages.
"""

from typing import Optional, List
from pydantic import BaseModel, Field


class Skill(BaseModel):
    """
    Represents a technical or professional skill extracted from a resume.
    """
    name: str = Field(..., description="Name of the skill (e.g., Python, Docker, Project Management)")
    category: Optional[str] = Field(None, description="Category of skill (e.g., Programming, Database, Soft Skill)")
    proficiency: Optional[str] = Field(None, description="Proficiency level (e.g., Beginner, Intermediate, Expert)")
    years_experience: Optional[float] = Field(None, description="Estimated years of experience with this skill")


class Certification(BaseModel):
    """
    Represents a professional certification or credential.
    """
    name: str = Field(..., description="Name of the certification")
    issuer: Optional[str] = Field(None, description="Issuing organization (e.g., AWS, Microsoft, Scrum Alliance)")
    issue_date: Optional[str] = Field(None, description="Date issued in YYYY-MM or YYYY format")
    expiration_date: Optional[str] = Field(None, description="Expiration date if applicable")
    credential_id: Optional[str] = Field(None, description="Credential ID or registration code")
    credential_url: Optional[str] = Field(None, description="Verification URL")
    description: Optional[str] = Field(None, description="Description or details of certification")
    bullet_points: List[str] = Field(default_factory=list, description="Bullet point details for this certification")


class Language(BaseModel):
    """
    Represents a spoken or written language proficiency.
    """
    language: str = Field(..., description="Language name (e.g., English, Spanish, German)")
    proficiency: Optional[str] = Field(None, description="Proficiency level (e.g., Native, Fluent, Professional, Basic)")
