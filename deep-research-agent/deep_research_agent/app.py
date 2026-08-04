from __future__ import annotations

import asyncio
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from deep_research_agent.models import JobStatus, ResearchRequest, SubmitResponse
from deep_research_agent.providers import (
    DemoLLMProvider,
    DemoSearchProvider,
    OpenAILLMProvider,
    TavilySearchProvider,
)
from deep_research_agent.settings import Settings
from deep_research_agent.store import DailyRateLimiter, JobStore, RateLimitError
from deep_research_agent.workflow import ResearchWorkflow


class MissingConfigurationWorkflow:
    async def run(self, request: ResearchRequest, on_progress=None):
        raise RuntimeError(
            "Provider credentials are not configured. Set OPENAI_API_KEY and TAVILY_API_KEY, "
            "or set DEMO_MODE=true for credential-free demonstration data."
        )


def build_workflow(settings: Settings) -> ResearchWorkflow | MissingConfigurationWorkflow:
    if settings.demo_mode:
        return ResearchWorkflow(llm=DemoLLMProvider(), search=DemoSearchProvider())
    if settings.openai_api_key and settings.tavily_api_key:
        return ResearchWorkflow(
            llm=OpenAILLMProvider(
                settings.openai_api_key,
                research_model=settings.research_model,
                fast_model=settings.fast_model,
            ),
            search=TavilySearchProvider(
                settings.tavily_api_key,
                timeout_seconds=min(settings.request_timeout_seconds, 30),
            ),
        )
    return MissingConfigurationWorkflow()


def create_app(
    *,
    workflow: ResearchWorkflow | MissingConfigurationWorkflow | None = None,
    settings: Settings | None = None,
) -> FastAPI:
    active_settings = settings or Settings.from_env()
    active_workflow = workflow or build_workflow(active_settings)
    store = JobStore(ttl_seconds=active_settings.job_ttl_seconds)
    limiter = DailyRateLimiter(limit=active_settings.daily_requests_per_ip)
    semaphore = asyncio.Semaphore(active_settings.max_concurrent_research)
    static_dir = Path(__file__).with_name("static")

    app = FastAPI(
        title="Deep Research Agent",
        version="0.1.0",
        description="A portfolio project for evidence-grounded research workflows.",
    )
    app.mount("/static", StaticFiles(directory=static_dir), name="static")
    app.state.background_tasks = set()

    @app.get("/", include_in_schema=False)
    async def home() -> FileResponse:
        return FileResponse(static_dir / "index.html")

    @app.get("/health")
    async def health() -> dict[str, object]:
        configured = not isinstance(active_workflow, MissingConfigurationWorkflow)
        return {
            "status": "ok",
            "provider_ready": configured,
            "demo_mode": active_settings.demo_mode,
        }

    async def run_job(job_id: str, request: ResearchRequest) -> None:
        try:
            async with semaphore:
                report = await asyncio.wait_for(
                    active_workflow.run(
                        request,
                        on_progress=lambda stage, progress: store.progress(
                            job_id, stage, progress
                        ),
                    ),
                    timeout=active_settings.request_timeout_seconds,
                )
            await store.complete(job_id, report)
        except TimeoutError:
            await store.fail(job_id, "Research timed out before completion")
        except Exception as exc:  # Convert provider failures into a bounded public error.
            await store.fail(job_id, str(exc)[:500])

    @app.post(
        "/api/research",
        response_model=SubmitResponse,
        status_code=status.HTTP_202_ACCEPTED,
    )
    async def submit_research(payload: ResearchRequest, request: Request) -> SubmitResponse:
        client_id = request.client.host if request.client else "unknown"
        try:
            limiter.consume(client_id)
        except RateLimitError as exc:
            raise HTTPException(status_code=429, detail=str(exc)) from exc
        job = await store.create(payload)
        task = asyncio.create_task(run_job(job.id, payload))
        app.state.background_tasks.add(task)
        task.add_done_callback(app.state.background_tasks.discard)
        return SubmitResponse(research_id=job.id)

    @app.get("/api/research/{research_id}")
    async def research_status(research_id: str) -> dict[str, object]:
        job = await store.get(research_id)
        if job is None:
            raise HTTPException(status_code=404, detail="Research job not found or expired")
        return job.model_dump(mode="json")

    @app.get("/api/research/{research_id}/events")
    async def research_events(research_id: str) -> StreamingResponse:
        if await store.get(research_id) is None:
            raise HTTPException(status_code=404, detail="Research job not found or expired")

        async def stream():
            sent = 0
            while True:
                job = await store.get(research_id)
                if job is None:
                    yield "event: expired\ndata: {}\n\n"
                    return
                while sent < len(job.events):
                    event = job.events[sent]
                    sent += 1
                    yield f"event: progress\ndata: {event.model_dump_json()}\n\n"
                if job.status in {JobStatus.completed, JobStatus.failed}:
                    data = json.dumps(job.model_dump(mode="json"), ensure_ascii=False)
                    yield f"event: {job.status.value}\ndata: {data}\n\n"
                    return
                yield ": keep-alive\n\n"
                await asyncio.sleep(0.05)

        return StreamingResponse(
            stream(),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    return app


app = create_app()
