from app.db.bootstrap import seed_demo_data
from app.db.session import SessionLocal


if __name__ == "__main__":
    with SessionLocal() as session:
        seed_demo_data(session)
    print("Demo seed applied.")

