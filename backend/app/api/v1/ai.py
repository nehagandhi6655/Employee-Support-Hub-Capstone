import logging
from time import perf_counter

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.ai_request_log import AIRequestLog
from app.models.user import User
from app.schemas.ai import AIAnswer, AIQuestion
from app.services.rag_service import answer_question

logger = logging.getLogger(__name__)

router = APIRouter(tags=["AI Assistant"])


@router.post(
    "/ask",
    response_model=AIAnswer,
    status_code=status.HTTP_200_OK,
)
def ask_ai(
    request: AIQuestion,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Answer an authenticated employee's policy question."""

    if not request.question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question cannot be empty.",
        )

    started = perf_counter()
    try:
        result = answer_question(request.question)
    except Exception:  # noqa: BLE001
        logger.exception("AI policy question failed")
        db.add(AIRequestLog(
            user_id=current_user.id,
            model_name=settings.gemini_model or "not-configured",
            request_type="policy_question",
            prompt_tokens=None,
            completion_tokens=None,
            latency_ms=round((perf_counter() - started) * 1000),
            retrieval_duration_ms=None,
            estimated_cost=None,
            success=False,
            error_message="AI retrieval or generation failed.",
        ))
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI assistant is temporarily unavailable. Please try again.",
        )

    metrics = result.pop("_metrics", {})
    db.add(AIRequestLog(
        user_id=current_user.id,
        model_name=metrics.get("model_name", settings.gemini_model or "not-configured"),
        request_type="policy_question",
        prompt_tokens=metrics.get("prompt_tokens"),
        completion_tokens=metrics.get("completion_tokens"),
        latency_ms=round((perf_counter() - started) * 1000),
        retrieval_duration_ms=metrics.get("retrieval_duration_ms"),
        estimated_cost=None,
        success=True,
        error_message=None,
    ))
    db.commit()

    return AIAnswer(**result)
