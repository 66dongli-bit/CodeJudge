from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Submission, SubmissionStatus, User
from app.schemas import LeaderboardItem

router = APIRouter(prefix="/leaderboard", tags=["leaderboard"])


@router.get("", response_model=list[LeaderboardItem])
def leaderboard(db: Session = Depends(get_db)) -> list[LeaderboardItem]:
    accepted_count = func.sum(
        case((Submission.status == SubmissionStatus.accepted.value, 1), else_=0)
    ).label("accepted_count")

    rows = db.execute(
        select(
            User.id.label("user_id"),
            User.username,
            accepted_count,
            func.count(Submission.id).label("submission_count"),
        )
        .join(Submission, Submission.user_id == User.id, isouter=True)
        .group_by(User.id)
        .order_by(accepted_count.desc(), func.count(Submission.id).asc())
        .limit(20)
    ).all()

    return [
        LeaderboardItem(
            user_id=row.user_id,
            username=row.username,
            accepted_count=int(row.accepted_count or 0),
            submission_count=int(row.submission_count or 0),
        )
        for row in rows
    ]
