from matcher.ranking.hybrid_matcher import score_candidate

def test_mandatory_skill_cap_applies_below_half():
    candidate = {
        "raw_skills": ["python"],
        "years_exp": 5,
        "resume_text": "Python developer with many software projects and backend experience.",
    }
    job = {
        "required_skills": ["python", "fastapi", "sql", "pytest"],
        "preferred_skills": ["docker"],
        "min_years_experience": 2,
        "description": "Python FastAPI backend developer using SQL and Pytest.",
    }
    result = score_candidate(candidate, job)
    assert result["mandatory_skill_coverage"] < 0.50
    assert result["mandatory_cap_applied"] is True
    assert result["score"] <= 55.0

def test_component_scores_are_within_zero_and_one_hundred():
    candidate = {
        "raw_skills": ["python", "fastapi", "sql", "pytest", "docker"],
        "years_exp": 3,
        "resume_text": "Built and deployed Python FastAPI REST APIs with SQL, Pytest and Docker.",
    }
    job = {
        "required_skills": ["python", "fastapi", "sql", "pytest"],
        "preferred_skills": ["docker", "aws"],
        "min_years_experience": 2,
        "description": "Build Python FastAPI REST APIs, write SQL queries, tests with Pytest and deploy with Docker.",
    }
    result = score_candidate(candidate, job)
    assert 0.0 <= result["score"] <= 100.0
    for value in result["component_breakdown"].values():
        assert 0.0 <= value <= 100.0

def test_matched_and_missing_required_skills_are_returned():
    candidate = {"raw_skills": ["python", "rest api"], "years_exp": 1, "resume_text": "Python REST API"}
    job = {"required_skills": ["python", "FastAPI"], "preferred_skills": [], "description": "Python FastAPI backend"}
    result = score_candidate(candidate, job)
    assert "python" in result["matched_required_skills"]
    assert "fastapi" in result["missing_required_skills"]
