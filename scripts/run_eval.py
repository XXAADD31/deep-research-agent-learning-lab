from __future__ import annotations

import argparse
import asyncio
import json
import re
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "deep-research-agent"))

from deep_research_agent.app import MissingConfigurationWorkflow, build_workflow  # noqa: E402
from deep_research_agent.models import Depth, ResearchRequest  # noqa: E402
from deep_research_agent.settings import Settings  # noqa: E402


def metrics(markdown: str, sources: list[dict[str, object]]) -> dict[str, object]:
    cited = {int(value) for value in re.findall(r"\[(\d+)\]", markdown)}
    valid = {value for value in cited if 1 <= value <= len(sources)}
    domains = {urlsplit(str(source["url"])).netloc for source in sources}
    return {
        "citation_validity": round(len(valid) / len(cited), 3) if cited else 0.0,
        "source_coverage": round(len(valid) / len(sources), 3) if sources else 0.0,
        "source_diversity": len(domains),
        "core_claim_coverage": None,
        "estimated_cost_usd": None,
    }


async def evaluate(limit: int) -> Path:
    settings = Settings.from_env()
    workflow = build_workflow(settings)
    if isinstance(workflow, MissingConfigurationWorkflow):
        raise SystemExit(
            "Configure OPENAI_API_KEY and TAVILY_API_KEY, or set DEMO_MODE=true before evaluation."
        )
    questions = json.loads((ROOT / "evals" / "questions.json").read_text(encoding="utf-8"))[:limit]
    output_dir = ROOT / "evals" / "results"
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output = output_dir / f"evaluation-{stamp}.jsonl"

    with output.open("w", encoding="utf-8") as handle:
        for item in questions:
            record: dict[str, object] = {
                "id": item["id"],
                "category": item["category"],
                "language": item["language"],
                "question": item["question"],
                "model": settings.research_model,
                "fast_model": settings.fast_model,
                "evaluated_at": datetime.now(UTC).isoformat(),
            }
            try:
                report = await workflow.run(
                    ResearchRequest(question=item["question"], depth=Depth.quick)
                )
                sources = [source.model_dump(mode="json") for source in report.sources]
                record.update(
                    {
                        "success": True,
                        "duration_ms": report.duration_ms,
                        "query_count": report.query_count,
                        "sources": sources,
                        "report": report.markdown,
                        "metrics": metrics(report.markdown, sources),
                    }
                )
            except Exception as exc:
                record.update({"success": False, "error": str(exc)[:500]})
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            print(f"{item['id']}: {'PASS' if record['success'] else 'FAIL'}")
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Deep Research evaluation set")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--quick", action="store_true", help="Run the first five questions")
    group.add_argument("--full", action="store_true", help="Run all twenty questions")
    args = parser.parse_args()
    output = asyncio.run(evaluate(5 if args.quick else 20))
    print(f"Results: {output}")


if __name__ == "__main__":
    main()
