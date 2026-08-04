from __future__ import annotations

import asyncio
import uuid
from collections import defaultdict, deque
from datetime import UTC, date, datetime

from deep_research_agent.models import (
    JobRecord,
    JobStatus,
    ProgressEvent,
    ResearchReport,
    ResearchRequest,
)


class RateLimitError(RuntimeError):
    pass


class DailyRateLimiter:
    def __init__(self, limit: int) -> None:
        self.limit = limit
        self._requests: dict[str, deque[date]] = defaultdict(deque)

    def consume(self, client_id: str, today: date | None = None) -> None:
        current = today or datetime.now(UTC).date()
        records = self._requests[client_id]
        while records and records[0] != current:
            records.popleft()
        if len(records) >= self.limit:
            raise RateLimitError("Daily research request limit reached")
        records.append(current)


class JobStore:
    def __init__(self, ttl_seconds: int) -> None:
        self.ttl_seconds = ttl_seconds
        self._jobs: dict[str, JobRecord] = {}
        self._lock = asyncio.Lock()

    async def create(self, request: ResearchRequest) -> JobRecord:
        job = JobRecord(id=uuid.uuid4().hex, request=request)
        async with self._lock:
            self._jobs[job.id] = job
        return job

    async def get(self, job_id: str) -> JobRecord | None:
        async with self._lock:
            job = self._jobs.get(job_id)
            if job is None:
                return None
            age = (datetime.now(UTC) - job.created_at).total_seconds()
            if age > self.ttl_seconds:
                del self._jobs[job_id]
                return None
            return job

    async def progress(self, job_id: str, stage: str, progress: int) -> None:
        job = await self.get(job_id)
        if job is None:
            return
        job.status = JobStatus.running
        job.stage = stage
        job.progress = progress
        job.updated_at = datetime.now(UTC)
        job.events.append(ProgressEvent(stage=stage, progress=progress))

    async def complete(self, job_id: str, report: ResearchReport) -> None:
        job = await self.get(job_id)
        if job is None:
            return
        job.status = JobStatus.completed
        job.stage = "completed"
        job.progress = 100
        job.report = report
        job.updated_at = datetime.now(UTC)

    async def fail(self, job_id: str, error: str) -> None:
        job = await self.get(job_id)
        if job is None:
            return
        job.status = JobStatus.failed
        job.stage = "failed"
        job.error = error
        job.updated_at = datetime.now(UTC)
