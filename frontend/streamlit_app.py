"""Streamlit app for the Multimodal RAG system (Group 133, Healthcare).

Runs the RAG pipeline in-process (suitable for Streamlit Community Cloud)
and automatically indexes the default dataset/ on first startup.
"""
from __future__ import annotations

import csv
import io
import json
import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import config  # noqa: E402
from app.embeddings import Embedder  # noqa: E402
from app.generation import generate_answer  # noqa: E402
from app.ingestion import IMAGE_EXTS  # noqa: E402
from app.vectorstore import VectorStore  # noqa: E402

st.set_page_config(page_title="Multimodal RAG — Healthcare",
                   page_icon="🏥", layout="wide")

EXAMPLE_QUERIES = [
    "What are the five moments for medication safety?",
    "Which labelled structures carry oxygenated blood away from the heart?",
    "What are the warning signs of a heart attack or stroke?",
    "Which countries report the highest diabetes prevalence?",
    "How do the lungs sit relative to the diaphragm and pleural sac?",
    "What does the global tuberculosis report say about TB incidence?",
]

MODALITY_LABELS = {
    "All Modalities": "all",
    "Text Only": "text_only",
    "Images / Charts Only": "images_only",
}


def _dataset_files() -> list[Path]:
    return [
        p for p in sorted(config.DATASET_DIR.rglob("*"))
        if p.is_file() and p.suffix.lower() in ({".pdf", ".txt"} | IMAGE_EXTS)
    ]


@st.cache_resource(show_spinner="Starting up and indexing healthcare dataset…")
def get_engine() -> tuple[Embedder, VectorStore]:
    embedder = Embedder()
    store = VectorStore(embedder)
    if store.stats()["total_chunks"] == 0:
        files = _dataset_files()
        if files:
            store.ingest_files(files)
    return embedder, store


def media_file(rel_path: str | None) -> str | None:
    if not rel_path:
        return None
    target = (config.BASE_DIR / rel_path).resolve()
    return str(target) if target.is_file() else None


# --------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []

embedder, store = get_engine()

st.title("🏥 Multimodal RAG for Healthcare Documents")
st.caption("Group 133 · Assignment 1 (GS-6) · Text, tables, charts and "
           "anatomical images in one searchable index")

# Sidebar ---------------------------------------------------------------
with st.sidebar:
    st.header("System status")
    idx = store.stats()
    mode = embedder.mode
    if mode == "unloaded":
        mode = "MiniLM + CLIP (loads on first use)"
    st.success(f"Engine online · embeddings: `{mode}`")
    st.caption(
        "Answer generation: "
        + (f"LLM/VLM `{config.LLM_MODEL}`" if config.LLM_API_KEY
           else "offline extractive synthesiser")
    )
    st.metric("Indexed chunks", idx["total_chunks"])
    st.write(f"Text: {idx['by_modality']['text']} · "
             f"Tables: {idx['by_modality']['table']} · "
             f"Images: {idx['by_modality']['image']}")

    st.divider()
    st.header("Index the dataset")
    if st.button("Re-index default healthcare dataset", use_container_width=True):
        with st.spinner("Extracting text/tables/images and embedding…"):
            store.reset()
            files = _dataset_files()
            result = store.ingest_files(files)
        st.success(f"Indexed {len(files)} files · "
                   f"{result['total_chunks']['total']} chunks "
                   f"({result['total_chunks']['text']} text, "
                   f"{result['total_chunks']['table']} tables, "
                   f"{result['total_chunks']['image']} images)")
        st.rerun()

tab_ask, tab_upload = st.tabs(["🔎 Ask questions", "⬆️ Upload & index documents"])

