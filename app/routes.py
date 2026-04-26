from pathlib import Path
from uuid import uuid4
from datetime import datetime

from fastapi import APIRouter, UploadFile, File
from fastapi.responses import FileResponse
import shutil
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.documents import create_document, wants_document
from app.models import ChatMessage, ChatSession, ResumeUpload, User
from app.rag import process_pdf, query_pdf
from app.utils import get_llm_response
from app.auth import verify_password, create_access_token, get_current_user, get_password_hash
from fastapi import Depends, HTTPException, status

router = APIRouter()

vectorstores = {}


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=80)
    password: str = Field(min_length=6, max_length=128)


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    username = payload.username.strip()
    if not username:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username is required")

    existing_user = db.query(User).filter(User.username == username).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")

    user = User(
        username=username,
        hashed_password=get_password_hash(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer", "username": user.username}


@router.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    original_filename = Path(file.filename or "resume.pdf").name
    if Path(original_filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only PDF files are supported")

    upload_dir = Path("data") / "resumes" / str(current_user.id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    stored_filename = f"{uuid4().hex}_{original_filename}"
    file_path = upload_dir / stored_filename
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    vectorstore = process_pdf(str(file_path))

    resume = ResumeUpload(
        user_id=current_user.id,
        original_filename=original_filename,
        stored_filename=stored_filename,
        file_path=str(file_path),
        content_type=file.content_type,
        file_size=file_path.stat().st_size,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    chat = ChatSession(
        user_id=current_user.id,
        resume_id=resume.id,
        title=resume.original_filename,
    )
    db.add(chat)
    db.commit()
    db.refresh(chat)

    vectorstores[(current_user.id, chat.id)] = vectorstore

    return {
        "message": "PDF processed successfully",
        "resume_id": resume.id,
        "chat_id": chat.id,
        "filename": resume.original_filename,
    }


@router.get("/ask")
def ask_question(
    query: str,
    chat_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    chat = get_user_chat(db, current_user.id, chat_id)
    vectorstore = get_chat_vectorstore(chat, current_user.id)
    document_type = wants_document(query)

    context = query_pdf(vectorstore, query)

    prompt = f"""
    Answer based on context:
    {context}

    Question: {query}
    """

    if document_type:
        prompt += """

    The user wants a downloadable resume/document. Format the answer as clean resume-ready text:
    - Put the candidate name or document title on the first line.
    - Put contact details on the second line if available.
    - Use clear section headings like SUMMARY, SKILLS, EXPERIENCE, PROJECTS, EDUCATION.
    - Use short bullet points under each section.
    - Do not include markdown tables or code fences.
    - Keep wording professional and concise.
    """

    answer = get_llm_response(prompt)

    document = None
    assistant_content = answer

    if document_type:
        document_name = f"chat_{chat.id}_{uuid4().hex}"
        document_path = create_document(
            content=answer,
            output_dir=Path("data") / "generated" / str(current_user.id),
            base_name=document_name,
            file_type=document_type,
        )
        document = {
            "filename": document_path.name,
            "url": f"/documents/{document_path.name}",
            "type": document_type,
        }
        assistant_content = f"{answer}\n\nDownload: {document['url']}"

    db.add(ChatMessage(chat_id=chat.id, role="user", content=query))
    db.add(ChatMessage(chat_id=chat.id, role="assistant", content=assistant_content))
    chat.updated_at = datetime.utcnow()
    db.commit()

    return {"answer": answer, "document": document}


@router.get("/chats")
def list_chats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    chats = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
        .all()
    )

    return {
        "chats": [
            serialize_chat(chat)
            for chat in chats
        ]
    }


@router.get("/chats/{chat_id}")
def get_chat(
    chat_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    chat = get_user_chat(db, current_user.id, chat_id)
    get_chat_vectorstore(chat, current_user.id)

    return {
        "chat": serialize_chat(chat),
        "messages": [
            {
                "id": message.id,
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at.isoformat(),
            }
            for message in chat.messages
        ],
    }


@router.get("/documents/{filename}")
def download_document(
    filename: str,
    current_user: User = Depends(get_current_user),
):
    safe_filename = Path(filename).name
    file_path = Path("data") / "generated" / str(current_user.id) / safe_filename

    if not file_path.exists() or file_path.suffix.lower() not in {".pdf", ".docx"}:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    media_type = (
        "application/pdf"
        if file_path.suffix.lower() == ".pdf"
        else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    return FileResponse(
        file_path,
        media_type=media_type,
        filename=safe_filename,
    )


@router.get("/resumes")
def list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resumes = (
        db.query(ResumeUpload)
        .filter(ResumeUpload.user_id == current_user.id)
        .order_by(ResumeUpload.uploaded_at.desc())
        .all()
    )

    return {
        "resumes": [
            {
                "id": resume.id,
                "filename": resume.original_filename,
                "file_size": resume.file_size,
                "uploaded_at": resume.uploaded_at.isoformat(),
            }
            for resume in resumes
        ]
    }


def get_user_chat(db: Session, user_id: int, chat_id: int):
    chat = (
        db.query(ChatSession)
        .filter(ChatSession.id == chat_id, ChatSession.user_id == user_id)
        .first()
    )
    if chat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat not found")
    return chat


def get_chat_vectorstore(chat: ChatSession, user_id: int):
    cache_key = (user_id, chat.id)
    vectorstore = vectorstores.get(cache_key)
    if vectorstore:
        return vectorstore

    file_path = Path(chat.resume.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume file is missing")

    vectorstore = process_pdf(str(file_path))
    vectorstores[cache_key] = vectorstore
    return vectorstore


def serialize_chat(chat: ChatSession):
    return {
        "id": chat.id,
        "title": chat.title,
        "resume_id": chat.resume_id,
        "filename": chat.resume.original_filename,
        "created_at": chat.created_at.isoformat(),
        "updated_at": chat.updated_at.isoformat(),
    }
