"""Offline evaluation metrics for ranked candidate-job pairs."""
import math

def precision_at_k(ranked_rows, k=5, relevance_threshold=2):
    top = ranked_rows[:k]
    if not top:
        return 0.0
    relevant = sum(1 for row in top if int(row["relevance"]) >= relevance_threshold)
    return relevant / k

def ndcg_at_k(ranked_rows, k=10):
    top = ranked_rows[:k]
    dcg = sum(
        (2 ** int(row["relevance"]) - 1) / math.log2(index + 2)
        for index, row in enumerate(top)
    )
    ideal = sorted((int(row["relevance"]) for row in ranked_rows), reverse=True)[:k]
    idcg = sum(
        (2 ** rel - 1) / math.log2(index + 2)
        for index, rel in enumerate(ideal)
    )
    return dcg / idcg if idcg else 0.0

def evaluate_by_job(rows, scorer):
    grouped = {}
    for row in rows:
        grouped.setdefault(row["job"]["job_id"], []).append(row)
    p_values, n_values = [], []
    for group in grouped.values():
        ranked = sorted(
            group,
            key=lambda row: scorer(row["candidate"], row["job"]),
            reverse=True,
        )
        p_values.append(precision_at_k(ranked, 5))
        n_values.append(ndcg_at_k(ranked, 10))
    return {
        "Precision@5": sum(p_values) / len(p_values) if p_values else 0.0,
        "NDCG@10": sum(n_values) / len(n_values) if n_values else 0.0,
    }