# Ask tab ---------------------------------------------------------------
with tab_ask:
    example = st.selectbox("Try an example query", EXAMPLE_QUERIES)
    question = st.text_input("Your question", value=example)
    col_filter, col_k = st.columns([2, 1])
    modality_label = col_filter.radio(
        "Modality filter",
        list(MODALITY_LABELS.keys()), horizontal=True)
    top_k = col_k.slider("Evidence chunks (top-k)", 3, 10, 6)

    if st.button("Ask", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            modality = MODALITY_LABELS[modality_label]
            with st.spinner("Retrieving text and visual evidence…"):
                chunks = store.retrieve(question.strip(), modality, top_k)
                answer, gen_mode, attribution = generate_answer(
                    question.strip(), chunks)
                payload = {
                    "question": question.strip(),
                    "modality_filter": modality,
                    "answer": answer,
                    "generation_mode": gen_mode,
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
            st.session_state.history.append(payload)
            st.session_state.last_result = payload

    result = st.session_state.get("last_result")
    if result:
        st.divider()
        left, right = st.columns([1.15, 1.0], gap="large")
        with left:
            st.subheader("Multimodal Synthesised Answer")
            st.caption(f"Generation: `{result['generation_mode']}` · "
                       f"Embeddings: `{result['embedding_mode']}` · "
                       f"Filter: `{result['modality_filter']}`")
            st.markdown(result["answer"])
            attr = result["attribution"]
            st.markdown("**Modality attribution for this answer**")
            st.progress(attr["text_pct"] / 100.0,
                        text=f"Text / tables: {attr['text_pct']}%")
            st.progress(attr["image_pct"] / 100.0,
                        text=f"Images / charts: {attr['image_pct']}%")

        with right:
            st.subheader("Retrieved Evidence")
            if not result["results"]:
                st.info("No evidence retrieved. Index the dataset first, "
                        "then ask again.")
            for item in result["results"]:
                icon = {"text": "📄", "table": "📊", "image": "🖼️"}[item["modality"]]
                st.markdown(
                    f"**{icon} #{item['rank']} · {item['modality']} · "
                    f"score {item['score']:.2f}** — "
                    f"`{item['source_file']}`" +
                    (f", p.{item['page']}" if item["page"] else ""))
                if item["modality"] == "image":
                    img_file = media_file(item["thumb_path"] or item["image_path"])
                    if img_file:
                        st.image(img_file, caption=item["caption"][:240])
                    else:
                        st.caption(item["caption"][:300])
                else:
                    st.text(item["text"][:900])
                st.divider()

# Upload tab ------------------------------------------------------------
with tab_upload:
    st.write("Upload PDF, TXT or image files (.pdf, .txt, .png, .jpg). "
             "Files are parsed, embedded and indexed immediately; images "
             "keep a link back to the original file.")
    uploads = st.file_uploader(
        "Multimodal upload", type=["pdf", "txt", "png", "jpg", "jpeg"],
        accept_multiple_files=True)
    if uploads and st.button("Upload & index", type="primary"):
        saved: list[Path] = []
        for f in uploads:
            dest = config.UPLOAD_DIR / Path(f.name).name
            dest.write_bytes(f.getvalue())
            saved.append(dest)
        with st.spinner("Ingesting uploaded files…"):
            result = store.ingest_files(saved)
        st.success(f"Indexed {len(saved)} file(s): "
                   f"{result['total_chunks']['total']} chunks "
                   f"({result['total_chunks']['text']} text, "
                   f"{result['total_chunks']['table']} tables, "
                   f"{result['total_chunks']['image']} images)")
        st.json(result["files"])
        st.rerun()

# Export ----------------------------------------------------------------
st.divider()
st.subheader("Export Q&A session")
history = st.session_state.history
if history:
    session_json = json.dumps(history, indent=2, ensure_ascii=False)
    st.download_button("Download session (.json with attribution)",
                       data=session_json,
                       file_name="multimodal_rag_session.json",
                       mime="application/json")

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["question", "generation_mode", "text_pct", "image_pct",
                     "n_text_chunks", "n_table_chunks", "n_image_chunks",
                     "sources"])
    for entry in history:
        writer.writerow([
            entry["question"], entry["generation_mode"],
            entry["attribution"]["text_pct"], entry["attribution"]["image_pct"],
            sum(r["modality"] == "text" for r in entry["results"]),
            sum(r["modality"] == "table" for r in entry["results"]),
            sum(r["modality"] == "image" for r in entry["results"]),
            "; ".join(sorted({r["source_file"] for r in entry["results"]})),
        ])
    st.download_button("Download summary (.csv with attribution)",
                       data=buf.getvalue(),
                       file_name="multimodal_rag_summary.csv",
                       mime="text/csv")
    st.caption(f"{len(history)} question(s) in this session.")
else:
    st.caption("Ask a question first — the session (with modality "
               "attribution) can then be exported as JSON or CSV.")
