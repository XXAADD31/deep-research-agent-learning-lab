from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Depth(StrEnum):
    quick = "quick"
    standard = "standard"

    @property
    def max_queries(self) -> int:
        return 3 if self is Depth.quick else 6

    @property
    def max_sources(self) -> int:
        return 5 if self is Depth.quick else 12


class ResearchRequest(BaseModel):
    question: Annotated[str, Field(min_length=3, max_length=1000)]
    depth: Depth = Depth.quick

    @field_validator("question")
    @classmethod
    def normalize_question(cls, value: str) -> str:
        normalized = " ".join(value.split())
        if len(normalized) < 3:
            raise ValueError("Question is too short")
        return normalized


class ResearchPlan(BaseModel):
    queries: list[Annotated[str, Field(min_length=2, max_length=300)]] = Field(
        min_length=1, max_length=6
    )
    rationale: str = ""


class Evidence(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=500)]
    url: str
    content: Annotated[str, Field(min_length=1, max_length=20_000)]
    query: str
    score: float = Field(default=0.0, ge=0.0)

    @field_validator("url")
    @classmethod
    def require_web_url(cls, value: str) -> str:
        if not value.startswith(("https://", "http://")):
            raise ValueError("Evidence URL must use HTTP or HTTPS")
        return value


class ReportDraft(BaseModel):
    title: str
    summary: str
    markdown: str


class ResearchReport(ReportDraft):
    sources: list[Evidence]
    generated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    query_count: int = 0
    duration_ms: int = 0


class ResearchState(BaseModel):
    request: ResearchRequest
    plan: ResearchPlan | None = None
    evidence: list[Evidence] = Field(default_factory=list)
    reflection_query: str | None = None
    report: ResearchReport | None = None
    errors: list[str] = Field(default_factory=list)


class JobStatus(StrEnum):
    queued = "queued"
    running = "running"
    completed = "completed"
    failed = "failed"


class ProgressEvent(BaseModel):
    stage: str
    progress: int = Field(ge=0, le=100)
    at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class JobRecord(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    id: str
    request: ResearchRequest
    status: JobStatus = JobStatus.queued
    stage: str = "queued"
    progress: int = 0
    report: ResearchReport | None = None
    error: str | None = None
    events: list[ProgressEvent] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SubmitResponse(BaseModel):
    research_id: str
    status: Literal["queued"] = "queued"
