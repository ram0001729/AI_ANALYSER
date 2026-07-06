from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
import uuid
from typing import Dict, List, Any

import os

class QdrantService:
    def __init__(self):
        qdrant_url = os.environ.get("QDRANT_URL")
        qdrant_api_key = os.environ.get("QDRANT_API_KEY")
        
        if qdrant_url and qdrant_api_key:
            # Use Qdrant Cloud
            self.client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)
        else:
            # Use in-memory Qdrant for local development/MVP when env vars are missing
            self.client = QdrantClient(location=":memory:")
            
        # Local embeddings for MVP (all-MiniLM-L6-v2 is fast and small)
        self.encoder = SentenceTransformer("all-MiniLM-L6-v2")
        self.collection_name = "code_snippets"

        # Ensure collection exists
        try:
            self.client.get_collection(self.collection_name)
        except Exception:
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(size=384, distance=Distance.COSINE),
            )

    def chunk_and_embed_repository(self, repo_url: str, files: Dict[str, str]):
        """
        Chunks code files, generates embeddings, and uploads them to Qdrant.
        """
        points = []
        for file_path, content in files.items():
            # Basic chunking: treat each file as a chunk for MVP.
            # In production, chunk by functions/classes using the AST parser.
            if len(content.strip()) == 0:
                continue
                
            # Limit chunk size to avoid embedding model limits
            chunks = [content[i:i+2000] for i in range(0, len(content), 2000)]
            
            for i, chunk in enumerate(chunks):
                vector = self.encoder.encode(chunk).tolist()
                
                point_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{repo_url}::{file_path}::{i}"))
                
                points.append(
                    PointStruct(
                        id=point_id,
                        vector=vector,
                        payload={
                            "repo_url": repo_url,
                            "file_path": file_path,
                            "chunk_index": i,
                            "content": chunk
                        }
                    )
                )
                
        if points:
            # Upsert in batches of 100
            for i in range(0, len(points), 100):
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=points[i:i+100]
                )

    def search_context(self, query: str, repo_url: str = None, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Searches for relevant code snippets in the repository based on a natural language query.
        """
        query_vector = self.encoder.encode(query).tolist()
        
        # In a real app, use a Filter on repo_url
        search_result = self.client.search(
            collection_name=self.collection_name,
            query_vector=query_vector,
            limit=limit,
        )
        
        results = []
        for hit in search_result:
            if hit.payload:
                if repo_url is None or hit.payload.get("repo_url") == repo_url:
                    results.append(hit.payload)
                
        return results

qdrant_service = QdrantService()
