from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.db.models import EvalRun
from backend.app.db.session import get_db
from backend.app.eval.eval_pipeline import EvaluationPipeline
from backend.app.schemas.eval import EvalRunListResponse, EvalRunSchema, EvalTriggerRequest

router = APIRouter(prefix="/eval", tags=["evaluation"])


@router.get("/runs", response_model=EvalRunListResponse)
def list_runs(db: Session = Depends(get_db)) -> EvalRunListResponse:
    runs = db.execute(select(EvalRun).order_by(EvalRun.created_at.desc())).scalars().all()
    return EvalRunListResponse(items=runs)


@router.post("/run", response_model=EvalRunSchema)
async def trigger_eval(payload: EvalTriggerRequest, db: Session = Depends(get_db)) -> EvalRunSchema:
    pipeline = EvaluationPipeline(db)
    eval_run = await pipeline.run(name=payload.name)
    return eval_run
