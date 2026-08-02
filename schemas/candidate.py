"""
Pydantic schema for Candidate and AI Resume Parser Output.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

from .skill import Skill, Certification, Language
from .education import Education
from .experience import Experience
from .project import Project


class CandidatePersonal(BaseModel):
    """
    Personal details of the candidate.
    """
    name: str = Field(default="", description="Full name of the candidate")
    email: str = Field(default="", description="Email address")
    phone: str = Field(default="", description="Phone number")
    location: str = Field(default="", description="Location (City, State, Country)")
    linkedin: str = Field(default="", description="LinkedIn profile URL")
    github: str = Field(default="", description="GitHub profile URL")
    portfolio: str = Field(default="", description="Portfolio or personal website URL")
    website: str = Field(default="", description="Other personal website URL")


class RecruiterInsights(BaseModel):
    """
    LLM-generated insights for recruiters.
    """
    strengths: List[str] = Field(default_factory=list, description="Key candidate strengths")
    potential_gaps: List[str] = Field(default_factory=list, description="Potential skill or experience gaps")
    domain_alignment: List[str] = Field(default_factory=list, description="Domains/industries aligned with background")
    executive_summary: str = Field(default="", description="High-level recruiter summary")


class Candidate(BaseModel):
    """
    Complete structured representation of a candidate parsed from a resume.
    """
    name: str = Field(default="", description="Full name of candidate")
    email: str = Field(default="", description="Contact email")
    phone: str = Field(default="", description="Contact phone")
    location: str = Field(default="", description="Location")
    linkedin: str = Field(default="", description="LinkedIn profile link")
    github: str = Field(default="", description="GitHub profile link")
    portfolio: str = Field(default="", description="Portfolio link")
    summary: str = Field(default="", description="Professional summary or bio")
    skills: List[Skill] = Field(default_factory=list, description="Technical and soft skills")
    education: List[Education] = Field(default_factory=list, description="Educational background")
    experience: List[Experience] = Field(default_factory=list, description="Work experience history")
    projects: List[Project] = Field(default_factory=list, description="Key projects")
    certifications: List[Certification] = Field(default_factory=list, description="Professional certifications")
    languages: List[Language] = Field(default_factory=list, description="Languages spoken/written")
    publications: List[str] = Field(default_factory=list, description="Research papers or publications")
    total_experience: float = Field(default=0.0, description="Total years of work experience")
    years_of_experience: float = Field(default=0.0, description="Calculated years of experience")
    embedding_status: bool = Field(default=False, description="Whether vector embedding was successfully generated")
    recruiter_insights: Optional[RecruiterInsights] = Field(default=None, description="LLM recruiter evaluation")

    def to_standard_dict(self) -> Dict[str, Any]:
        """
        Converts candidate schema into standard backend JSON response payload.
        """
        return {
            "candidate": {
                "name": self.name,
                "email": self.email,
                "phone": self.phone,
                "location": self.location,
                "linkedin": self.linkedin,
                "github": self.github,
                "portfolio": self.portfolio,
                "summary": self.summary,
                "skills": [s.model_dump() for s in self.skills],
                "education": [e.model_dump() for e in self.education],
                "experience": [exp.model_dump() for exp in self.experience],
                "projects": [p.model_dump() for p in self.projects],
                "certifications": [c.model_dump() for c in self.certifications],
                "languages": [l.model_dump() for l in self.languages],
                "publications": self.publications,
                "total_experience": self.total_experience,
                "years_of_experience": self.years_of_experience,
                "embedding_status": self.embedding_status,
                "recruiter_insights": self.recruiter_insights.model_dump() if self.recruiter_insights else None
            }
        }


class CandidateResponse(BaseModel):
    """
    API Response wrapper for candidate extraction.
    """
    success: bool = Field(default=True)
    message: str = Field(default="Resume processed successfully")
    processing_time_seconds: float = Field(default=0.0)
    data: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
