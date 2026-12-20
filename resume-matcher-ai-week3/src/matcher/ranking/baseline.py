"""Simple keyword-overlap baseline used for offline comparison."""
from .hybrid_matcher import _normalize_skill, _skill_set

def score_keyword_overlap(candidate: dict, job: dict) -> float:
    required = _skill_set(job.get("required_skills", []))
    preferred = _skill_set(job.get("preferred_skills", []))
    candidate_skills = _skill_set(candidate.get("raw_skills", []))
    all_skills = required | preferred
    if not all_skills:
        return 0.0
    return 100.0 * len(all_skills & candidate_skills) / len(all_skills)
