from celery import Celery

from app.core.config import get_settings
from app.database import SessionLocal
from app.services.judge import judge_submission

settings = get_settings()

celery_app = Celery(
    "codejudge",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)


@celery_app.task(name="judge_submission_task")
def judge_submission_task(submission_id: int) -> int:
    db = SessionLocal()
    try:
        judge_submission(db, submission_id)
        return submission_id
    finally:
        db.close()
