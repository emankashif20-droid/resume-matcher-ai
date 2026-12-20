# Resume Matcher AI – Week 3 Task 1

## Features
- Explainable hybrid score using mandatory skills, preferred skills, TF-IDF cosine similarity, and experience alignment.
- Weights and mandatory-skill cap are loaded from `config/ranking.yaml`.
- CPU-only implementation using scikit-learn.
- Keyword-overlap baseline and offline Precision@5 / NDCG@10 comparison.
- Deterministic Pytest checks for the mandatory-skill cap and score bounds.

## Setup (Jupyter or terminal)
Run from the project root:

```bash
python -m pip install -r requirements.txt
```

If using Jupyter, run:

```python
%pip install -r requirements.txt
```

## Run tests

```bash
python -m pytest -q
```

Jupyter:

```python
!python -m pytest -q
```

## Run benchmark comparison

```bash
python scripts/compare_rankers.py
```

Jupyter:

```python
!python scripts/compare_rankers.py
```

## Golden benchmark
`data/evaluation/golden_v1.jsonl` contains 120 synthetic candidate-job pairs across Backend, AI/ML, Frontend, and Data roles. Labels are relevance grades from 0 to 3. The dataset is a starter synthetic benchmark and should be independently reviewed by two human reviewers before being described as human-validated.

## Freeze and verify checksum

Linux/macOS:

```bash
sha256sum data/evaluation/golden_v1.jsonl
```

Windows PowerShell:

```powershell
Get-FileHash data/evaluation/golden_v1.jsonl -Algorithm SHA256
```

Keep the final holdout labels separate from development/tuning data. Do not tune weights against the holdout set.

## Output contract
`score_candidate(candidate, job)` returns:
- `score`: final score from 0 to 100
- `matched_required_skills`
- `missing_required_skills`
- `component_breakdown`
- `mandatory_cap_applied`


## Week 3 Task 3 – FastAPI Microservice

### Install
```bash
python -m pip install -r requirements.txt
```

### Start the API (from the repository root)
```bash
PYTHONPATH=src uvicorn matcher.api.main:app --reload
```
On Windows PowerShell:
```powershell
$env:PYTHONPATH="src"; python -m uvicorn matcher.api.main:app --reload
```

- Health check: http://127.0.0.1:8000/healthz
- Swagger/OpenAPI: http://127.0.0.1:8000/docs
- Match endpoint: `POST http://127.0.0.1:8000/api/v1/match`

The service loads the validated ranking config and skill normalizer once through FastAPI lifespan. Requests reject more than 100 required/preferred skills, resume text above 50KB UTF-8, invalid experience values, and unknown fields with HTTP 422.

### Example curl
```bash
curl -X POST http://127.0.0.1:8000/api/v1/match \
  -H "Content-Type: application/json" \
  --data-binary @examples/match_request.json
```

### API tests
```bash
PYTHONPATH=src python -m pytest -q
```
Jupyter cell equivalents:
```python
%pip install -r requirements.txt
```
```python
import os
os.environ["PYTHONPATH"] = "src"
!python -m pytest -q
```
