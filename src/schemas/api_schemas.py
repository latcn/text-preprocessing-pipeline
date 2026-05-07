from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class DocumentCreate(BaseModel):
    filename: str
    file_type: str

class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    file_path: str
    content_hash: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]

class TaskResponse(BaseModel):
    id: int
    document_id: int
    status: str
    error_message: Optional[str]
    progress: int
    created_at: datetime
    updated_at: Optional[datetime]

class SearchRequest(BaseModel):
    query: str
    skip: int = 0
    limit: int = 10

class SearchResult(BaseModel):
    content: str
    score: float
    metadata: Optional[Dict[str, Any]]

class SearchResponse(BaseModel):
    results: List[SearchResult]
    total: int
    skip: int
    limit: int

class ConfigResponse(BaseModel):
    embedding_model: str
    engine_type: str
    chunk_size: int
    chunk_overlap: int
    batch_size: int

class UploadResponse(BaseModel):
    document_id: int
    task_id: int
    message: str