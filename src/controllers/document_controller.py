from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import os
import hashlib
from src.persistence.database import get_db
from src.models.database_models import Document
from src.schemas.api_schemas import DocumentResponse, UploadResponse
from src.tasks.task_queue import TaskQueue, TaskType

router = APIRouter(prefix="/documents", tags=["documents"])

task_queue = TaskQueue()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    file_type = file.filename.split(".")[-1].lower() if "." in file.filename else "txt"
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    contents = await file.read()
    
    with open(file_path, "wb") as f:
        f.write(contents)
    
    content_hash = hashlib.sha256(contents).hexdigest()
    
    document = Document(
        filename=file.filename,
        file_type=file_type,
        file_path=file_path,
        content_hash=content_hash
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    
    task_id = await task_queue.enqueue(
        TaskType.DOCUMENT_PROCESSING,
        file_path=file_path,
        file_type=file_type,
        document_id=document.id
    )
    
    return UploadResponse(
        document_id=document.id,
        task_id=task_id,
        message="Document uploaded successfully"
    )

@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document

@router.get("/", response_model=List[DocumentResponse])
def list_documents(db: Session = Depends(get_db)):
    return db.query(Document).all()

@router.delete("/{document_id}")
def delete_document(document_id: int, db: Session = Depends(get_db)):
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if os.path.exists(document.file_path):
        os.remove(document.file_path)
    
    db.delete(document)
    db.commit()
    
    return {"message": "Document deleted successfully"}