"""ChromaDB indexing and modality-filtered retrieval.

Two collections, because text and images live in different embedding
spaces (MiniLM 384-d vs CLIP 512-d) whose cosine scores are not directly
comparable:
- healthcare_text_chunks  : MiniLM vectors for text + table chunks
- healthcare_image_chunks : CLIP image vectors for image chunks

Retrieval therefore uses a per-modality quota under "all" (top_k text/table
plus max(2, top_k//2) images) so visual evidence is guaranteed a place in
the answer instead of being crowded out by higher text scores. This quota
is also what makes the modality attribution (text % vs image %) meaningful.
"""
from __future__ import annotations

import logging
from pathlib import Path

import chromadb

from . import config
from .embeddings import Embedder
from .ingestion import ingest_file, summarise
from .schemas import Chunk, RetrievedChunk

log = logging.getLogger("vectorstore")


class VectorStore:
    def __init__(self, embedder: Embedder) -> None:
        self.embedder = embedder
        self.client = chromadb.PersistentClient(path=str(config.CHROMA_DIR))
        self.text_col = self.client.get_or_create_collection(
            config.TEXT_COLLECTION, metadata={"hnsw:space": "cosine"})
        self.image_col = self.client.get_or_create_collection(
            config.IMAGE_COLLECTION, metadata={"hnsw:space": "cosine"})

    # -- indexing -------------------------------------------------------------
    def reset(self) -> None:
        for name, attr in ((config.TEXT_COLLECTION, "text_col"),
                           (config.IMAGE_COLLECTION, "image_col")):
            self.client.delete_collection(name)
            setattr(self, attr, self.client.create_collection(
                name, metadata={"hnsw:space": "cosine"}))

    def ingest_chunks(self, chunks: list[Chunk]) -> dict:
        text_chunks = [c for c in chunks if c.modality in ("text", "table")]
        image_chunks = [c for c in chunks if c.modality == "image"]
        self.embedder.ensure_loaded()
        if self.embedder.mode == "tfidf":
            self.embedder.fit_tfidf([c.text for c in chunks])
        if text_chunks:
            self.text_col.upsert(
                ids=[c.chunk_id for c in text_chunks],
                embeddings=self.embedder.encode_texts([c.text for c in text_chunks]),
                documents=[c.text for c in text_chunks],
                metadatas=[c.chroma_metadata() for c in text_chunks])
        if image_chunks:
            paths = [str(config.BASE_DIR / c.image_path) for c in image_chunks]
            self.image_col.upsert(
                ids=[c.chunk_id for c in image_chunks],
                embeddings=self.embedder.encode_images(
                    paths, [c.caption or c.text for c in image_chunks]),
                documents=[c.text for c in image_chunks],
                metadatas=[c.chroma_metadata() for c in image_chunks])
        return summarise(chunks)

    def ingest_files(self, paths: list[Path]) -> dict:
        """Ingest files and return per-file + total chunk statistics."""
        self.embedder.ensure_loaded()
        per_file: dict[str, dict] = {}
        all_chunks: list[Chunk] = []
        for path in paths:
            chunks = ingest_file(path, self.embedder)
            per_file[path.name] = summarise(chunks)
            all_chunks.extend(chunks)
            log.info("%s -> %s", path.name, per_file[path.name])
        # Fit TF-IDF once on the whole corpus in fallback mode, then index.
        if all_chunks:
            self.ingest_chunks(all_chunks)
        totals = summarise(all_chunks)
        return {"files": per_file, "total_chunks": totals,
                "embedding_mode": self.embedder.mode}

    # -- retrieval --------------------------------------------------------------
    @staticmethod
    def _rows(result: dict, take: int) -> list[RetrievedChunk]:
        rows: list[RetrievedChunk] = []
        data = result.get("ids") or [[]]
        if not data or not data[0]:
            return rows
        for i in range(min(take, len(data[0]))):
            meta = result["metadatas"][0][i] or {}
            doc = (result.get("documents") or [[""]])[0][i]
            score = 1.0 - float(result["distances"][0][i]) if result.get("distances") else 0.0
            rows.append(RetrievedChunk(
                chunk_id=data[0][i], text=doc,
                modality=meta.get("modality", "text"),
                source_file=meta.get("source_file", ""),
                page=(None if meta.get("page", -1) in (-1, "-1")
                      else int(meta.get("page"))),
                score=round(score, 4),
                image_path=meta.get("image_path"),
                thumb_path=meta.get("thumb_path"),
                caption=meta.get("caption", "")))
        return rows

    def retrieve(self, query: str, modality: str = "all",
                 top_k: int = 6) -> list[RetrievedChunk]:
        self.embedder.ensure_loaded()
        results: list[RetrievedChunk] = []
        if modality in ("all", "text_only") and self.text_col.count() > 0:
            text_take = top_k if modality == "text_only" else top_k
            res = self.text_col.query(
                query_embeddings=self.embedder.encode_texts([query]),
                n_results=min(text_take, self.text_col.count()))
            results.extend(self._rows(res, text_take))
        if modality in ("all", "images_only") and self.image_col.count() > 0:
            image_take = top_k if modality == "images_only" else max(2, top_k // 2)
            res = self.image_col.query(
                query_embeddings=self.embedder.encode_query_for_images(query),
                n_results=min(image_take, self.image_col.count()))
            results.extend(self._rows(res, image_take))
        return results

    # -- stats ---------------------------------------------------------------------
    def stats(self) -> dict:
        def breakdown(col) -> dict:
            counts = {"text": 0, "table": 0, "image": 0}
            if col.count() == 0:
                return counts
            for meta in (col.get(include=["metadatas"]).get("metadatas") or []):
                m = (meta or {}).get("modality", "text")
                counts[m] = counts.get(m, 0) + 1
            return counts

        text_counts = breakdown(self.text_col)
        image_counts = breakdown(self.image_col)
        return {
            "text_chunks": self.text_col.count(),
            "image_chunks": self.image_col.count(),
            "total_chunks": self.text_col.count() + self.image_col.count(),
            "by_modality": {
                "text": text_counts.get("text", 0),
                "table": text_counts.get("table", 0),
                "image": image_counts.get("image", 0),
            },
            "embedding_mode": self.embedder.mode,
        }
