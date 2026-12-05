from datetime import date
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# --- Teacher Schemas ---
class TeacherBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: str | None = Field(None, max_length=20)
    subject: str = Field(..., min_length=1, max_length=100)
    salary: Decimal | None = Field(None, ge=0)


class TeacherCreate(TeacherBase):
    pass


class TeacherUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=20)
    subject: str | None = Field(None, min_length=1, max_length=100)
    salary: Decimal | None = Field(None, ge=0)


class TeacherResponse(TeacherBase):
    id: int
    joined_date: date | None = None
    model_config = ConfigDict(from_attributes=True)


# --- Student Schemas ---
class StudentBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    phone: str | None = Field(None, max_length=20)
    age: int | None = Field(None, ge=4, le=100)
    grade: str = Field(..., min_length=1, max_length=50)
    teacher_id: int | None = None


class StudentCreate(StudentBase):
    pass


class StudentUpdate(BaseModel):
    name: str | None = Field(None, min_length=1, max_length=100)
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=20)
    age: int | None = Field(None, ge=4, le=100)
    grade: str | None = Field(None, min_length=1, max_length=50)
    teacher_id: int | None = None


class StudentResponse(StudentBase):
    id: int
    joined_date: date | None = None
    model_config = ConfigDict(from_attributes=True)


# --- Email Schemas ---
class EmailRequest(BaseModel):
    to: EmailStr = Field(..., description="Receiver email address")
    subject: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1, max_length=10000)


class EmailResponse(BaseModel):
    status: str
    message: str
