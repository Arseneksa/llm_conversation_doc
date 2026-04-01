from collections.abc import Iterable

from app.core.config import settings


def split_text(text: str, chunk_size: int | None = None, overlap: int | None = None) -> list[str]:
    chunk_size = chunk_size or settings.chunk_size
    overlap = overlap or settings.chunk_overlap
    cleaned = text.strip()
    if not cleaned:
        return []

    chunks: list[str] = []
    start = 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        chunks.append(cleaned[start:end].strip())
        if end >= len(cleaned):
            break
        start += chunk_size - overlap
    return [chunk for chunk in chunks if chunk]


def chunk_pages(page_texts: Iterable[str]) -> list[dict]:
    items: list[dict] = []
    global_index = 0
    for page_number, page_text in enumerate(page_texts, start=1):
        for local_index, chunk in enumerate(split_text(page_text), start=1):
            items.append(
                {
                    "page": page_number,
                    "page_chunk_index": local_index,
                    "chunk_index": global_index,
                    "text": chunk,
                }
            )
            global_index += 1
    return items
