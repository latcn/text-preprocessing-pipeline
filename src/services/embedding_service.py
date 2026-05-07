import asyncio
from typing import List, Dict, Any, Optional, Tuple
from src.config.settings import settings
import httpx
import time

class LoadBalancingStrategy:
    ROUND_ROBIN = "round_robin"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"

class EmbeddingService:
    
    def __init__(self):
        self._service_urls = settings.embedding_service_url_list
        self._api_key = settings.EMBEDDING_API_KEY
        self._model = settings.EMBEDDING_MODEL
        self._strategy = settings.LOAD_BALANCING_STRATEGY
        self._batch_size = settings.BATCH_SIZE
        self._max_parallel = settings.MAX_PARALLEL_REQUESTS
        
        self._round_robin_index = 0
        self._weights = [1] * len(self._service_urls)
        self._healthy_endpoints = set(self._service_urls)
        self._failed_endpoints = {}
    
    def _get_next_endpoint(self) -> str:
        if not self._healthy_endpoints:
            raise RuntimeError("No healthy embedding service endpoints available")
        
        healthy_list = list(self._healthy_endpoints)
        
        if self._strategy == LoadBalancingStrategy.ROUND_ROBIN:
            endpoint = healthy_list[self._round_robin_index % len(healthy_list)]
            self._round_robin_index += 1
            return endpoint
        
        elif self._strategy == LoadBalancingStrategy.WEIGHTED_ROUND_ROBIN:
            total_weight = sum(self._weights)
            random_val = self._round_robin_index % total_weight
            self._round_robin_index += 1
            
            cumulative = 0
            for i, url in enumerate(self._service_urls):
                if url in self._healthy_endpoints:
                    cumulative += self._weights[i]
                    if random_val < cumulative:
                        return url
            return healthy_list[0]
        
        return healthy_list[0]
    
    def _mark_failed(self, endpoint: str):
        self._healthy_endpoints.discard(endpoint)
        self._failed_endpoints[endpoint] = time.time()
        asyncio.create_task(self._retry_endpoint(endpoint))
    
    def _mark_healthy(self, endpoint: str):
        self._healthy_endpoints.add(endpoint)
        self._failed_endpoints.pop(endpoint, None)
    
    async def _retry_endpoint(self, endpoint: str):
        retry_delay = 5
        while endpoint not in self._healthy_endpoints:
            await asyncio.sleep(retry_delay)
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        endpoint,
                        json={"input": "test", "model": self._model},
                        timeout=10
                    )
                    if response.status_code == 200:
                        self._mark_healthy(endpoint)
                        break
            except Exception:
                pass
            retry_delay = min(retry_delay * 2, 60)
    
    async def _embed_batch(self, texts: List[str], endpoint: str) -> List[List[float]]:
        headers = {}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        
        payload = {
            "input": texts,
            "model": self._model
        }
        
        async with httpx.AsyncClient(timeout=httpx.Timeout(60)) as client:
            response = await client.post(endpoint, json=payload, headers=headers)
            response.raise_for_status()
            result = response.json()
            
            if "data" in result:
                return [item["embedding"] for item in result["data"]]
            elif "embeddings" in result:
                return result["embeddings"]
            else:
                raise ValueError("Unexpected response format from embedding service")
    
    async def embed(self, text: str) -> List[float]:
        return await self.embed_batch([text])[0]
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        
        batches = [texts[i:i + self._batch_size] for i in range(0, len(texts), self._batch_size)]
        results = []
        
        for batch in batches:
            batch_results = await self._process_batch_with_failover(batch)
            results.extend(batch_results)
        
        return results
    
    async def _process_batch_with_failover(self, texts: List[str], retries: int = 3) -> List[List[float]]:
        if retries <= 0:
            raise RuntimeError(f"Failed to embed batch after multiple retries")
        
        endpoint = self._get_next_endpoint()
        
        try:
            result = await self._embed_batch(texts, endpoint)
            self._mark_healthy(endpoint)
            return result
        except Exception as e:
            self._mark_failed(endpoint)
            return await self._process_batch_with_failover(texts, retries - 1)
    
    async def embed_parallel(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        
        batches = [texts[i:i + self._batch_size] for i in range(0, len(texts), self._batch_size)]
        
        semaphore = asyncio.Semaphore(self._max_parallel)
        
        async def process_batch(batch: List[str]) -> List[List[float]]:
            async with semaphore:
                return await self._process_batch_with_failover(batch)
        
        tasks = [process_batch(batch) for batch in batches]
        results = await asyncio.gather(*tasks)
        
        return [embedding for batch_result in results for embedding in batch_result]
    
    def get_vector_dimension(self) -> int:
        model_dimensions = {
            "BAAI/bge-m3": 1024,
            "BAAI/bge-large-zh-v1.5": 1024,
            "text-embedding-3-small": 1536,
            "text-embedding-3-large": 3072,
            "text-embedding-ada-002": 1536
        }
        return model_dimensions.get(self._model, 1024)
    
    @property
    def model(self) -> str:
        return self._model
    
    @property
    def available_endpoints(self) -> List[str]:
        return list(self._healthy_endpoints)