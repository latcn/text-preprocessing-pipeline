from enum import Enum
from src.config.settings import settings
from src.strategies.document_parser import DocumentParserSelector
from src.strategies.text_splitter import TextSplitterSelector
from src.strategies.vector_store import PgVectorStoreStrategy
from src.strategies.llamaindex_strategies import LlamaIndexDocumentParser, LlamaIndexTextSplitter, LlamaIndexVectorStore

class EngineType(Enum):
    LANGCHAIN = "langchain"
    LLAMAINDEX = "llamaindex"

class EngineSelector:
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EngineSelector, cls).__new__(cls)
            cls._instance._engine_type = EngineType(settings.ENGINE_TYPE.lower())
            cls._instance._initialized = False
        return cls._instance
    
    def initialize(self):
        if self._initialized:
            return
        
        if self._engine_type == EngineType.LANGCHAIN:
            self._document_parser = DocumentParserSelector()
            self._text_splitter = TextSplitterSelector()
            self._vector_store = PgVectorStoreStrategy()
        elif self._engine_type == EngineType.LLAMAINDEX:
            self._document_parser = LlamaIndexDocumentParser()
            self._text_splitter = LlamaIndexTextSplitter()
            self._vector_store = LlamaIndexVectorStore(settings.DATABASE_URL)
        
        self._initialized = True
    
    @property
    def engine_type(self) -> EngineType:
        return self._engine_type
    
    @property
    def document_parser(self):
        if not self._initialized:
            self.initialize()
        return self._document_parser
    
    @property
    def text_splitter(self):
        if not self._initialized:
            self.initialize()
        return self._text_splitter
    
    @property
    def vector_store(self):
        if not self._initialized:
            self.initialize()
        return self._vector_store
    
    def switch_engine(self, engine_type: EngineType):
        self._engine_type = engine_type
        self._initialized = False
        self.initialize()