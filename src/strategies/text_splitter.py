from abc import ABC, abstractmethod
from typing import List
from langchain_core.documents import Document
from src.config.settings import settings

class TextSplitterStrategy(ABC):
    
    @abstractmethod
    def supports(self, strategy_type: str) -> bool:
        pass
    
    @abstractmethod
    def split(self, documents: List[Document]) -> List[Document]:
        pass

class RecursiveSplitterStrategy(TextSplitterStrategy):
    
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self._chunk_size = chunk_size or settings.CHUNK_SIZE
        self._chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
    
    def supports(self, strategy_type: str) -> bool:
        return strategy_type.lower() == "recursive"
    
    def split(self, documents: List[Document]) -> List[Document]:
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self._chunk_size,
            chunk_overlap=self._chunk_overlap,
            length_function=len
        )
        return splitter.split_documents(documents)

class MarkdownSplitterStrategy(TextSplitterStrategy):
    
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self._chunk_size = chunk_size or settings.CHUNK_SIZE
        self._chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
    
    def supports(self, strategy_type: str) -> bool:
        return strategy_type.lower() == "markdown"
    
    def split(self, documents: List[Document]) -> List[Document]:
        from langchain_text_splitters import MarkdownHeaderTextSplitter
        headers_to_split_on = [
            ("#", "Header 1"),
            ("##", "Header 2"),
            ("###", "Header 3"),
        ]
        markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=headers_to_split_on
        )
        split_docs = []
        for doc in documents:
            split_docs.extend(markdown_splitter.split_text(doc.page_content))
        
        if self._chunk_size > 0:
            from langchain_text_splitters import RecursiveCharacterTextSplitter
            final_splitter = RecursiveCharacterTextSplitter(
                chunk_size=self._chunk_size,
                chunk_overlap=self._chunk_overlap
            )
            split_docs = final_splitter.split_documents(split_docs)
        
        return split_docs

class SemanticSplitterStrategy(TextSplitterStrategy):
    
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self._chunk_size = chunk_size or settings.CHUNK_SIZE
        self._chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
    
    def supports(self, strategy_type: str) -> bool:
        return strategy_type.lower() == "semantic"
    
    def split(self, documents: List[Document]) -> List[Document]:
        from langchain_text_splitters import SentenceTransformersTokenTextSplitter
        splitter = SentenceTransformersTokenTextSplitter(
            chunk_size=self._chunk_size,
            chunk_overlap=self._chunk_overlap
        )
        return splitter.split_documents(documents)

class TokenSplitterStrategy(TextSplitterStrategy):
    
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self._chunk_size = chunk_size or settings.CHUNK_SIZE
        self._chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
    
    def supports(self, strategy_type: str) -> bool:
        return strategy_type.lower() == "token"
    
    def split(self, documents: List[Document]) -> List[Document]:
        from langchain_text_splitters import TokenTextSplitter
        splitter = TokenTextSplitter(
            chunk_size=self._chunk_size,
            chunk_overlap=self._chunk_overlap
        )
        return splitter.split_documents(documents)

class TextSplitterSelector:
    
    def __init__(self):
        self._strategies: List[TextSplitterStrategy] = [
            RecursiveSplitterStrategy(),
            MarkdownSplitterStrategy(),
            SemanticSplitterStrategy(),
            TokenSplitterStrategy()
        ]
    
    def get_strategy(self, strategy_type: str) -> TextSplitterStrategy:
        for strategy in self._strategies:
            if strategy.supports(strategy_type):
                return strategy
        raise ValueError(f"Unsupported text splitter strategy: {strategy_type}")
    
    def split(self, documents: List[Document], strategy_type: str = "recursive") -> List[Document]:
        strategy = self.get_strategy(strategy_type)
        return strategy.split(documents)
