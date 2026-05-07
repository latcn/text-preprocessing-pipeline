from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional

class Settings(BaseSettings):
    DATABASE_URL: str
    
    EMBEDDING_MODEL: str = "BAAI/bge-m3"
    EMBEDDING_API_KEY: Optional[str] = None
    
    EMBEDDING_SERVICE_URLS: str = ""
    LOAD_BALANCING_STRATEGY: str = "round_robin"
    
    ENGINE_TYPE: str = "langchain"
    
    CHUNK_SIZE: int = 300
    CHUNK_OVERLAP: int = 30
    
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    BATCH_SIZE: int = 32
    MAX_PARALLEL_REQUESTS: int = 4
    
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")
    
    @property
    def embedding_service_url_list(self) -> List[str]:
        if not self.EMBEDDING_SERVICE_URLS:
            return ["http://localhost:8000/v1/embeddings"]
        return [url.strip() for url in self.EMBEDDING_SERVICE_URLS.split(",")]

settings = Settings()