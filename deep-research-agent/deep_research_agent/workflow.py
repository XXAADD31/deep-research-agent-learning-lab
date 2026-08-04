from __future__ import annotations

import asyncio
import inspect
import time
from collections.abc import Awaitable, Callable
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx

from deep_research_agent.models import (
    Evidence,
    ResearchReport,
    ResearchRequest,
    ResearchState,
)
from deep_research_agent.providers import LLMProvider, SearchProvider
from deep_research_agent.security import prepare_untrusted_content

ProgressCallback = Callable[[str, int], None | Awaitable[None]]


async def _notify(callback: ProgressCallback | None, stage: str, progress: int) -> None:
    if callback is None:
        return
    result = callback(stage, progress)
    if inspect.isawaitable(result):
        await result


def canonical_url(url: str) -> str:
    parts = urlsplit(url)
    clean_query = urlencode(
        [
            (key, value)
        for key, value in parse_qsl(parts.query, keep_blank_values=True)
        if not key.lower().startswith("utm_")
        ]
    )
    return urlunsplit(
        (parts.scheme.lower(), parts.netloc.lower(), parts.path.rstrip("/"), clean_query, "")
    )


def deduplicate_evidence(items: list[Evidence]) -> list[Evidence]:
    selected: dict[str, Evidence] = {}
    for item in items:
        key = canonical_url(item.url)
        existing = selected.get(key)
        if existing is None or item.score > existing.score:
            selected[key] = item
    return sorted(selected.values(), key=lambda item: item.score, reverse=True)


class ResearchWorkflow:
    def __init__(
        self,
        *,
        llm: LLMProvider,
        search: SearchProvider,
        search_timeout_seconds: int = 30,
        search_concurrency: int = 3,
    ) -> None:
        self.llm = llm
        self.search = search
        self.search_timeout_seconds = search_timeout_seconds
        self.search_concurrency = search_concurrency

    async def _search_queries(self, queries: list[str], max_results: int) -> list[Evidence]:
        semaphore = asyncio.Semaphore(self.search_concurrency)

        async def one(query: str) -> list[Evidence]:
            async with semaphore:
                try:
                    return await asyncio.wait_for(
                        self.search.search(query, max_results),
                        timeout=self.search_timeout_seconds,
                    )
                except (TimeoutError, httpx.HTTPError):
                    return []

        batches = await asyncio.gather(*(one(query) for query in queries))
        return [item for batch in batches for item in batch]

    async def run(
        self,
        request: ResearchRequest,
        on_progress: ProgressCallback | None = None,
    ) -> ResearchReport:
        started = time.perf_counter()
        state = ResearchState(request=request)
        await _notify(on_progress, "planning", 5)
        state.plan = await self.llm.create_plan(request.question, request.depth.max_queries)
        initial_queries = state.plan.queries[: request.depth.max_queries]

        await _notify(on_progress, "searching", 20)
        state.evidence = await self._search_queries(initial_queries, request.depth.max_sources)
        state.evidence = deduplicate_evidence(state.evidence)
        if not state.evidence:
            raise RuntimeError("No usable evidence was found for this question")

        await _notify(on_progress, "reflecting", 60)
        remaining_queries = request.depth.max_queries - len(initial_queries)
        if remaining_queries > 0:
            state.reflection_query = await self.llm.reflect(request.question, state.evidence)
            if state.reflection_query:
                extra = await self._search_queries(
                    [state.reflection_query], request.depth.max_sources
                )
                state.evidence = deduplicate_evidence([*state.evidence, *extra])

        state.evidence = [
            item.model_copy(update={"content": prepare_untrusted_content(item.content)})
            for item in state.evidence[: request.depth.max_sources]
        ]
        await _notify(on_progress, "writing", 80)
        draft = await self.llm.create_report(request.question, state.evidence)
        markdown = draft.markdown
        if "## Sources" not in markdown:
            source_lines = [
                f"[{index}] [{item.title}]({item.url})"
                for index, item in enumerate(state.evidence, 1)
            ]
            markdown = f"{markdown.rstrip()}\n\n## Sources\n" + "\n".join(source_lines)
        state.report = ResearchReport(
            **draft.model_dump(exclude={"markdown"}),
            markdown=markdown,
            sources=state.evidence,
            query_count=len(initial_queries) + int(bool(state.reflection_query)),
            duration_ms=int((time.perf_counter() - started) * 1000),
        )
        await _notify(on_progress, "completed", 100)
        return state.report
