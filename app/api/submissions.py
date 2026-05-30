from fastapi import APIRouter, Depends, HTTPException, status
import redis
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Problem, Submission, User
from app.schemas import SubmissionCreate, SubmissionRead
from app.services.judge import judge_submission
from app.services.limiter import submission_rate_limiter
from app.services.tasks import judge_submission_task

router = APIRouter(prefix="/submissions", tags=["submissions"])


def celery_broker_available() -> bool:
    settings = get_settings()
    try:
        client = redis.Redis.from_url(
            settings.celery_broker_url,
            socket_connect_timeout=0.3,
            socket_timeout=0.3,
        )
        return bool(client.ping())
    except redis.RedisError:
        return False


@router.post("", response_model=SubmissionRead, status_code=status.HTTP_202_ACCEPTED)
def create_submission(
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Submission:
    problem = db.get(Problem, payload.problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")

    if not submission_rate_limiter.allow(current_user.id):
        raise HTTPException(status_code=429, detail="Too many submissions, please retry later")

    submission = Submission(
        user_id=current_user.id,
        problem_id=payload.problem_id,
        language=payload.language,
        code=payload.code,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    settings = get_settings()
    if settings.use_celery and celery_broker_available():
        task = judge_submission_task.delay(submission.id)
        submission.celery_task_id = task.id
        db.commit()
        db.refresh(submission)
    else:
        judge_submission(db, submission.id)

    return submission


@router.get("/{submission_id}", response_model=SubmissionRead)
def read_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Submission:
    submission = db.scalar(select(Submission).where(Submission.id == submission_id))
    if submission is None:
        raise HTTPException(status_code=404, detail="Submission not found")

    if submission.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Cannot read other user's submission")

    return submission


@router.get("", response_model=list[SubmissionRead])
def list_my_submissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[Submission]:
    return list(
        db.scalars(
            select(Submission)
            .where(Submission.user_id == current_user.id)
            .order_by(Submission.id.desc())
        ).all()
    )
