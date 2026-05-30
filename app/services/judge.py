import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple

from sqlalchemy.orm import Session

from app.models import Problem, Submission, SubmissionStatus


def normalize_output(value: str) -> str:
    return "\n".join(line.rstrip() for line in value.strip().splitlines())


def run_python_code(
    code: str, input_data: str, timeout_seconds: int
) -> Tuple[str, int, Optional[str]]:
    with tempfile.TemporaryDirectory(prefix="codejudge_") as temp_dir:
        file_path = Path(temp_dir) / "solution.py"
        file_path.write_text(code, encoding="utf-8")

        start = time.perf_counter()
        try:
            result = subprocess.run(
                [sys.executable, str(file_path)],
                input=input_data,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
            )
        except subprocess.TimeoutExpired:
            runtime_ms = int((time.perf_counter() - start) * 1000)
            return SubmissionStatus.time_limit_exceeded.value, runtime_ms, "Time limit exceeded"

        runtime_ms = int((time.perf_counter() - start) * 1000)
        if result.returncode != 0:
            return SubmissionStatus.runtime_error.value, runtime_ms, result.stderr[-1000:]

        return result.stdout, runtime_ms, None


def judge_submission(db: Session, submission_id: int) -> Submission:
    submission = db.get(Submission, submission_id)
    if submission is None:
        raise ValueError(f"Submission {submission_id} not found")

    problem = db.get(Problem, submission.problem_id)
    if problem is None:
        raise ValueError(f"Problem {submission.problem_id} not found")

    submission.status = SubmissionStatus.running.value
    db.commit()
    db.refresh(submission)

    max_runtime_ms = 0
    for case in problem.test_cases:
        output, runtime_ms, error = run_python_code(
            submission.code,
            case.input_data,
            problem.time_limit_seconds,
        )
        max_runtime_ms = max(max_runtime_ms, runtime_ms)

        if error:
            submission.status = output
            submission.error_message = error
            break

        if normalize_output(output) != normalize_output(case.expected_output):
            submission.status = SubmissionStatus.wrong_answer.value
            submission.error_message = (
                f"Expected {case.expected_output!r}, but got {output!r}"
            )
            break
    else:
        submission.status = SubmissionStatus.accepted.value
        submission.error_message = None

    submission.runtime_ms = max_runtime_ms
    submission.judged_at = datetime.utcnow()
    db.commit()
    db.refresh(submission)
    return submission
