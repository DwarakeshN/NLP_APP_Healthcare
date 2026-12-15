"""Answer generation.

Primary path: an LLM (OpenAI-compatible chat API configured via
.env) receives the retrieved text/table chunks plus up to three retrieved
images as vision input, and must answer with citations.

Offline fallback: an extractive synthesiser composes a structured answer
directly from the retrieved evidence (first sentences of prose, first rows
of tables, captions/labels of images). The UI and exports always state
which mode produced the answer, so fallback behaviour is never disguised.

Modality attribution = share of total retrieval-score mass contributed by
text/table evidence vs image evidence for that answer. It is reported per
answer and aggregated over a session in the export files.
"""
from __future__ import annotations

import base64
import io
import logging
import re
from pathlib import Path

from PIL import Image

from . import config
from .schemas import RetrievedChunk

log = logging.getLogger("generation")


def modality_attribution(chunks: list[RetrievedChunk]) -> dict:
    text_mass = sum(c.score for c in chunks if c.modality in ("text", "table"))
    image_mass = sum(c.score for c in chunks if c.modality == "image")
    total = text_mass + image_mass
    if total <= 0:
        return {"text_pct": 0.0, "image_pct": 0.0}
    return {"text_pct": round(100.0 * text_mass / total, 1),
            "image_pct": round(100.0 * image_mass / total, 1)}


def _citation(index: int, chunk: RetrievedChunk) -> str:
    page = f", p.{chunk.page}" if chunk.page else ""
    return f"[{index}] {chunk.source_file}{page} ({chunk.modality}, score {chunk.score:.2f})"


def _image_data_uri(chunk: RetrievedChunk) -> str | None:
    rel = chunk.thumb_path or chunk.image_path
    if not rel:
        return None
    path = config.BASE_DIR / rel
    if not path.exists():
        return None
    with Image.open(path) as im:
        im = im.convert("RGB")
        im.thumbnail((config.THUMB_WIDTH, config.THUMB_WIDTH))
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def llm_answer(question: str, chunks: list[RetrievedChunk]) -> str | None:
    if not config.LLM_API_KEY or not chunks:
        return None
    try:
        import requests

        context_lines = []
        for i, chunk in enumerate(chunks, start=1):
            context_lines.append(f"Evidence {i} ({chunk.modality}): {chunk.text[:1200]}")
        content: list[dict] = [{
            "type": "text",
            "text": (
                "You answer questions about healthcare documents using ONLY "
                "the numbered evidence below. Cite evidence as [1], [2], ... "
                "If the evidence is insufficient, say so. Images are attached "
                "after the text evidence, in the same order as the image "
                "evidence items.\n\n"
                f"Question: {question}\n\n" + "\n\n".join(context_lines)),
        }]
        for chunk in chunks:
            if chunk.modality == "image":
                uri = _image_data_uri(chunk)
                if uri:
                    content.append({"type": "image_url", "image_url": {"url": uri}})
        resp = requests.post(
            f"{config.LLM_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {config.LLM_API_KEY}",
                     "Content-Type": "application/json"},
            json={"model": config.LLM_MODEL,
                  "messages": [{"role": "user", "content": content}],
                  "temperature": 0.2},
            timeout=120)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        log.warning("LLM generation failed, using extractive fallback: %s", exc)
        return None


def _first_sentences(text: str, count: int = 2, limit: int = 320) -> str:
    cleaned = re.sub(r"\s+", " ", text).strip()
    # Drop the "[Page N of file]" ingestion prefix for readability.
    cleaned = re.sub(r"^\[Page \d+ of [^\]]+\]\s*", "", cleaned)
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    out = " ".join(s for s in sentences[:count] if s).strip()
    return out[:limit]


def extractive_answer(question: str, chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return ("No indexed evidence was retrieved for this question. "
                "Index the healthcare dataset (or upload documents) and try "
                "again, or rephrase the question.")
    has_text = any(c.modality in ("text", "table") for c in chunks)
    has_image = any(c.modality == "image" for c in chunks)
    if has_text and has_image:
        lead = (f"Combining textual and visual evidence for “{question}”:\n")
    elif has_image:
        lead = (f"From the visual evidence for “{question}” "
                "(text retrieval was filtered out or found nothing):\n")
    else:
        lead = (f"From the textual evidence for “{question}”:\n")

    lines = [lead]
    for i, chunk in enumerate(chunks, start=1):
        cite = _citation(i, chunk)
        if chunk.modality == "image":
            caption = re.sub(r"\s+", " ", chunk.caption or chunk.text).strip()
            lines.append(f"- **Visual evidence** — {caption[:320]} "
                         f"*(image: `{Path(chunk.image_path).name if chunk.image_path else 'n/a'}`)* {cite}")
        elif chunk.modality == "table":
            body = [ln for ln in chunk.text.splitlines() if ln.strip()
                    and not ln.strip().startswith("[Table")]
            preview = " ".join(body[:3])[:320]
            lines.append(f"- **Table evidence** — {preview} {cite}")
        else:
            lines.append(f"- {_first_sentences(chunk.text)} {cite}")
    lines.append(
        "\n*Answer produced by the offline extractive synthesiser from the "
        "retrieved evidence above (no LLM API configured). Configure "
        "LLM_API_KEY in .env for fluent LLM/VLM synthesis.*")
    return "\n".join(lines)


def generate_answer(question: str,
                    chunks: list[RetrievedChunk]) -> tuple[str, str, dict]:
    """Return (answer, generation_mode, modality_attribution)."""
    attribution = modality_attribution(chunks)
    answer = llm_answer(question, chunks)
    if answer:
        return answer, "llm_vlm", attribution
    return extractive_answer(question, chunks), "extractive_fallback", attribution
