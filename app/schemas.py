"""Shared data structures for ingestion, indexing and retrieval."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Chunk:
    """One indexed unit. `text` is always the human-readable/searchable
    content; for images it is the caption (+OCR), while `image_path`
    links back to the raw visual file."""

    chunk_id: str
    text: str
    modality: str  # "text" | "table" | "image"
    source_file: str
    page: int | None = None
    image_path: str | None = None   # path served by the backend, if visual
    thumb_path: str | None = None
    caption: str = ""
    metadata: dict = field(default_factory=dict)

    def chroma_metadata(self) -> dict:
        meta = {
            "modality": self.modality,
            "source_file": self.source_file,
            "page": self.page or -1,
            "caption": (self.caption or "")[:500],
        }
        if self.image_path:
            meta["image_path"] = self.image_path
        if self.thumb_path:
            meta["thumb_path"] = self.thumb_path
        meta.update({k: str(v) for k, v in self.metadata.items()})
        return meta


@dataclass
class RetrievedChunk:
    """A chunk returned by retrieval, with its similarity score."""

    chunk_id: str
    text: str
    modality: str
    source_file: str
    page: int | None
    score: float
    image_path: str | None = None
    thumb_path: str | None = None
    caption: str = ""
