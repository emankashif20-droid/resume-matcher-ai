"""CPU-friendly hybrid resume/job ranker."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DEFAULT_CONFIG = Path(__file__).resolve().parents[3] / "config" / "ranking.yaml"

ALIASES = {
    "rest api": "rest",
    "restful api": "rest",
    "rest apis": "rest",
    "fast api": "fastapi",
    "scikit learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "postgres": "postgresql",
    "js": "javascript",
    "reactjs": "react",
    "nodejs": "node.js",
    "ml": "machine learning",
    "natural language processing": "nlp",
    "continuous integration": "ci/cd",
}

def _load_config(config_path: str | Path | dict[str, Any] | None = None) -> dict[str, Any]:
    if isinstance(config_path, dict):
        data = config_path
    else:
        path = Path(config_path) if config_path else DEFAULT_CONFIG
        if path.suffix.lower() == ".json":
            data = json.loads(path.read_text(encoding="utf-8"))
        else:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
    weights = data["weights"]
    required = {
        "mandatory_skill_coverage",
        "preferred_skill_coverage",
        "text_similarity_cosine",
        "experience_alignment",
    }
    if set(weights) != required:
        raise ValueError("Config must define exactly the four ranking weights.")
    if any(float(v) < 0 for v in weights.values()):
        raise ValueError("Ranking weights cannot be negative.")
    if abs(sum(float(v) for v in weights.values()) - 1.0) > 1e-9:
        raise ValueError("Ranking weights must sum to 1.0.")
    return data

def _normalize_skill(skill: str) -> str:
    value = re.sub(r"\s+", " ", str(skill).strip().lower())
    return ALIASES.get(value, value)

def _skill_set(values: list[str] | None) -> set[str]:
    return {_normalize_skill(x) for x in (values or []) if str(x).strip()}

def _coverage(required: set[str], candidate: set[str]) -> float:
    if not required:
        return 1.0
    return len(required & candidate) / len(required)

def _experience_alignment(candidate_years: float, required_years: float) -> float:
    if required_years <= 0:
        return 1.0
    return min(max(candidate_years, 0.0) / required_years, 1.0)

def _text_similarity(candidate: dict, job: dict) -> float:
    resume = str(candidate.get("resume_text", "")).strip()
    description = str(job.get("description", "")).strip()
    if not resume or not description:
        return 0.0
    matrix = TfidfVectorizer(sublinear_tf=True, stop_words="english").fit_transform(
        [resume, description]
    )
    return float(cosine_similarity(matrix[0:1], matrix[1:2])[0, 0])

def score_candidate(
    candidate: dict,
    job: dict,
    config_path: str | Path | dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Return an explainable 0-100 score and skill-level evidence."""
    config = _load_config(config_path)
    candidate_skills = _skill_set(candidate.get("raw_skills", []))
    mandatory = _skill_set(job.get("required_skills", []))
    preferred = _skill_set(job.get("preferred_skills", []))

    mandatory_coverage = _coverage(mandatory, candidate_skills)
    preferred_coverage = _coverage(preferred, candidate_skills)
    similarity = _text_similarity(candidate, job)
    experience = _experience_alignment(
        float(candidate.get("years_exp", 0) or 0),
        float(job.get("min_years_experience", 0) or 0),
    )

    components = {
        "mandatory_skill_coverage": mandatory_coverage * 100.0,
        "preferred_skill_coverage": preferred_coverage * 100.0,
        "text_similarity_cosine": similarity * 100.0,
        "experience_alignment": experience * 100.0,
    }
    weights = config["weights"]
    final_score = sum(
        float(weights[name]) * components[name] for name in components
    )
    cap = config["mandatory_skill_cap"]
    capped = mandatory_coverage < float(cap["threshold"])
    if capped:
        final_score = min(final_score, float(cap["maximum_score"]))
    final_score = min(max(final_score, 0.0), 100.0)

    return {
        "score": round(final_score, 4),
        "matched_required_skills": sorted(mandatory & candidate_skills),
        "missing_required_skills": sorted(mandatory - candidate_skills),
        "component_breakdown": {
            key: round(min(max(value, 0.0), 100.0), 4)
            for key, value in components.items()
        },
        "mandatory_skill_coverage": round(mandatory_coverage, 4),
        "mandatory_cap_applied": capped,
    }
