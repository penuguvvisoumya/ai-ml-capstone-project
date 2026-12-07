from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class GenerationMode(str, Enum):
    rules = "rules"
    groq = "groq"
    auto = "auto"


class TestType(str, Enum):
    positive = "positive"
    negative = "negative"
    boundary = "boundary"
    security = "security"
    usability = "usability"


class Priority(str, Enum):
    high = "high"
    medium = "medium"
    low = "low"


class GenerateRequest(BaseModel):
    """Validated input for turning a user story into test designs."""

    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    feature_name: str = Field(default="User story feature", min_length=2, max_length=120)
    user_story: str = Field(min_length=20, max_length=8000)
    acceptance_criteria: list[str] = Field(default_factory=list, max_length=20)
    context: str | None = Field(default=None, max_length=2000)
    include_security_tests: bool = True
    include_usability_tests: bool = True
    max_test_cases: int = Field(default=15, ge=3, le=30)
    generation_mode: GenerationMode = GenerationMode.rules

    @field_validator("acceptance_criteria")
    @classmethod
    def validate_criteria(cls, criteria: list[str]) -> list[str]:
        cleaned = [item.strip() for item in criteria if item and item.strip()]
        if any(len(item) > 500 for item in cleaned):
            raise ValueError("Each acceptance criterion must be 500 characters or fewer")
        if len(cleaned) > 20:
            raise ValueError("At most 20 non-empty acceptance criteria are allowed")
        return cleaned

    @model_validator(mode="after")
    def validate_input_content(self) -> "GenerateRequest":
        if not self.user_story.strip():
            raise ValueError("user_story cannot be blank")
        if len(self.user_story.strip()) < 20:
            raise ValueError("user_story must contain at least 20 non-whitespace characters")
        return self


class TestCase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    case_id: str = Field(min_length=3, max_length=12)
    title: str = Field(min_length=8, max_length=180)
    test_type: TestType
    priority: Priority
    preconditions: list[str] = Field(default_factory=list, max_length=8)
    steps: list[str] = Field(min_length=2, max_length=12)
    expected_result: str = Field(min_length=8, max_length=500)
    acceptance_criterion: str = Field(min_length=3, max_length=500)
    rationale: str = Field(min_length=8, max_length=300)


class CoverageSummary(BaseModel):
    total_acceptance_criteria: int = Field(ge=0)
    covered_acceptance_criteria: int = Field(ge=0)
    coverage_percent: float = Field(ge=0, le=100)
    test_cases_by_type: dict[str, int]


class GenerateResponse(BaseModel):
    feature_name: str
    provider_used: Literal["rules", "groq"]
    model_used: str | None = None
    test_cases: list[TestCase]
    coverage: CoverageSummary
    assumptions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class HealthResponse(BaseModel):
    status: Literal["ok"]
    app: str
    version: str
    llm_configured: bool
    default_mode: Literal["rules"] = "rules"
