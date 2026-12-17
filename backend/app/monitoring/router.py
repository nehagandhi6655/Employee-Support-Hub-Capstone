from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.ai_request_log import AIRequestLog
from app.models.user import User

router = APIRouter(prefix="/monitoring", tags=["Monitoring"])


@router.get("/ai")
def get_ai_monitoring(
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    """Return aggregate AI request telemetry without prompt or answer text."""
    total = db.scalar(select(func.count()).select_from(AIRequestLog)) or 0
    succeeded = db.scalar(
        select(func.count())
        .select_from(AIRequestLog)
        .where(AIRequestLog.success.is_(True))
    ) or 0
    failed = db.scalar(
        select(func.count())
        .select_from(AIRequestLog)
        .where(AIRequestLog.success.is_(False))
    ) or 0
    average_latency = db.scalar(select(func.avg(AIRequestLog.latency_ms)))
    average_retrieval = db.scalar(
        select(func.avg(AIRequestLog.retrieval_duration_ms))
    )
    token_requests = db.scalar(
        select(func.count())
        .select_from(AIRequestLog)
        .where(
            AIRequestLog.prompt_tokens.is_not(None),
            AIRequestLog.completion_tokens.is_not(None),
        )
    ) or 0
    input_tokens = (
        db.scalar(select(func.sum(AIRequestLog.prompt_tokens)))
        if token_requests
        else None
    )
    output_tokens = (
        db.scalar(select(func.sum(AIRequestLog.completion_tokens)))
        if token_requests
        else None
    )
    cost_requests = db.scalar(
        select(func.count())
        .select_from(AIRequestLog)
        .where(AIRequestLog.estimated_cost.is_not(None))
    ) or 0
    estimated_cost = (
        db.scalar(select(func.sum(AIRequestLog.estimated_cost)))
        if cost_requests
        else None
    )
    recent = db.scalars(
        select(AIRequestLog)
        .order_by(AIRequestLog.created_at.desc(), AIRequestLog.id.desc())
        .limit(10)
    ).all()

    return {
        "total_requests": total,
        "successful_requests": succeeded,
        "failed_requests": failed,
        "average_latency_ms": round(average_latency) if average_latency is not None else None,
        "average_retrieval_duration_ms": (
            round(average_retrieval) if average_retrieval is not None else None
        ),
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "token_usage_requests": token_requests,
        "estimated_cost": (
            float(estimated_cost) if estimated_cost is not None else None
        ),
        "cost_requests": cost_requests,
        "recent_requests": [
            {
                "id": entry.id,
                "model_name": entry.model_name,
                "request_type": entry.request_type,
                "latency_ms": entry.latency_ms,
                "retrieval_duration_ms": entry.retrieval_duration_ms,
                "prompt_tokens": entry.prompt_tokens,
                "completion_tokens": entry.completion_tokens,
                "estimated_cost": (
                    float(entry.estimated_cost)
                    if entry.estimated_cost is not None
                    else None
                ),
                "success": entry.success,
                "created_at": entry.created_at,
            }
            for entry in recent
        ],
    }
