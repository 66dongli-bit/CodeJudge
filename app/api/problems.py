from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.dependencies import require_admin
from app.models import Problem, Submission, TestCase, User
from app.schemas import ProblemCreate, ProblemListItem, ProblemRead, ProblemUpdate

router = APIRouter(prefix="/problems", tags=["problems"])


@router.post("", response_model=ProblemRead, status_code=status.HTTP_201_CREATED)
def create_problem(
    payload: ProblemCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Problem:
    problem = Problem(
        title=payload.title,
        description=payload.description,
        difficulty=payload.difficulty,
        tags=payload.tags,
        time_limit_seconds=payload.time_limit_seconds,
    )
    problem.test_cases = [
        TestCase(
            input_data=case.input_data,
            expected_output=case.expected_output,
            is_sample=case.is_sample,
        )
        for case in payload.test_cases
    ]
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return problem


@router.get("", response_model=list[ProblemListItem])
def list_problems(db: Session = Depends(get_db)) -> list[Problem]:
    return list(db.scalars(select(Problem).order_by(Problem.id.desc())).all())


@router.get("/{problem_id}", response_model=ProblemRead)
def read_problem(problem_id: int, db: Session = Depends(get_db)) -> Problem:
    problem = db.scalar(
        select(Problem)
        .where(Problem.id == problem_id)
        .options(selectinload(Problem.test_cases))
    )
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem


@router.put("/{problem_id}", response_model=ProblemRead)
def update_problem(
    problem_id: int,
    payload: ProblemUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Problem:
    problem = db.scalar(
        select(Problem)
        .where(Problem.id == problem_id)
        .options(selectinload(Problem.test_cases))
    )
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")

    data = payload.model_dump(exclude_unset=True)
    test_cases = data.pop("test_cases", None)
    for key, value in data.items():
        setattr(problem, key, value)

    if test_cases is not None:
        problem.test_cases = [
            TestCase(
                input_data=case["input_data"],
                expected_output=case["expected_output"],
                is_sample=case.get("is_sample", False),
            )
            for case in test_cases
        ]

    db.commit()
    db.refresh(problem)
    return problem


@router.delete("/{problem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_problem(
    problem_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> None:
    problem = db.get(Problem, problem_id)
    if problem is None:
        raise HTTPException(status_code=404, detail="Problem not found")
    if db.query(Submission).filter(Submission.problem_id == problem_id).count() > 0:
        raise HTTPException(
            status_code=400,
            detail="Problem has submissions and cannot be deleted",
        )

    db.delete(problem)
    db.commit()
    return None
