from __future__ import annotations

import os

from dotenv import load_dotenv
from pydantic import BaseModel, Field


class Settings(BaseModel):
    openai_api_key: str = ""
    tavily_api_key: str = ""
    research_model: str = "gpt-5"
    fast_model: str = "gpt-5-mini"
    demo_mode: bool = False
    max_concurrent_research: int = Field(default=2, ge=1, le=10)
    daily_requests_per_ip: int = Field(default=3, ge=1, le=100)
    job_ttl_seconds: int = Field(default=1800, ge=60, le=86400)
    request_timeout_seconds: int = Field(default=120, ge=10, le=600)

    @classmethod
    def from_env(cls) -> Settings:
        load_dotenv()
        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            tavily_api_key=os.getenv("TAVILY_API_KEY", ""),
            research_model=os.getenv("RESEARCH_MODEL", "gpt-5"),
            fast_model=os.getenv("FAST_MODEL", "gpt-5-mini"),
            demo_mode=os.getenv("DEMO_MODE", "false").lower() == "true",
            max_concurrent_research=int(os.getenv("MAX_CONCURRENT_RESEARCH", "2")),
            daily_requests_per_ip=int(os.getenv("DAILY_REQUESTS_PER_IP", "3")),
            job_ttl_seconds=int(os.getenv("JOB_TTL_SECONDS", "1800")),
            request_timeout_seconds=int(os.getenv("REQUEST_TIMEOUT_SECONDS", "120")),
        )
