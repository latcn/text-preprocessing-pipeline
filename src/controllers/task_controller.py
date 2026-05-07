from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from src.persistence.database import get_db
from src.models.database_models import ProcessingTask
from src.schemas.api_schemas import TaskResponse

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(ProcessingTask).filter(ProcessingTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@router.get("/", response_model=List[TaskResponse])
def list_tasks(db: Session = Depends(get_db)):
    return db.query(ProcessingTask).all()

@router.get("/document/{document_id}", response_model=List[TaskResponse])
def get_tasks_by_document(document_id: int, db: Session = Depends(get_db)):
    tasks = db.query(ProcessingTask).filter(ProcessingTask.document_id == document_id).all()
    return tasks