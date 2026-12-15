"""Multimodal ingestion pipeline.

PDFs  -> PyMuPDF for text + embedded images, pdfplumber for tables
         (pdfplumber's table finder is materially better than PyMuPDF's
         for ruled clinical/statistical tables).
TXT   -> plain text, chunked like PDF prose.
Images-> one chunk per image; searchable text = caption (VLM, else CLIP
         zero-shot labels, else OCR/filename heuristic), vector = CLIP
         image embedding (computed in the indexing layer).

Every extracted image is saved to disk together with a 480px thumbnail;
both paths are stored in chunk metadata so the UI can render evidence and
the vector DB stays decoupled from bulky image bytes (see Task-B plan).
"""
from __future__ import annotations

import hashlib
import io
import logging
import re
from pathlib import Path

from PIL import Image

from . import config
from .captioning import caption_image
from .chunking import chunk_table, chunk_text
from .schemas import Chunk

log = logging.getLogger("ingestion")
IMAGE_EXTS = {".png", ".jpg", ".jpeg"}


def _doc_id(name: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", Path(name).stem).strip("_")
    digest = hashlib.md5(name.encode()).hexdigest()[:6]
    return f"{stem[:40]}_{digest}"


def _relative(path: Path) -> str:
    return str(path.resolve().relative_to(config.BASE_DIR)).replace("\\", "/")


def make_thumbnail(image_path: Path) -> Path:
    """480px JPEG thumbnail next to the other thumbnails (Task-B caching)."""
    thumb = config.THUMB_DIR / (image_path.stem + "_thumb.jpg")
    if not thumb.exists():
        with Image.open(image_path) as im:
            im = im.convert("RGB")
            im.thumbnail((config.THUMB_WIDTH, config.THUMB_WIDTH))
            im.save(thumb, format="JPEG", quality=80)
    return thumb


def _image_chunk(image_file: Path, source_file: str, page: int | None,
                 context: str, embedder, chunk_id: str) -> Chunk:
    caption, method = caption_image(image_file, context, embedder)
    thumb = make_thumbnail(image_file)
    return Chunk(
        chunk_id=chunk_id,
        text=caption,
        modality="image",
        source_file=source_file,
        page=page,
        image_path=_relative(image_file),
        thumb_path=_relative(thumb),
        caption=caption,
        metadata={"caption_method": method},
    )


# --------------------------------------------------------------------------
def ingest_text_file(path: Path, embedder=None) -> list[Chunk]:
    doc = _doc_id(path.name)
    text = path.read_text(encoding="utf-8", errors="replace")
    return [
        Chunk(chunk_id=f"{doc}:text:{i}", text=piece, modality="text",
              source_file=path.name, page=None,
              metadata={"char_start_hint": i * config.TEXT_CHUNK_CHARS})
        for i, piece in enumerate(chunk_text(text))
    ]


def ingest_image_file(path: Path, embedder=None) -> list[Chunk]:
    doc = _doc_id(path.name)
    return [_image_chunk(path, path.name, None, "", embedder, f"{doc}:image:0")]


def _ingest_pdf_images(pdf_path: Path, doc_id: str, embedder) -> list[Chunk]:
    import fitz  # PyMuPDF

    chunks: list[Chunk] = []
    seen: set[str] = set()
    with fitz.open(pdf_path) as doc:
        for page_no, page in enumerate(doc, start=1):
            page_text = page.get_text()
            for img_index, img in enumerate(page.get_images(full=True)):
                if len(chunks) >= config.MAX_EMBEDDED_IMAGES_PER_DOC:
                    return chunks
                xref = img[0]
                try:
                    pix = fitz.Pixmap(doc, xref)
                    if pix.width < config.MIN_IMAGE_WIDTH or pix.height < config.MIN_IMAGE_HEIGHT:
                        continue  # icon / bullet tile, not evidence
                    # Normalise any colorspace (CMYK, grey+alpha, ...) to
                    # plain RGB; pix.tobytes("png") rejects several of them.
                    if pix.colorspace != fitz.csRGB:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    if pix.alpha:
                        pix = fitz.Pixmap(pix, 0)  # drop alpha channel
                    png_bytes = pix.tobytes("png")
                except Exception as exc:  # one bad image must not kill the doc
                    log.warning("Skipping unreadable image p.%s #%s in %s: %s",
                                page_no, img_index, pdf_path.name, exc)
                    continue
                digest = hashlib.md5(png_bytes).hexdigest()
                if digest in seen:
                    continue  # repeated logo/banner on every page
                seen.add(digest)
                out = config.EXTRACTED_DIR / f"{doc_id}_p{page_no}_{img_index}_{digest[:8]}.jpg"
                if not out.exists():
                    with Image.open(io.BytesIO(png_bytes)) as im:
                        im.convert("RGB").save(out, format="JPEG", quality=85)
                chunk = _image_chunk(out, pdf_path.name, page_no, page_text,
                                     embedder, f"{doc_id}:image:{len(chunks)}")
                chunks.append(chunk)
    return chunks


def _ingest_pdf_tables(pdf_path: Path, doc_id: str) -> list[Chunk]:
    import pdfplumber

    chunks: list[Chunk] = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_no, page in enumerate(pdf.pages, start=1):
                for table in page.extract_tables() or []:
                    if len(table) < 2 or len(table[0]) < 2:
                        continue
                    headers = [str(c or "") for c in table[0]]
                    rows = [[str(c or "") for c in row] for row in table[1:]]
                    if not any(cell.strip() for row in rows for cell in row):
                        continue
                    context = (f"Table from {pdf_path.name}, page {page_no}. "
                               f"Columns: {', '.join(headers)}.")
                    for piece in chunk_table(headers, rows, context):
                        chunks.append(Chunk(
                            chunk_id=f"{doc_id}:table:{len(chunks)}",
                            text=piece, modality="table",
                            source_file=pdf_path.name, page=page_no,
                            metadata={"table_columns": ", ".join(headers)}))
    except Exception as exc:  # a broken table must never kill ingestion
        log.warning("Table extraction failed for %s: %s", pdf_path.name, exc)
    return chunks


def ingest_pdf_file(path: Path, embedder=None) -> list[Chunk]:
    import fitz  # PyMuPDF

    doc_id = _doc_id(path.name)
    chunks: list[Chunk] = []
    with fitz.open(path) as doc:
        for page_no, page in enumerate(doc, start=1):
            text = page.get_text()
            if len(text.strip()) < 40:
                continue  # image-only page: covered by image chunks
            page_context = f"[Page {page_no} of {path.name}] "
            for i, piece in enumerate(chunk_text(text)):
                chunks.append(Chunk(
                    chunk_id=f"{doc_id}:text:p{page_no}:{i}",
                    text=page_context + piece, modality="text",
                    source_file=path.name, page=page_no))
    chunks.extend(_ingest_pdf_tables(path, doc_id))
    chunks.extend(_ingest_pdf_images(path, doc_id, embedder))
    return chunks


def ingest_file(path: Path, embedder=None) -> list[Chunk]:
    """Dispatch by extension. Returns modality-tagged chunks."""
    ext = path.suffix.lower()
    if ext == ".pdf":
        return ingest_pdf_file(path, embedder)
    if ext == ".txt":
        return ingest_text_file(path, embedder)
    if ext in IMAGE_EXTS:
        return ingest_image_file(path, embedder)
    log.warning("Unsupported file type skipped: %s", path)
    return []


def summarise(chunks: list[Chunk]) -> dict:
    counts = {"text": 0, "table": 0, "image": 0}
    for chunk in chunks:
        counts[chunk.modality] = counts.get(chunk.modality, 0) + 1
    counts["total"] = len(chunks)
    return counts
