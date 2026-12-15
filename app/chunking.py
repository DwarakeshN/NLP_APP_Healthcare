"""Modality-specific chunking.

Why three different strategies (justified in the Task-A report):
- Text   -> sentence-aware packing to 512 chars with 64-char overlap.
            Healthcare prose is fact-dense; keeping whole sentences intact
            protects meaning, and the overlap rescues facts split across a
            boundary (e.g. a symptom list) at a small redundancy cost.
- Tables -> whole-table Markdown chunks (header repeated every 8 rows when
            a table must be split). A row without its header is meaningless,
            so tables are never treated like prose.
- Images -> exactly one chunk per image. The unit of visual meaning is the
            whole diagram/chart, so finer splitting would be arbitrary.
"""
from __future__ import annotations

import re

from .config import TABLE_MAX_CHARS, TABLE_ROWS_PER_CHUNK, TEXT_CHUNK_CHARS, TEXT_CHUNK_OVERLAP

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []
    parts = [p.strip() for p in _SENTENCE_END.split(cleaned) if p.strip()]
    return parts


def chunk_text(text: str, chunk_chars: int = TEXT_CHUNK_CHARS,
               overlap: int = TEXT_CHUNK_OVERLAP) -> list[str]:
    """Pack sentences into ~chunk_chars chunks with sentence-level overlap."""
    sentences = split_sentences(text)
    if not sentences:
        return []
    # Very long single "sentences" (common in PDF text dumps) are hard-split.
    expanded: list[str] = []
    for sentence in sentences:
        while len(sentence) > chunk_chars:
            expanded.append(sentence[:chunk_chars])
            sentence = sentence[chunk_chars - overlap:]
        expanded.append(sentence)

    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    def flush() -> None:
        if current:
            chunks.append(" ".join(current))

    for sentence in expanded:
        if current_len + len(sentence) + 1 > chunk_chars and current:
            flush()
            # Carry trailing sentences worth up to `overlap` chars forward.
            carry: list[str] = []
            carry_len = 0
            for prev in reversed(current):
                if carry_len + len(prev) > overlap:
                    break
                carry.insert(0, prev)
                carry_len += len(prev) + 1
            current = carry
            current_len = carry_len
        current.append(sentence)
        current_len += len(sentence) + 1
    flush()
    return chunks


def table_to_markdown(headers: list[str], rows: list[list[str]]) -> str:
    def clean(cell: object) -> str:
        return re.sub(r"\s+", " ", str(cell or "")).strip().replace("|", "/")

    header = [clean(h) for h in headers]
    lines = ["| " + " | ".join(header) + " |",
             "| " + " | ".join("---" for _ in header) + " |"]
    for row in rows:
        cells = [clean(row[i]) if i < len(row) else "" for i in range(len(header))]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def chunk_table(headers: list[str], rows: list[list[str]],
                context: str = "") -> list[str]:
    """One Markdown chunk per table; split only by row-groups (header kept)."""
    if not headers or not rows:
        return []
    full = table_to_markdown(headers, rows)
    prefix = (context.strip() + "\n") if context.strip() else ""
    if len(prefix + full) <= TABLE_MAX_CHARS:
        return [prefix + full]
    chunks: list[str] = []
    for start in range(0, len(rows), TABLE_ROWS_PER_CHUNK):
        group = rows[start:start + TABLE_ROWS_PER_CHUNK]
        chunks.append(prefix + table_to_markdown(headers, group))
    return chunks
