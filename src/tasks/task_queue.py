import asyncio
from typing import Dict, Any, Optional, Callable
from enum import Enum
from src.services.document_pipeline import DocumentProcessingPipeline
from src.models.database_models import ProcessingTask, TaskStatus
from src.persistence.database import get_db

class TaskType(Enum):
    DOCUMENT_PROCESSING = "document_processing"

class TaskQueue:
    
    def __init__(self):
        self._queue = asyncio.Queue()
        self._is_running = False
        self._consumer_task = None
    
    async def enqueue(self, task_type: TaskType, **kwargs) -> int:
        async for db in get_db():
            processing_task = ProcessingTask(
                document_id=kwargs.get('document_id'),
                status=TaskStatus.PENDING,
                progress=0
            )
            db.add(processing_task)
            db.commit()
            db.refresh(processing_task)
            task_id = processing_task.id
        
        task_data = {
            "task_id": task_id,
            "task_type": task_type,
            "kwargs": kwargs
        }
        
        await self._queue.put(task_data)
        return task_id
    
    async def start_consumer(self):
        if self._is_running:
            return
        
        self._is_running = True
        self._consumer_task = asyncio.create_task(self._consume())
    
    async def stop_consumer(self):
        self._is_running = False
        if self._consumer_task:
            await self._consumer_task
    
    async def _consume(self):
        pipeline = DocumentProcessingPipeline()
        
        while self._is_running:
            try:
                task_data = await asyncio.wait_for(self._queue.get(), timeout=1.0)
                await self._process_task(task_data, pipeline)
                self._queue.task_done()
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                await self._handle_task_error(task_data.get('task_id'), str(e))
    
    async def _process_task(self, task_data: Dict[str, Any], pipeline: DocumentProcessingPipeline):
        task_id = task_data["task_id"]
        task_type = task_data["task_type"]
        kwargs = task_data["kwargs"]
        
        try:
            await self._update_task_status(task_id, TaskStatus.PROCESSING, progress=0)
            
            async def progress_callback(progress: int, message: str):
                await self._update_task_status(task_id, TaskStatus.PROCESSING, progress, message)
            
            if task_type == TaskType.DOCUMENT_PROCESSING:
                await pipeline.process(
                    file_path=kwargs['file_path'],
                    file_type=kwargs['file_type'],
                    document_id=kwargs.get('document_id'),
                    progress_callback=progress_callback
                )
            
            await self._update_task_status(task_id, TaskStatus.COMPLETED, progress=100, message="处理完成")
        
        except Exception as e:
            await self._handle_task_error(task_id, str(e))
    
    async def _update_task_status(self, task_id: int, status: TaskStatus, progress: int = 0, message: str = None):
        async for db in get_db():
            task = db.query(ProcessingTask).filter(ProcessingTask.id == task_id).first()
            if task:
                task.status = status
                task.progress = progress
                if message:
                    task.error_message = message
                db.commit()
    
    async def _handle_task_error(self, task_id: Optional[int], error_message: str):
        if task_id:
            await self._update_task_status(task_id, TaskStatus.FAILED, progress=0, message=error_message)

task_queue = TaskQueue()