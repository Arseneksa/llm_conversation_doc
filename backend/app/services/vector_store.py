from qdrant_client import QdrantClient
from qdrant_client.http import models

from app.core.config import settings

client = QdrantClient(url=settings.qdrant_url)


def ensure_collection(vector_size: int):
    collections = [c.name for c in client.get_collections().collections]
    if settings.qdrant_collection not in collections:
        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE),
        )


def index_chunk_records(document_id: int, chunk_records: list[dict], embeddings: list[list[float]]):
    if not chunk_records:
        return
    ensure_collection(len(embeddings[0]))
    points = []
    for record, vector in zip(chunk_records, embeddings):
        points.append(
            models.PointStruct(
                id=document_id * 1_000_000 + record["chunk_index"],
                vector=vector,
                payload={
                    "document_id": document_id,
                    "chunk_index": record["chunk_index"],
                    "page_chunk_index": record["page_chunk_index"],
                    "page": record["page"],
                    "citation": f"p.{record['page']} · chunk {record['page_chunk_index']}",
                    "text": record["text"],
                },
            )
        )
    client.upsert(collection_name=settings.qdrant_collection, points=points)


def search_chunks(query_vector: list[float], document_id: int, limit: int | None = None):
    return client.search(
        collection_name=settings.qdrant_collection,
        query_vector=query_vector,
        limit=limit or settings.retrieval_k,
        query_filter=models.Filter(
            must=[models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))]
        ),
    )


def delete_document_chunks(document_id: int):
    if settings.qdrant_collection not in [c.name for c in client.get_collections().collections]:
        return
    client.delete(
        collection_name=settings.qdrant_collection,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[models.FieldCondition(key="document_id", match=models.MatchValue(value=document_id))]
            )
        ),
    )
