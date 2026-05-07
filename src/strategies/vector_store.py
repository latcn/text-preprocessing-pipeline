from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple
from langchain_core.documents import Document
from langchain_community.vectorstores import PGVector
from src.config.settings import settings

class VectorStoreStrategy(ABC):
    
    @abstractmethod
    def save(self, documents: List[Document], embeddings: List[List[float]]) -> None:
        pass
    
    @abstractmethod
    def similarity_search(self, query: str, k: int = 4) -> List[Tuple[Document, float]]:
        pass
    
    @abstractmethod
    def similarity_search_with_score(self, query: str, k: int = 4) -> List[Tuple[Document, float]]:
        pass
    
    @abstractmethod
    def delete_by_document_id(self, document_id: int) -> None:
        pass
    
    @abstractmethod
    def add_documents(self, documents: List[Document], embeddings: List[List[float]]) -> None:
        pass

class PgVectorStoreStrategy(VectorStoreStrategy):
    
    def __init__(self):
        self._vector_store = None
        self._init_store()
    
    def _init_store(self):
        from langchain_community.embeddings import FakeEmbeddings
        fake_embeddings = FakeEmbeddings(size=settings.CHUNK_SIZE)
        
        self._vector_store = PGVector(
            connection_string=settings.DATABASE_URL,
            embedding_function=fake_embeddings,
            collection_name="document_embeddings",
            use_jsonb=True
        )
    
    def save(self, documents: List[Document], embeddings: List[List[float]]) -> None:
        if not self._vector_store:
            self._init_store()
        
        for doc, embedding in zip(documents, embeddings):
            doc.metadata["embedding"] = embedding
        
        self._vector_store.add_documents(documents)
    
    def similarity_search(self, query: str, k: int = 4) -> List[Tuple[Document, float]]:
        if not self._vector_store:
            self._init_store()
        return self._vector_store.similarity_search_with_score(query, k=k)
    
    def similarity_search_with_score(self, query: str, k: int = 4) -> List[Tuple[Document, float]]:
        if not self._vector_store:
            self._init_store()
        return self._vector_store.similarity_search_with_score(query, k=k)
    
    def delete_by_document_id(self, document_id: int) -> None:
        if not self._vector_store:
            self._init_store()
        
        from sqlalchemy import create_engine, text
        engine = create_engine(settings.DATABASE_URL)
        with engine.connect() as conn:
            conn.execute(
                text("DELETE FROM langchain_pg_embedding WHERE custom_id LIKE :doc_id_pattern"),
                {"doc_id_pattern": f"%doc_{document_id}_%"}
            )
            conn.commit()
    
    def add_documents(self, documents: List[Document], embeddings: List[List[float]]) -> None:
        self.save(documents, embeddings)
    
    def similarity_search_by_vector(self, embedding: List[float], k: int = 4) -> List[Tuple[Document, float]]:
        if not self._vector_store:
            self._init_store()
        return self._vector_store.similarity_search_by_vector(embedding, k=k)