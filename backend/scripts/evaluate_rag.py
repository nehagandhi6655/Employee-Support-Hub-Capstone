import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import settings
from app.monitoring.rag_evaluation import aggregate_scores, score_case
from app.rag.vector_store import search_documents
from app.services.rag_service import answer_question

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "evaluation" / "rag_eval_dataset.json"


def load_dataset() -> dict:
    return json.loads(DATASET_PATH.read_text(encoding="utf-8"))


def run_evaluation(live_model: bool) -> tuple[list[dict], dict[str, float]]:
    dataset = load_dataset()
    scores = []
    for case in dataset["questions"]:
        retrieval = search_documents(case["question"], top_k=settings.rag_top_k)
        answer = answer_question(case["question"]) if live_model else None
        score = score_case(
            case,
            retrieval,
            answer=answer,
            top_k=settings.rag_top_k,
        )
        if answer is None and not case["supported"]:
            score["unsupported_accuracy"] = not retrieval["documents"]
        scores.append(score)

    metrics = aggregate_scores(scores)
    return scores, metrics


def check_thresholds(
    metrics: dict[str, float],
    thresholds: dict[str, float],
    live_model: bool,
) -> list[str]:
    retrieval_metrics = {
        "recall_at_5",
        "precision_at_5",
        "mean_reciprocal_rank",
        "context_precision",
        "context_recall",
    }
    applicable = set(thresholds) if live_model else retrieval_metrics | {"unsupported_accuracy"}
    return [
        f"{metric}: measured {metrics[metric]:.3f}, required {threshold:.3f}"
        for metric, threshold in thresholds.items()
        if metric in metrics and metric in applicable and metrics[metric] < threshold
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Evaluate policy retrieval against the configured PostgreSQL database."
    )
    parser.add_argument(
        "--live-model",
        action="store_true",
        help="Also generate answers through Groq.",
    )
    args = parser.parse_args()

    dataset = load_dataset()
    scores, metrics = run_evaluation(live_model=args.live_model)
    failures = check_thresholds(metrics, dataset["thresholds"], args.live_model)
    print(json.dumps({
        "dataset_version": dataset["dataset_version"],
        "mode": "live-groq" if args.live_model else "retrieval-only",
        "cases": scores,
        "aggregate": metrics,
        "threshold_failures": failures,
    }, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
