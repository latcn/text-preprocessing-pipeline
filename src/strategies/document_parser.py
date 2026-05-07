from abc import ABC, abstractmethod
from typing import List, Dict, Any
from langchain_core.documents import Document

class DocumentParserStrategy(ABC):
    
    @abstractmethod
    def supports(self, file_type: str) -> bool:
        pass
    
    @abstractmethod
    def parse(self, file_path: str) -> List[Document]:
        pass

class PdfParserStrategy(DocumentParserStrategy):
    
    def supports(self, file_type: str) -> bool:
        return file_type.lower() == "pdf"
    
    def parse(self, file_path: str) -> List[Document]:
        from langchain_community.document_loaders import PyPDFLoader
        loader = PyPDFLoader(file_path)
        return loader.load()

class DocxParserStrategy(DocumentParserStrategy):
    
    def supports(self, file_type: str) -> bool:
        return file_type.lower() == "docx"
    
    def parse(self, file_path: str) -> List[Document]:
        from langchain_community.document_loaders import Docx2txtLoader
        loader = Docx2txtLoader(file_path)
        return loader.load()

class TxtParserStrategy(DocumentParserStrategy):
    
    def supports(self, file_type: str) -> bool:
        return file_type.lower() == "txt"
    
    def parse(self, file_path: str) -> List[Document]:
        from langchain_community.document_loaders import TextLoader
        loader = TextLoader(file_path, encoding="utf-8")
        return loader.load()

class MarkdownParserStrategy(DocumentParserStrategy):
    
    def supports(self, file_type: str) -> bool:
        return file_type.lower() in ["md", "markdown"]
    
    def parse(self, file_path: str) -> List[Document]:
        from langchain_community.document_loaders import UnstructuredMarkdownLoader
        loader = UnstructuredMarkdownLoader(file_path)
        return loader.load()

class DocumentParserSelector:
    
    def __init__(self):
        self._strategies: List[DocumentParserStrategy] = [
            PdfParserStrategy(),
            DocxParserStrategy(),
            TxtParserStrategy(),
            MarkdownParserStrategy()
        ]
    
    def get_strategy(self, file_type: str) -> DocumentParserStrategy:
        for strategy in self._strategies:
            if strategy.supports(file_type):
                return strategy
        raise ValueError(f"Unsupported file type: {file_type}")
    
    def parse(self, file_path: str, file_type: str) -> List[Document]:
        strategy = self.get_strategy(file_type)
        return strategy.parse(file_path)