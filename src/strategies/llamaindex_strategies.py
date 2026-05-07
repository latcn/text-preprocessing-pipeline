from abc import ABC, abstractmethod
from typing import List, Optional
from langchain_core.documents import Document as LangChainDocument
from src.strategies.document_parser import DocumentParserStrategy
from src.strategies.text_splitter import TextSplitterStrategy
from src.strategies.vector_store import VectorStoreStrategy

try:
    from llama_index.core import SimpleDirectoryReader
    from llama_index.core.node_parser import SentenceSplitter
    from llama_index.vector_stores.pgvector import PGVectorStore
    from llama_index.core import StorageContext
    LLAMA_INDEX_AVAILABLE = True
except ImportError:
    LLAMA_INDEX_AVAILABLE = False

class LlamaIndexDocumentParser(DocumentParserStrategy):
    
    def supports(self, file_type: str) -> bool:
        if not LLAMA_INDEX_AVAILABLE:
            return False
        supported_types = ["pdf", "docx", "txt", "md", "markdown"]
        return file_type.lower() in supported_types
    
    def parse(self, file_path: str) -> List[LangChainDocument]:
        if not LLAMA_INDEX_AVAILABLE:
            raise ImportError("LlamaIndex is not installed")
        
        reader = SimpleDirectoryReader(input_files=[file_path])
        docs = reader.load_data()
        
        langchain_docs = []
        for doc in docs:
            langchain_docs.append(LangChainDocument(
                page_content=doc.text,
                metadata=doc.metadata
            ))
        
        return langchain_docs

class LlamaIndexTextSplitter(TextSplitterStrategy):
    
    def __init__(self, chunk_size: int = 300, chunk_overlap: int = 30):
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap
    
    def supports(self, strategy_type: str) -> bool:
        return strategy_type.lower() == "llamaindex"
    
    def split(self, documents: List[LangChainDocument]) -> List[LangChainDocument]:
        if not LLAMA_INDEX_AVAILABLE:
            raise ImportError("LlamaIndex is not installed")
        
        splitter = SentenceSplitter(
            chunk_size=self._chunk_size,
            chunk_overlap=self._chunk_overlap
        )
        
        llama_docs = []
        for doc in documents:
            llama_doc = type('obj', (object,), {'text': doc.page_content, 'metadata': doc.metadata})
            llama_docs.append(llama_doc)
        
        nodes = splitter.get_nodes_from_documents(llama_docs)
        
        langchain_docs = []
        for node in nodes:
            langchain_docs.append(LangChainDocument(
                page_content=node.text,
                metadata=node.metadata
            ))
        
        return langchain_docs

class LlamaIndexVectorStore(VectorStoreStrategy):
    
    def __init__(self, connection_string: str):
        self._connection_string = connection_string
        self._vector_store = None
        if LLAMA_INDEX_AVAILABLE:
            self._init_store()
    
    def _init_store(self):
        self._vector_store = PGVectorStore.from_uri(self._connection_string)
    
    def save(self, documents: List[LangChainDocument], embeddings: List[List[float]]) -> None:
        if not LLAMA_INDEX_AVAILABLE:
            raise ImportError("LlamaIndex is not installed")
        
        if not self._vector_store:
            self._init_store()
        
        storage_context = StorageContext.from_defaults(vector_store=self._vector_store)
        
        from llama_index.core import Document
        llama_docs = []
        for doc, embedding in zip(documents, embeddings):
            llama_doc = Document(text=doc.page_content, metadata=doc.metadata)
            llama_doc.embedding = embedding
            llama_docs.append(llama_doc)
        
        self._vector_store.add(llama_docs)
    
    def similarity_search(self, query: str, k: int = 4) -> List:
        if not LLAMA_INDEX_AVAILABLE:
            raise ImportError("LlamaIndex is not installed")
        
        if not self._vector_store:
            self._init_store()
        
        results = self._vector_store.similarity_search(query, k=k)
        
        langchain_results = []
        for result in results:
            doc = LangChainDocument(
                page_content=result.text,
                metadata=result.metadata
            )
            langchain_results.append((doc, result.score))
        
        return langchain_results
    
    def similarity_search_with_score(self, query: str, k: int = 4) -> List:
        return self.similarity_search(query, k)
    
    def delete_by_document_id(self, document_id: int) -> None:
        if not LLAMA_INDEX_AVAILABLE:
            raise ImportError("LlamaIndex is not installed")
        
        if not self._vector_store:
            self._init_store()
        
        self._vector_store.delete(f"doc_{document_id}")
    
    def add_documents(self, documents: List[LangChainDocument], embeddings: List[List[float]]) -> None:
        self.save(documents, embeddings)