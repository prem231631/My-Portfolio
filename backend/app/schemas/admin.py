from datetime import date

from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl, model_validator


class AdminInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)


# -------------------------
# Profile
# -------------------------

class ProfileCreate(AdminInput):
    full_name: str = Field(min_length=1, max_length=150)
    professional_title: str = Field(min_length=1, max_length=200)
    tagline: str | None = Field(default=None, max_length=255)
    bio: str = Field(min_length=1)
    location: str | None = Field(default=None, max_length=150)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=30)
    github_url: HttpUrl | None = None
    linkedin_url: HttpUrl | None = None
    website_url: HttpUrl | None = None
    profile_image_url: HttpUrl | None = None
    is_available: bool = True
    is_published: bool = True


class ProfileUpdate(AdminInput):
    full_name: str | None = Field(default=None, min_length=1, max_length=150)
    professional_title: str | None = Field(default=None, min_length=1, max_length=200)
    tagline: str | None = Field(default=None, max_length=255)
    bio: str | None = Field(default=None, min_length=1)
    location: str | None = Field(default=None, max_length=150)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, max_length=30)
    github_url: HttpUrl | None = None
    linkedin_url: HttpUrl | None = None
    website_url: HttpUrl | None = None
    profile_image_url: HttpUrl | None = None
    is_available: bool | None = None
    is_published: bool | None = None


# -------------------------
# Education
# -------------------------

class EducationCreate(AdminInput):
    institution: str = Field(min_length=1, max_length=200)
    degree: str = Field(min_length=1, max_length=200)
    field_of_study: str | None = Field(default=None, max_length=200)
    location: str | None = Field(default=None, max_length=150)
    start_date: date
    end_date: date | None = None
    is_current: bool = False
    grade: str | None = Field(default=None, max_length=100)
    description: str | None = None
    display_order: int = 0
    is_published: bool = True

    @model_validator(mode="after")
    def validate_dates(self):
        if self.is_current and self.end_date is not None:
            raise ValueError("Current education must not have an end date.")

        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("End date cannot be earlier than start date.")

        return self


class EducationUpdate(AdminInput):
    institution: str | None = Field(default=None, min_length=1, max_length=200)
    degree: str | None = Field(default=None, min_length=1, max_length=200)
    field_of_study: str | None = Field(default=None, max_length=200)
    location: str | None = Field(default=None, max_length=150)
    start_date: date | None = None
    end_date: date | None = None
    is_current: bool | None = None
    grade: str | None = Field(default=None, max_length=100)
    description: str | None = None
    display_order: int | None = None
    is_published: bool | None = None


# -------------------------
# Experience
# -------------------------

class ExperienceCreate(AdminInput):
    organization: str = Field(min_length=1, max_length=200)
    position: str = Field(min_length=1, max_length=200)
    employment_type: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=150)
    start_date: date
    end_date: date | None = None
    is_current: bool = False
    description: str | None = None
    display_order: int = 0
    is_published: bool = True

    @model_validator(mode="after")
    def validate_dates(self):
        if self.is_current and self.end_date is not None:
            raise ValueError("Current experience must not have an end date.")

        if self.end_date is not None and self.end_date < self.start_date:
            raise ValueError("End date cannot be earlier than start date.")

        return self


class ExperienceUpdate(AdminInput):
    organization: str | None = Field(default=None, min_length=1, max_length=200)
    position: str | None = Field(default=None, min_length=1, max_length=200)
    employment_type: str | None = Field(default=None, max_length=100)
    location: str | None = Field(default=None, max_length=150)
    start_date: date | None = None
    end_date: date | None = None
    is_current: bool | None = None
    description: str | None = None
    display_order: int | None = None
    is_published: bool | None = None

# -------------------------
# Skill Categories
# -------------------------

class SkillCategoryCreate(AdminInput):
    name: str = Field(min_length=1, max_length=150)
    slug: str = Field(min_length=1, max_length=150)
    description: str | None = None
    display_order: int = 0
    is_published: bool = True


class SkillCategoryUpdate(AdminInput):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    slug: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    display_order: int | None = None
    is_published: bool | None = None


# -------------------------
# Skills
# -------------------------

class SkillCreate(AdminInput):
    category_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=150)
    proficiency: str | None = Field(default=None, max_length=50)
    display_order: int = 0
    is_published: bool = True


class SkillUpdate(AdminInput):
    category_id: int | None = Field(default=None, gt=0)
    name: str | None = Field(default=None, min_length=1, max_length=150)
    proficiency: str | None = Field(default=None, max_length=50)
    display_order: int | None = None
    is_published: bool | None = None
