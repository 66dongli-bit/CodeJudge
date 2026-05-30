from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=6, max_length=72)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: EmailStr
    is_admin: bool
    created_at: datetime


class LoginRequest(BaseModel):
    username: str
    password: str


class TestCaseCreate(BaseModel):
    input_data: str
    expected_output: str
    is_sample: bool = False


class TestCaseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    input_data: str
    expected_output: str
    is_sample: bool


class ProblemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str
    difficulty: str = "Easy"
    tags: str = ""
    time_limit_seconds: int = Field(default=3, ge=1, le=10)
    test_cases: List[TestCaseCreate] = Field(min_length=1)


class ProblemUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    description: Optional[str] = None
    difficulty: Optional[str] = None
    tags: Optional[str] = None
    time_limit_seconds: Optional[int] = Field(default=None, ge=1, le=10)
    test_cases: Optional[List[TestCaseCreate]] = None


class ProblemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    difficulty: str
    tags: str
    time_limit_seconds: int
    created_at: datetime
    test_cases: List[TestCaseRead] = []


class ProblemListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    difficulty: str
    tags: str
    created_at: datetime


class SubmissionCreate(BaseModel):
    problem_id: int
    language: str = Field(default="python", pattern="^python$")
    code: str = Field(min_length=1, max_length=20000)


class SubmissionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    problem_id: int
    language: str
    code: str
    status: str
    runtime_ms: Optional[int]
    error_message: Optional[str]
    created_at: datetime
    judged_at: Optional[datetime]


class LeaderboardItem(BaseModel):
    user_id: int
    username: str
    accepted_count: int
    submission_count: int
