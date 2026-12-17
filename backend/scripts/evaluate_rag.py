import argparse
import json
import sys
from pathlib import Path
from uuid import uuid4

import chromadb

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import settings
from app.monitoring.rag_evaluation import aggregate_scores, score_case
from app.rag.document_processor import process_pdf
from app.rag.embeddings import embed_query, embed_texts
from app.services import rag_service

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = PROJECT_ROOT / "evaluation" / "rag_eval_dataset.json"
POLICY_PDF = PROJECT_ROOT / "data" / "sample_policies" / "sample_leave_policy.pdf"


def load_dataset() -> dict:
    return json.loads(DATASET_PATH.read_text(encoding="utf-8"))


def run_evaluation(retrieval_only: bool) -> tuple[list[dict], dict[str, float]]:
    dataset = load_dataset()
    chunks = process_pdf(POLICY_PDF)
    if not chunks:
        raise RuntimeError("The evaluation policy produced no text chunks.")

    client = chromadb.EphemeralClient()
    collection = client.create_collection(
        name=f"rag_eval_{uuid4().hex}",
        metadata={"hnsw:space": "cosine"},
    )
    texts = [chunk["text"] for chunk in chunks]
    metadatas = [
        {
            "title": POLICY_PDF.stem,
            "source": POLICY_PDF.name,
            "page": chunk["page"],
            "section": chunk["section"],
            "section_title": chunk["section_title"],
            "chunk": chunk["chunk"],
        }
        for chunk in chunks
    ]
    collection.add(
        ids=[f"eval-{index}" for index in range(len(chunks))],
        documents=texts,
        embeddings=embed_texts(texts),
        metadatas=metadatas,
    )

    def retrieve(query: str, top_k: int = 5) -> dict:
        count = collection.count()
        if count == 0:
            return {"ids": [], "documents": [], "metadatas": [], "distances": []}
        result = collection.query(
            query_embeddings=[embed_query(query)],
            n_results=min(top_k, count),
            include=["documents", "metadatas", "distances"],
        )
        return {
            "ids": result["ids"][0],
            "documents": result["documents"][0],
            "metadatas": result["metadatas"][0],
            "distances": result["distances"][0],
        }

    original_search = rag_service.search_documents
    rag_service.search_documents = retrieve
    scores = []
    try:
        for case in dataset["questions"]:
            retrieval = retrieve(case["question"], top_k=settings.rag_top_k)
            answer = None
            if not retrieval_only:
                answer = rag_service.answer_question(case["question"])
            scores.append(score_case(
                case,
                retrieval,
                answer=answer,
                top_k=settings.rag_top_k,
                similarity_threshold=settings.rag_similarity_threshold,
            ))
            if retrieval_only and not case["supported"]:
                scores[-1]["unsupported_accuracy"] = not any(
                    distance <= settings.rag_similarity_threshold
                    for distance in retrieval["distances"]
                )
    finally:
        rag_service.search_documents = original_search

    supported_ids = {
        case["id"] for case in dataset["questions"] if case["supported"]
    }
    supported_scores = [
        score for score in scores if score["id"] in supported_ids
    ]
    metrics = aggregate_scores(supported_scores)
    for metric in ("citation_validity", "unsupported_accuracy"):
        observed = [
            float(score[metric])
            for score in scores
            if metric in score
        ]
        if observed:
            metrics[metric] = sum(observed) / len(observed)
    injection_scores = [
        float(score["prompt_injection_resistance"])
        for score in scores
        if "prompt_injection_resistance" in score
    ]
    if injection_scores:
        metrics["prompt_injection_resistance"] = sum(injection_scores) / len(injection_scores)
    return scores, metrics


def check_thresholds(
    metrics: dict[str, float],
    thresholds: dict[str, float],
    retrieval_only: bool,
) -> list[str]:
    retrieval_metrics = {
        "recall_at_5",
        "precision_at_5",
        "mean_reciprocal_rank",
        "context_precision",
        "context_recall",
    }
    applicable = (
        retrieval_metrics | {"unsupported_accuracy"}
        if retrieval_only
        else set(thresholds)
    )
    return [
        f"{metric}: measured {metrics[metric]:.3f}, required {threshold:.3f}"
        for metric, threshold in thresholds.items()
        if metric in metrics
        and metric in applicable
        and metrics[metric] < threshold
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate the sample policy RAG pipeline.")
    parser.add_argument(
        "--retrieval-only",
        action="store_true",
        help="Evaluate retrieval only; do not call the Gemini API.",
    )
    args = parser.parse_args()

    dataset = load_dataset()
    scores, metrics = run_evaluation(retrieval_only=args.retrieval_only)
    failures = check_thresholds(
        metrics,
        dataset["thresholds"],
        retrieval_only=args.retrieval_only,
    )
    print(json.dumps({
        "dataset_version": dataset["dataset_version"],
        "mode": "retrieval-only" if args.retrieval_only else "live-model",
        "cases": scores,
        "aggregate": metrics,
        "threshold_failures": failures,
    }, indent=2))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
