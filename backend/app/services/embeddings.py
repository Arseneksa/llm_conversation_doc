import requests

from app.core.config import settings


def get_embedding(text: str) -> list[float]:
    response = requests.post(
        f"{settings.ollama_base_url}/api/embeddings",
        json={"model": settings.embedding_model, "prompt": text},
        timeout=180,
    )
    response.raise_for_status()
    return response.json()["embedding"]
