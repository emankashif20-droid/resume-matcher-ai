import pytest
from fastapi.testclient import TestClient
from matcher.api.main import app

@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_healthz(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model_version": "hybrid-v1.0"}


def test_valid_match_response_contract(client):
    response = client.post("/api/v1/match", json={
        "candidate_resume": "BSCS graduate with Python, FastAPI, SQL and Git projects.",
        "candidate_years_exp": 1.5,
        "job_title": "Junior AI Engineer",
        "required_skills": ["python", "fastapi", "sql", "docker"],
        "preferred_skills": ["pytest", "redis"],
    })
    assert response.status_code == 200
    body = response.json()
    assert 0 <= body["score"] <= 100
    assert set(body["matched_required"]) == {"python", "fastapi", "sql"}
    assert body["missing_required"] == ["docker"]
    assert body["model_version"] == "hybrid-v1.0"
    assert body["latency_ms"] >= 0
    assert body["request_id"].startswith("req_")


def test_rejects_more_than_100_skills(client):
    payload = {
        "candidate_resume": "Python developer",
        "candidate_years_exp": 1,
        "job_title": "Backend Engineer",
        "required_skills": [f"skill{i}" for i in range(101)],
        "preferred_skills": [],
    }
    assert client.post("/api/v1/match", json=payload).status_code == 422


def test_rejects_resume_over_50kb(client):
    payload = {
        "candidate_resume": "x" * (50 * 1024 + 1),
        "candidate_years_exp": 1,
        "job_title": "Backend Engineer",
        "required_skills": ["python"],
        "preferred_skills": [],
    }
    assert client.post("/api/v1/match", json=payload).status_code == 422


def test_rejects_invalid_fields_and_extra_keys(client):
    payload = {
        "candidate_resume": "Python developer",
        "candidate_years_exp": -1,
        "job_title": "Backend Engineer",
        "required_skills": ["python"],
        "unexpected": True,
    }
    assert client.post("/api/v1/match", json=payload).status_code == 422
