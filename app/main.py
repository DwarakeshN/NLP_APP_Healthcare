"""FastAPI backend: ingestion, indexing, retrieval, QA, media serving.

Run:  uvicorn app.main:app --host 127.0.0.1 --port 8000
Docs: http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import logging
import shutil
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from . import config
from .embeddings import Embedder
from .generation import generate_answer
from .ingestion import IMAGE_EXTS
from .vectorstore import VectorStore

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s %(name)s %(levelname)s %(message)s")
log = logging.getLogger("api")

embedder = Embedder()
store = VectorStore(embedder)

app = FastAPI(title="Multimodal RAG - Healthcare (Group 133)",
              description="Text + table + image RAG over healthcare documents.",
              version="1.0.0")


class QueryRequest(BaseModel):
    question: str
    modality: Literal["all", "text_only", "images_only"] = "all"
    top_k: int = 6


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "embedding_mode": embedder.mode,
        "llm_configured": bool(config.LLM_API_KEY),
        "llm_model": config.LLM_MODEL if config.LLM_API_KEY else None,
        "index": store.stats(),
    }


@app.get("/stats")
def stats() -> dict:
    return store.stats()


def _dataset_files() -> list[Path]:
    files: list[Path] = []
    for path in sorted(config.DATASET_DIR.rglob("*")):
        if path.is_file() and path.suffix.lower() in ({".pdf", ".txt"} | IMAGE_EXTS):
            files.append(path)
    return files


@app.post("/ingest-default")
def ingest_default(reset: bool = Query(default=True)) -> dict:
    """Index the curated healthcare dataset in dataset/ (idempotent)."""
    if reset:
        store.reset()
    files = _dataset_files()
    log.info("Indexing default dataset: %d files (reset=%s)", len(files), reset)
    result = store.ingest_files(files)
    result["files_indexed"] = len(files)
    result["stats"] = store.stats()
    return result


@app.post("/ingest")
def ingest_uploads(files: list[UploadFile] = File(...)) -> dict:
    """Bulk-upload .pdf/.txt/.png/.jpg files and index them immediately."""
    saved: list[Path] = []
    for upload in files:
        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in ({".pdf", ".txt"} | IMAGE_EXTS):
            raise HTTPException(status_code=400,
                                detail=f"Unsupported file type: {upload.filename}")
        dest = config.UPLOAD_DIR / Path(upload.filename).name
        with dest.open("wb") as fh:
            shutil.copyfileobj(upload.file, fh)
        saved.append(dest)
    result = store.ingest_files(saved)
    result["files_indexed"] = len(saved)
    result["stats"] = store.stats()
    return result


@app.post("/query")
def query(req: QueryRequest) -> dict:
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="question must not be empty")
    top_k = max(1, min(req.top_k, 15))
    chunks = store.retrieve(req.question.strip(), req.modality, top_k)
    answer, mode, attribution = generate_answer(req.question.strip(), chunks)
    return {
        "question": req.question,
        "modality_filter": req.modality,
        "answer": answer,
        "generation_mode": mode,
        "embedding_mode": embedder.mode,
        "attribution": attribution,
        "results": [
            {
                "rank": i + 1,
                "chunk_id": c.chunk_id,
                "modality": c.modality,
                "source_file": c.source_file,
                "page": c.page,
                "score": c.score,
                "text": c.text,
                "caption": c.caption,
                "image_path": c.image_path,
                "thumb_path": c.thumb_path,
            }
            for i, c in enumerate(chunks)
        ],
    }


@app.get("/media/{media_path:path}")
def media(media_path: str) -> FileResponse:
    """Serve extracted images/thumbnails/uploads stored under the project."""
    target = (config.BASE_DIR / media_path).resolve()
    allowed_roots = (config.DATA_DIR.resolve(), config.DATASET_DIR.resolve())
    if not any(root in target.parents for root in allowed_roots) \
            or not target.is_file():
        raise HTTPException(status_code=404, detail="media not found")
    return FileResponse(target)
