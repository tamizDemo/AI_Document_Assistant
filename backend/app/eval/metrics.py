from __future__ import annotations

from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import List, Optional


@dataclass
class EvalMetrics:
    answer_similarity: float
    citation_accuracy: float
    context_recall: float


def text_similarity(pred: str, target: str) -> float:
    return SequenceMatcher(None, pred, target).ratio()


def compute_metrics(
    *, answer: str, expected_answer: str, retrieved_chunks: List[dict], ground_truth_doc_ids: Optional[List[str]] = None
) -> EvalMetrics:
    answer_sim = text_similarity(answer, expected_answer)

    if ground_truth_doc_ids:
        cited_ids = {c.get("document_id") for c in retrieved_chunks if c.get("document_id")}
        citation_accuracy = len(cited_ids & set(ground_truth_doc_ids)) / max(len(ground_truth_doc_ids), 1)
    else:
        citation_accuracy = 0.0

    context_recall = 1.0 if retrieved_chunks else 0.0
    return EvalMetrics(answer_similarity=answer_sim, citation_accuracy=citation_accuracy, context_recall=context_recall)
