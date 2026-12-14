from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, EmailStr

class ORMResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class ProfileResponse(ORMResponse):
    id: int
    full_name: str
    professional_title: str
    tagline: str | None
    bio: str
    location: str | None
    email: EmailStr
    phone: str | None
    github_url: str | None
    linkedin_url: str | None
    website_url: str | None
    profile_image_url: str | None
    is_available: bool
    is_published: bool


class EducationResponse(ORMResponse):
    id: int
    institution: str
    degree: str
    field_of_study: str | None
    location: str | None
    start_date: date
    end_date: date | None
    is_current: bool
    grade: str | None
    description: str | None
    display_order: int
    is_published: bool


class ExperienceResponse(ORMResponse):
    id: int
    organization: str
    position: str
    employment_type: str | None
    location: str | None
    start_date: date
    end_date: date | None
    is_current: bool
    description: str | None
    display_order: int
    is_published: bool


class SkillResponse(ORMResponse):
    id: int
    category_id: int
    name: str
    proficiency: str | None
    display_order: int
    is_published: bool


class SkillCategoryResponse(ORMResponse):
    id: int
    name: str
    slug: str
    description: str | None
    display_order: int
    is_published: bool
    skills: list[SkillResponse]


class ProjectTechnologyResponse(ORMResponse):
    id: int
    name: str
    display_order: int


class ProjectResponse(ORMResponse):
    id: int
    title: str
    slug: str
    short_description: str
    description: str
    github_url: str | None
    live_demo_url: str | None
    thumbnail_url: str | None
    is_featured: bool
    display_order: int
    technologies: list[ProjectTechnologyResponse]


class CertificationResponse(ORMResponse):
    id: int
    title: str
    issuer: str
    issue_date: date | None
    credential_url: str | None
    description: str | None
    display_order: int


class ResumeResponse(ORMResponse):
    id: int
    title: str
    file_url: str
    original_filename: str
    mime_type: str
    file_size: int
    updated_at: datetime
