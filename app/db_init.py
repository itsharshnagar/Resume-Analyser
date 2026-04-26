import os

from sqlalchemy.orm import Session

from app.auth import get_password_hash
from app.database import Base, engine
from app.models import ChatSession, ResumeUpload, User


def init_db():
    Base.metadata.create_all(bind=engine)

    db = Session(bind=engine)
    try:
        seed_demo_user(db)
        backfill_resume_chats(db)
    finally:
        db.close()


def seed_demo_user(db: Session):
    if os.getenv("ENABLE_DEMO_USER", "false").lower() != "true":
        return

    username = os.getenv("DEMO_USERNAME", "gaurav")
    password = os.getenv("DEMO_PASSWORD")
    if not password:
        raise RuntimeError("DEMO_PASSWORD is required when ENABLE_DEMO_USER=true")

    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        return

    user = User(
        username=username,
        hashed_password=get_password_hash(password),
    )
    db.add(user)
    db.commit()


def backfill_resume_chats(db: Session):
    resumes = db.query(ResumeUpload).all()
    for resume in resumes:
        existing_chat = db.query(ChatSession).filter(ChatSession.resume_id == resume.id).first()
        if existing_chat:
            continue

        db.add(
            ChatSession(
                user_id=resume.user_id,
                resume_id=resume.id,
                title=resume.original_filename,
                created_at=resume.uploaded_at,
                updated_at=resume.uploaded_at,
            )
        )

    db.commit()
