"""Digital safety education modules, quizzes, and progress endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.governance import LearningModule, QuizResult
from app.models.user import User
from app.schemas.dashboard import QuizSubmitRequest
from app.security.dependencies import get_current_user

router = APIRouter(prefix="/learning", tags=["Digital Safety Learning"])


@router.get("/modules")
def list_learning_modules(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    modules = db.scalars(
        select(LearningModule)
        .where(LearningModule.is_published.is_(True))
        .order_by(LearningModule.order_index.asc())
    ).all()

    results = db.scalars(
        select(QuizResult).where(QuizResult.user_id == current_user.id)
    ).all()
    best_by_module: dict[str, tuple[float, bool]] = {}
    for res in results:
        prev = best_by_module.get(res.module_id)
        if not prev or res.score_percent > prev[0]:
            best_by_module[res.module_id] = (res.score_percent, res.passed)

    return [
        {
            "id": m.id,
            "slug": m.slug,
            "title": m.title,
            "topic": m.topic,
            "age_group": m.age_group,
            "summary": m.summary,
            "content_markdown": m.content_markdown,
            "order_index": m.order_index,
            "completed": best_by_module.get(m.id, (0.0, False))[1],
            "best_score": best_by_module[m.id][0] if m.id in best_by_module else None,
            "questions": [
                {
                    "id": q.id,
                    "question_text": q.question_text,
                    "options": q.options_json,
                    "order_index": q.order_index,
                }
                for q in sorted(m.questions, key=lambda x: x.order_index)
            ],
        }
        for m in modules
    ]


@router.post("/modules/{module_id}/quiz")
def submit_module_quiz(
    module_id: str,
    payload: QuizSubmitRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    module = db.get(LearningModule, module_id)
    if not module or not module.is_published:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Learning module not found.")

    questions = sorted(module.questions, key=lambda q: q.order_index)
    if not questions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No quiz questions configured.")

    correct = 0
    feedback = []
    for q in questions:
        chosen = payload.answers.get(q.id)
        is_correct = chosen == q.correct_option_index
        if is_correct:
            correct += 1
        feedback.append(
            {
                "question_id": q.id,
                "is_correct": is_correct,
                "explanation": q.explanation_text,
            }
        )

    score = round((correct / len(questions)) * 100.0, 1)
    passed = score >= 60.0

    db.add(
        QuizResult(
            user_id=current_user.id,
            module_id=module.id,
            score_percent=score,
            passed=passed,
        )
    )
    db.commit()

    return {
        "module_id": module.id,
        "score_percent": score,
        "passed": passed,
        "correct_count": correct,
        "total_questions": len(questions),
        "feedback": feedback,
    }
