"""Image captioning with three honest fallbacks, in order:

1. Vision-LLM (VLM) caption when an OpenAI-compatible API is configured.
2. CLIP zero-shot topic labels when the CLIP encoder is available
   (the caption then literally reflects what the visual embedding sees).
3. Heuristic caption from OCR text + surrounding page text + filename.

The caption is only the *searchable text* of an image chunk; retrieval of
images themselves uses the CLIP image embedding, so visual matching works
even in fallback mode 3.
"""
from __future__ import annotations

import base64
import io
import logging
import re
from pathlib import Path

from PIL import Image

from .config import LLM_API_KEY, LLM_BASE_URL, THUMB_WIDTH, VLM_MODEL

log = logging.getLogger("captioning")

CLIP_TOPIC_PROMPTS = [
    "a labelled anatomical diagram of the human heart",
    "a medical illustration of human lungs and the rib cage",
    "a labelled diagram of the human skeleton",
    "a medical infographic or poster about patient safety or medication",
    "a chart or graph showing medical statistics",
    "a photograph of medical equipment or a laboratory",
    "a labelled anatomical diagram of the human brain",
    "a medical infographic about healthy lifestyle, diet or exercise",
    "a diagram of a human organ such as the eye, kidney or liver",
    "a table of medical statistics or health indicators",
]


def ocr_image(image_path: str | Path) -> str:
    """OCR if pytesseract + the tesseract binary happen to be installed."""
    try:
        import shutil

        if shutil.which("tesseract") is None:
            return ""
        import pytesseract

        with Image.open(image_path) as im:
            text = pytesseract.image_to_string(im)
        return re.sub(r"\s+", " ", text).strip()[:800]
    except Exception:  # pragma: no cover - environment dependent
        return ""


def _data_uri_jpeg(image_path: str | Path, width: int = THUMB_WIDTH) -> str:
    with Image.open(image_path) as im:
        im = im.convert("RGB")
        im.thumbnail((width, width))
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=80)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def vlm_caption(image_path: str | Path, context: str = "") -> str:
    """Caption via a vision model, or '' when no API is configured/fails."""
    if not LLM_API_KEY:
        return ""
    try:
        import requests

        prompt = (
            "Describe this healthcare image for a medical document search "
            "index in 2-3 sentences. Name the anatomical structures, chart "
            "values, or key messages visible, including any text labels you "
            "can read."
        )
        if context:
            prompt += f" Surrounding document context: {context[:300]}"
        resp = requests.post(
            f"{LLM_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}",
                     "Content-Type": "application/json"},
            json={
                "model": VLM_MODEL,
                "messages": [{"role": "user", "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url",
                     "image_url": {"url": _data_uri_jpeg(image_path)}},
                ]}],
                "max_tokens": 200,
            },
            timeout=60,
        )
        resp.raise_for_status()
        text = resp.json()["choices"][0]["message"]["content"].strip()
        return text
    except Exception as exc:  # fall through to CLIP/heuristic captions
        log.warning("VLM caption failed for %s: %s", image_path, exc)
        return ""


def heuristic_caption(image_path: str | Path, context: str = "",
                      ocr_text: str = "") -> str:
    name = Path(image_path).stem.replace("_", " ").replace("-", " ").strip()
    parts = [f"Image file: {Path(image_path).name} ({name})."]
    if ocr_text:
        parts.append(f"Visible labels/text (OCR): {ocr_text}")
    snippet = re.sub(r"\s+", " ", context).strip()[:300]
    if snippet:
        parts.append(f"Surrounding document text: {snippet}")
    return " ".join(parts)


def caption_image(image_path: str | Path, context: str = "",
                  embedder=None) -> tuple[str, str]:
    """Return (caption_text, method) using the best available strategy."""
    ocr_text = ocr_image(image_path)
    caption = vlm_caption(image_path, context)
    if caption:
        if ocr_text:
            caption += f" Visible labels/text (OCR): {ocr_text}"
        return caption, "vlm"

    if embedder is not None and getattr(embedder, "mode", "") == "transformers":
        try:
            caption = embedder.zero_shot_caption(image_path, CLIP_TOPIC_PROMPTS)
            if caption:
                if ocr_text:
                    caption += f" Visible labels/text (OCR): {ocr_text}"
                if context:
                    snippet = re.sub(r"\s+", " ", context).strip()[:200]
                    caption += f" Surrounding document text: {snippet}"
                return caption, "clip_zero_shot"
        except Exception as exc:  # pragma: no cover - model dependent
            log.warning("CLIP caption failed for %s: %s", image_path, exc)

    return heuristic_caption(image_path, context, ocr_text), "heuristic"
