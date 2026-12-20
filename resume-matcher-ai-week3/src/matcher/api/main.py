"""Validated FastAPI microservice for the hybrid resume matcher."""
from __future__ import annotations

from contextlib import asynccontextmanager
from uuid import uuid4
from time import perf_counter
from typing import Annotated

from fastapi import FastAPI, Request
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from matcher.ranking.hybrid_matcher import _load_config, _normalize_skill, score_candidate

MODEL_VERSION = "hybrid-v1.0"
Skill = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]


class MatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    candidate_resume: str = Field(min_length=1)
    candidate_years_exp: float = Field(ge=0, le=60, allow_inf_nan=False)
    job_title: str = Field(min_length=1, max_length=160)
    required_skills: list[Skill] = Field(max_length=100)
    preferred_skills: list[Skill] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def validate_resume_size(self):
        if len(self.candidate_resume.encode("utf-8")) > 50 * 1024:
            raise ValueError("candidate_resume must not exceed 50KB UTF-8")
        return self


class MatchResponse(BaseModel):
    score: float
    matched_required: list[str]
    missing_required: list[str]
    model_version: str
    latency_ms: float
    request_id: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load validated scoring configuration and normalizer once per process.
    app.state.matcher_config = _load_config()
    app.state.skill_normalizer = _normalize_skill
    app.state.model_version = MODEL_VERSION
    yield


app = FastAPI(
    title="Resume Matcher AI API",
    version=MODEL_VERSION,
    description="CPU-only hybrid resume/job matching service.",
    lifespan=lifespan,
)


@app.get("/healthz")
def healthz(request: Request):
    return {"status": "ok", "model_version": request.app.state.model_version}


@app.post("/api/v1/match", response_model=MatchResponse)
def match_resume(payload: MatchRequest, request: Request):
    started = perf_counter()
    candidate = {
        "resume_text": payload.candidate_resume,
        "years_exp": payload.candidate_years_exp,
        "raw_skills": [request.app.state.skill_normalizer(s) for s in (
            payload.required_skills + payload.preferred_skills
        ) if s.lower() in payload.candidate_resume.lower()],
    }
    # Include explicit skill mentions even when punctuation/case differs.
    resume_lower = payload.candidate_resume.lower()
    candidate["raw_skills"] = [
        request.app.state.skill_normalizer(skill)
        for skill in payload.required_skills + payload.preferred_skills
        if skill.lower() in resume_lower
    ]
    job = {
        "title": payload.job_title,
        "description": payload.job_title + " " + " ".join(payload.required_skills + payload.preferred_skills),
        "required_skills": payload.required_skills,
        "preferred_skills": payload.preferred_skills,
        "min_years_experience": 0,
    }
    result = score_candidate(candidate, job, request.app.state.matcher_config)
    elapsed = (perf_counter() - started) * 1000.0
    return MatchResponse(
        score=result["score"],
        matched_required=result["matched_required_skills"],
        missing_required=result["missing_required_skills"],
        model_version=request.app.state.model_version,
        latency_ms=round(elapsed, 3),
        request_id=f"req_{uuid4().hex[:12]}",
    )
