from fastapi import APIRouter, HTTPException
from typing import List
from src.strategies.vector_store import PgVectorStoreStrategy
from src.schemas.api_schemas import SearchRequest, SearchResponse, SearchResult

router = APIRouter(prefix="/search", tags=["search"])

vector_store = PgVectorStoreStrategy()

@router.post("/", response_model=SearchResponse)
def search(request: SearchRequest):
    try:
        results = vector_store.similarity_search(request.query, k=request.skip + request.limit)
        
        skipped_results = results[request.skip : request.skip + request.limit]
        
        search_results = []
        for doc, score in skipped_results:
            search_results.append(SearchResult(
                content=doc.page_content,
                score=score,
                metadata=doc.metadata
            ))
        
        return SearchResponse(
            results=search_results,
            total=len(results),
            skip=request.skip,
            limit=request.limit
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
def search_get(query: str, skip: int = 0, limit: int = 10):
    return search(SearchRequest(query=query, skip=skip, limit=limit))