from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from statistics import mean
from typing import Any, Dict, List, Optional

from loguru import logger
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings
from backend.app.db.models import ChatSession, EvalRun
from backend.app.eval.metrics import EvalMetrics, compute_metrics
from backend.app.rag.agent import AgentOrchestrator, log_query_event


class EvaluationPipeline:
    """Offline pipeline that replays a set of question/answer pairs."""

    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()

    async def run(self, name: Optional[str] = None) -> EvalRun:
        dataset = self._load_dataset(self.settings.eval_dataset_path)
        eval_run = EvalRun(name=name or f"eval-{datetime.utcnow().isoformat()}", status="running", config={"size": len(dataset)})
        self.db.add(eval_run)
        self.db.commit()
        self.db.refresh(eval_run)

        orchestrator = AgentOrchestrator(self.db)
        per_case_results: List[Dict[str, Any]] = []
        metric_buffer: List[EvalMetrics] = []

        for case in dataset:
            chat_session = ChatSession(
                title=f"Eval session - {case.get('name', 'case')}",
                document_scope={"document_ids": case.get("document_ids")},
            )
            self.db.add(chat_session)
            self.db.commit()
            self.db.refresh(chat_session)

            agent_answer, retrieved_context = await orchestrator.run(
                chat_session=chat_session,
                query=case["question"],
                document_ids=case.get("document_ids"),
            )
            log_query_event(
                self.db,
                chat_session=chat_session,
                user_query=case["question"],
                agent_answer=agent_answer,
                retrieved_context=retrieved_context,
            )

            metrics = compute_metrics(
                answer=agent_answer.answer,
                expected_answer=case.get("expected_answer", ""),
                retrieved_chunks=agent_answer.citations,
                ground_truth_doc_ids=case.get("ground_truth_doc_ids"),
            )
            metric_buffer.append(metrics)
            per_case_results.append({"case": case, "metrics": metrics.__dict__, "answer": agent_answer.answer})

        aggregate = {
            "answer_similarity": mean(m.answer_similarity for m in metric_buffer) if metric_buffer else 0.0,
            "citation_accuracy": mean(m.citation_accuracy for m in metric_buffer) if metric_buffer else 0.0,
            "context_recall": mean(m.context_recall for m in metric_buffer) if metric_buffer else 0.0,
        }

        eval_run.results = {"cases": per_case_results, "aggregate": aggregate}
        eval_run.status = "completed"
        self.db.commit()
        self.db.refresh(eval_run)
        logger.info("Evaluation run %s completed", eval_run.id)
        return eval_run

    def _load_dataset(self, path: Path) -> List[dict]:
        if not path.exists():
            logger.warning("Evaluation dataset not found at %s. Using empty dataset.", path)
            return []
        return json.loads(path.read_text())
