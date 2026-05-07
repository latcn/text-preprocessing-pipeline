import asyncio
import logging
from typing import List, Dict, Any, Optional
from langchain_core.documents import Document
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.callbacks.manager import AsyncCallbackManager
from src.strategies.document_parser import DocumentParserSelector
from src.strategies.text_splitter import TextSplitterSelector
from src.services.embedding_service import EmbeddingService
from src.strategies.vector_store import PgVectorStoreStrategy

logger = logging.getLogger(__name__)

class ProcessingCallbackHandler(BaseCallbackHandler):
    
    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback
    
    async def on_text_splitter_start(self, **kwargs):
        if self.progress_callback:
            await self.progress_callback(20, "开始文本分割")
    
    async def on_text_splitter_end(self, **kwargs):
        if self.progress_callback:
            await self.progress_callback(40, "文本分割完成")
    
    async def on_embedding_start(self, **kwargs):
        if self.progress_callback:
            await self.progress_callback(40, "开始向量化")
    
    async def on_embedding_end(self, **kwargs):
        if self.progress_callback:
            await self.progress_callback(80, "向量化完成")
    
    async def on_storage_start(self, **kwargs):
        if self.progress_callback:
            await self.progress_callback(80, "开始存储")
    
    async def on_storage_end(self, **kwargs):
        if self.progress_callback:
            await self.progress_callback(100, "存储完成")

class DocumentProcessingPipeline:
    
    def __init__(self):
        self._parser_selector = DocumentParserSelector()
        self._splitter_selector = TextSplitterSelector()
        self._embedding_service = EmbeddingService()
        self._vector_store = PgVectorStoreStrategy()
        self._max_retries = 3
    
    async def process(self, 
                     file_path: str, 
                     file_type: str,
                     document_id: int = None,
                     splitter_strategy: str = "recursive",
                     progress_callback=None) -> Dict[str, Any]:
        
        callback_handler = ProcessingCallbackHandler(progress_callback)
        callback_manager = AsyncCallbackManager([callback_handler])
        
        logger.info(f"Starting process for document: {file_path}, ID: {document_id}")
        try:
            if progress_callback:
                await progress_callback(5, "开始处理文档")
            
            parsed_docs = await self._parse_document(file_path, file_type)
            logger.info(f"Parsed {len(parsed_docs)} documents")
            
            if progress_callback:
                await progress_callback(20, "文档解析完成")
            
            split_docs = await self._split_documents(parsed_docs, splitter_strategy)
            logger.info(f"Split into {len(split_docs)} chunks")
            
            if progress_callback:
                await progress_callback(40, "文本分割完成")
            
            embeddings = await self._embed_documents(split_docs)
            logger.info(f"Generated {len(embeddings)} embeddings")
            
            if progress_callback:
                await progress_callback(80, "向量化完成")
            
            await self._store_documents(split_docs, embeddings, document_id)
            logger.info("Documents stored successfully")
            
            if progress_callback:
                await progress_callback(100, "存储完成")
            
            return {
                "status": "success",
                "document_id": document_id,
                "total_chunks": len(split_docs),
                "message": "文档处理完成"
            }
        
        except Exception as e:
            logger.error(f"Processing failed: {e}", exc_info=True)
            if progress_callback:
                await progress_callback(-1, f"处理失败: {str(e)}")
            raise
    
    async def _parse_document(self, file_path: str, file_type: str) -> List[Document]:
        logger.info(f"Parsing document: {file_path}")
        for attempt in range(self._max_retries):
            try:
                return await asyncio.to_thread(
                    self._parser_selector.parse, file_path, file_type
                )
            except Exception as e:
                logger.warning(f"Parsing attempt {attempt + 1} failed: {e}")
                if attempt == self._max_retries - 1:
                    raise
                await asyncio.sleep(1)
        raise RuntimeError("Document parsing failed")
    
    async def _split_documents(self, documents: List[Document], strategy: str) -> List[Document]:
        logger.info(f"Splitting {len(documents)} documents with strategy: {strategy}")
        return await asyncio.to_thread(
            self._splitter_selector.split, documents, strategy
        )
    
    async def _embed_documents(self, documents: List[Document]) -> List[List[float]]:
        logger.info(f"Embedding {len(documents)} documents")
        texts = [doc.page_content for doc in documents]
        return await self._embedding_service.embed_parallel(texts)
    
    async def _store_documents(self, documents: List[Document], embeddings: List[List[float]], document_id: Optional[int]):
        logger.info(f"Storing {len(documents)} document chunks")
        for i, doc in enumerate(documents):
            doc.metadata["document_id"] = document_id
            doc.metadata["chunk_index"] = i
            doc.metadata["total_chunks"] = len(documents)
        
        await asyncio.to_thread(
            self._vector_store.save, documents, embeddings
        )
    
    async def process_with_retry(self, *args, **kwargs) -> Dict[str, Any]:
        for attempt in range(self._max_retries):
            try:
                return await self.process(*args, **kwargs)
            except Exception as e:
                if attempt == self._max_retries - 1:
                    raise
                await asyncio.sleep(2 ** attempt)
        raise RuntimeError("处理失败，已达到最大重试次数")