"""
Pydantic schemas for structured outputs
"""
from pydantic import BaseModel, Field
from typing import List, Optional


# Chain 1 Output: Job Requirements
class TechnicalSkill(BaseModel):
    name: str = Field(description="Technical skill name")
    required: bool = Field(description="Is this required or preferred")


class JobRequirements(BaseModel):
    job_title: str = Field(description="Job title")
    company: Optional[str] = Field(None, description="Company name")
    technical_skills: List[TechnicalSkill] = Field(description="Technical skills")
    soft_skills: List[str] = Field(description="Soft skills")
    responsibilities: List[str] = Field(description="Key responsibilities")
    keywords: List[str] = Field(description="Important keywords for ATS")


# Chain 2 Output: Resume Content
class WorkExperience(BaseModel):
    company: str
    title: str
    duration: str
    achievements: List[str] = Field(description="Achievement bullets")


class ResumeContent(BaseModel):
    name: str
    email: Optional[str] = None
    experiences: List[WorkExperience]
    skills: List[str]


# Chain 3 Output: Skill Match
class SkillMatch(BaseModel):
    skill_name: str
    score: int = Field(description="Relevance score 0-100", ge=0, le=100)
    evidence: str = Field(description="Where candidate showed this skill")


class MatchAnalysis(BaseModel):
    overall_score: int = Field(description="Overall match 0-100", ge=0, le=100)
    top_matches: List[SkillMatch]
    missing_skills: List[str]
    recommendations: List[str]


# Chain 4 Output: Tailored Resume
class TailoredBullet(BaseModel):
    original: str
    tailored: str
    keywords_added: List[str]


class TailoredExperience(BaseModel):
    company: str
    title: str
    duration: str
    bullets: List[TailoredBullet]


class TailoredResume(BaseModel):
    summary: str = Field(description="Professional summary")
    experiences: List[TailoredExperience]
    skills: List[str]


# Chain 5 Output: Cover Letter
class CoverLetter(BaseModel):
    full_letter: str = Field(description="Complete cover letter")
    key_points: List[str] = Field(description="Main points emphasized")