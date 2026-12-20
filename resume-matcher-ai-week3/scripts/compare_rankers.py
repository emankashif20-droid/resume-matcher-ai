"""Run: python scripts/compare_rankers.py"""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from matcher.ranking.baseline import score_keyword_overlap
from matcher.ranking.hybrid_matcher import score_candidate
from matcher.evaluation import evaluate_by_job

DATA = ROOT / "data" / "evaluation" / "golden_v1.jsonl"

def main():
    rows = [json.loads(line) for line in DATA.read_text(encoding="utf-8").splitlines() if line.strip()]
    baseline = evaluate_by_job(
        rows, lambda candidate, job: score_keyword_overlap(candidate, job)
    )
    hybrid = evaluate_by_job(
        rows, lambda candidate, job: score_candidate(candidate, job)["score"]
    )
    print(f"Benchmark: {DATA.name} ({len(rows)} pairs)")
    print("| Ranker | Precision@5 | NDCG@10 |")
    print("|---|---:|---:|")
    for name, result in [("Keyword baseline", baseline), ("Hybrid matcher", hybrid)]:
        print(f"| {name} | {result['Precision@5']:.4f} | {result['NDCG@10']:.4f} |")

if __name__ == "__main__":
    main()
