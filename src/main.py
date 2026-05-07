from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.config.settings import settings
from src.strategies.engine_selector import EngineSelector
from src.tasks.task_queue import task_queue
from src.controllers.document_controller import router as document_router
from src.controllers.task_controller import router as task_router
from src.controllers.config_controller import router as config_router
from src.controllers.search_controller import router as search_router
from src.exceptions.handlers import register_exception_handlers

@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"Starting application with engine: {settings.ENGINE_TYPE}")
    
    engine_selector = EngineSelector()
    engine_selector.initialize()
    print(f"Engine selector initialized with: {engine_selector.engine_type}")
    
    await task_queue.start_consumer()
    print("Task queue consumer started")
    
    yield
    
    await task_queue.stop_consumer()
    print("Task queue consumer stopped")

app = FastAPI(
    title="Document Processing Pipeline API",
    description="A REST API for document loading and preprocessing pipeline",
    version="1.0.0",
    lifespan=lifespan
)

register_exception_handlers(app)

app.include_router(document_router)
app.include_router(task_router)
app.include_router(config_router)
app.include_router(search_router)

@app.get("/")
async def root():
    return {"message": "Document Processing Pipeline API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}