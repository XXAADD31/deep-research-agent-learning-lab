from __future__ import annotations

from datetime import UTC, datetime, timedelta

import pytest
from deep_research_agent.models import Depth, ResearchRequest
from deep_research_agent.store import DailyRateLimiter, JobStore, RateLimitError


@pytest.mark.asyncio
async def test_job_store_expires_old_jobs() -> None:
    store = JobStore(ttl_seconds=60)
    job = await store.create(ResearchRequest(question="A valid question", depth=Depth.quick))
    job.created_at = datetime.now(UTC) - timedelta(seconds=61)

    assert await store.get(job.id) is None


def test_daily_rate_limiter_blocks_fourth_request() -> None:
    limiter = DailyRateLimiter(limit=3)
    limiter.consume("127.0.0.1")
    limiter.consume("127.0.0.1")
    limiter.consume("127.0.0.1")

    with pytest.raises(RateLimitError):
        limiter.consume("127.0.0.1")
