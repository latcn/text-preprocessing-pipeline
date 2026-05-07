from fastapi import APIRouter
from src.config.settings import settings
from src.schemas.api_schemas import ConfigResponse

router = APIRouter(prefix="/config", tags=["config"])

@router.get("/", response_model=ConfigResponse)
def get_config():
    return ConfigResponse(
        embedding_model=settings.EMBEDDING_MODEL,
        engine_type=settings.ENGINE_TYPE,
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        batch_size=settings.BATCH_SIZE
    )