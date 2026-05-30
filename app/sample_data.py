from app.core.security import get_password_hash
from app.database import Base, SessionLocal, engine
from app.models import Problem, TestCase, User


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == "admin").first()
        if admin is None:
            admin = User(
                username="admin",
                email="admin@example.com",
                hashed_password=get_password_hash("admin123"),
                is_admin=True,
            )
            db.add(admin)

        problem = db.query(Problem).filter(Problem.title == "A+B Problem").first()
        if problem is None:
            problem = Problem(
                title="A+B Problem",
                description="Read two integers and print their sum.",
                difficulty="Easy",
                tags="math,basic",
                time_limit_seconds=3,
            )
            problem.test_cases = [
                TestCase(input_data="1 2\n", expected_output="3\n", is_sample=True),
                TestCase(input_data="10 25\n", expected_output="35\n"),
            ]
            db.add(problem)

        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed()
    print("Seed data created. Admin username: admin, password: admin123")
