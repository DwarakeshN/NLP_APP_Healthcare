"""Build the Part-A Task-A Report PDF (Group 133, Healthcare).

Usage: .venv\\Scripts\\python -I _work/build_taskA_report.py <project_root>
Output: reports/TaskA_Group133_Report.pdf
"""
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (
    Image, ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT = Path(sys.argv[1]).resolve()
OUT = ROOT / "reports" / "TaskA_Group133_Report.pdf"

TEAL = colors.HexColor("#0F766E")
TEAL_DARK = colors.HexColor("#134E4A")
LIGHT = colors.HexColor("#ECFDF5")
GREY_ROW = colors.HexColor("#F3F4F6")
GREY_TEXT = colors.HexColor("#4B5563")

styles = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=24,
                            leading=30, alignment=TA_CENTER, textColor=TEAL_DARK),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=13,
                               leading=18, alignment=TA_CENTER, textColor=GREY_TEXT),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=14.5,
                         leading=19, spaceBefore=14, spaceAfter=7, textColor=TEAL_DARK),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12,
                         leading=16, spaceBefore=10, spaceAfter=5, textColor=TEAL),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5,
                           leading=15.5, alignment=TA_JUSTIFY, spaceAfter=6),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=10.5,
                             leading=15, alignment=TA_LEFT, spaceAfter=3),
    "caption": ParagraphStyle("caption", fontName="Helvetica-Oblique", fontSize=9,
                              leading=12, alignment=TA_CENTER, textColor=GREY_TEXT,
                              spaceBefore=3, spaceAfter=10),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=9, leading=12),
    "cellb": ParagraphStyle("cellb", fontName="Helvetica-Bold", fontSize=9, leading=12),
    "cellw": ParagraphStyle("cellw", fontName="Helvetica-Bold", fontSize=9,
                            leading=12, textColor=colors.white),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=8.8, leading=12.5,
                           alignment=TA_LEFT),
    "tbl_title": ParagraphStyle("tblt", fontName="Helvetica-Bold", fontSize=10,
                                leading=13, spaceBefore=8, spaceAfter=4,
                                textColor=TEAL_DARK),
}


def P(text, style="body"):
    return Paragraph(text, styles[style])


def bullets(items):
    return ListFlowable(
        [ListItem(P(t, "bullet"), leftIndent=14) for t in items],
        bulletType="bullet", start="•", leftIndent=16, bulletFontSize=8)


def styled_table(header, rows, col_widths, align_center_from=1):
    data = [[P(h, "cellw") for h in header]]
    for row in rows:
        data.append([P(str(c), "cell") for c in row])
    t = Table(data, colWidths=col_widths, repeatRows=1, hAlign="CENTER")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ]
    for i in range(1, len(data)):
        if i % 2 == 0:
            style.append(("BACKGROUND", (0, i), (-1, i), GREY_ROW))
    t.setStyle(TableStyle(style))
    return t


def code_block(lines):
    text = "<br/>".join(
        ln.replace("&", "&amp;").replace(" ", "&nbsp;") or "&nbsp;" for ln in lines)
    t = Table([[Paragraph(text, styles["code"])]], colWidths=[170 * mm], hAlign="CENTER")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#111827")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#E5E7EB")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))
    # ParagraphStyle colour is fixed; rebuild with light text via <font>
    inner = "<br/>".join(
        f'<font color="#E5E7EB">{ln.replace("&", "&amp;").replace(" ", "&nbsp;")}</font>'
        or "&nbsp;" for ln in lines)
    t = Table([[Paragraph(inner, styles["code"])]], colWidths=[170 * mm], hAlign="CENTER")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#111827")),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))
    return t


def architecture_diagram():
    """Vertical pipeline diagram drawn with reportlab graphics."""
    d = Drawing(470, 330)
    labels = [
        "Dataset / User Upload (.pdf, .txt, .png, .jpg)",
        "Ingestion: PyMuPDF text+images, pdfplumber tables",
        "Chunking: text 512/64 - tables Markdown - 1 per image",
        "Embeddings: MiniLM (text) - CLIP ViT-B/32 (images)",
        "ChromaDB: text collection + image collection",
        "Retrieval: modality filter + per-modality quotas",
        "Generation: LLM/VLM or extractive synthesis + attribution",
        "Streamlit UI: answer - evidence - thumbnails - export",
    ]
    x, w, h, gap, y = 60, 350, 27, 11, 322
    for i, label in enumerate(labels):
        y -= h
        d.add(Rect(x, y, w, h, strokeColor=TEAL, fillColor=LIGHT, strokeWidth=1))
        tw = stringWidth(label, "Helvetica", 9.5)
        d.add(String(x + (w - tw) / 2, y + 10, label,
                     fontName="Helvetica", fontSize=9.5, fillColor=TEAL_DARK))
        if i < len(labels) - 1:
            d.add(Line(x + w / 2, y, x + w / 2, y - gap,
                       strokeColor=TEAL_DARK, strokeWidth=1.2))
            d.add(String(x + w / 2 - 3, y - gap + 1, "v",
                         fontName="Helvetica-Bold", fontSize=8, fillColor=TEAL_DARK))
        y -= gap
    # side note: image store
    d.add(Rect(355, 128, 108, 62, strokeColor=GREY_TEXT, fillColor=colors.white,
               strokeWidth=0.8))
    for j, txt in enumerate(["Extracted images", "+ 480px thumbnails", "linked by metadata", "served via /media"]):
        d.add(String(362, 172 - j * 14, txt, fontName="Helvetica", fontSize=7.5,
                     fillColor=GREY_TEXT))
    d.add(Line(410, 190, 410, 208, strokeColor=GREY_TEXT, strokeWidth=0.8))
    return d


def chunk_chart():
    """Horizontal bar chart of indexed chunks by modality."""
    data = [("Text", 2266, TEAL), ("Tables", 72, colors.HexColor("#0EA5E9")),
            ("Images", 102, colors.HexColor("#F59E0B"))]
    d = Drawing(470, 105)
    maxv = 2266
    x0, label_w, bar_max = 70, 60, 300
    y = 88
    for name, val, col in data:
        d.add(String(8, y + 4, name, fontName="Helvetica-Bold", fontSize=10,
                     fillColor=TEAL_DARK))
        d.add(Rect(x0 + label_w, y, bar_max, 14, strokeColor=None,
                   fillColor=colors.HexColor("#E5E7EB")))
        d.add(Rect(x0 + label_w, y, max(3, bar_max * val / maxv), 14,
                   strokeColor=None, fillColor=col))
        d.add(String(x0 + label_w + bar_max + 8, y + 4, f"{val:,}",
                     fontName="Helvetica", fontSize=10, fillColor=GREY_TEXT))
        y -= 32
    return d


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY_TEXT)
    canvas.drawString(20 * mm, 12 * mm,
                      "Group 133 - Multimodal RAG for Healthcare - Assignment 1 (GS-6), Task-A Report")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(0.6)
    canvas.line(20 * mm, 15 * mm, 190 * mm, 15 * mm)
    canvas.restoreState()


story = []

# ---------------------------------------------------------------- cover
story += [Spacer(1, 30 * mm)]
story += [P("Assignment 1 - GS-6", "subtitle")]
story += [Spacer(1, 6 * mm)]
story += [P("Part-A, Task-A Report", "title")]
story += [Spacer(1, 4 * mm)]
story += [P("Multimodal RAG for Visual and Document Intelligence", "title")]
story += [Spacer(1, 8 * mm)]
story += [P("A healthcare-domain system that retrieves and answers from "
            "text, tables, charts and anatomical images", "subtitle")]
story += [Spacer(1, 16 * mm)]

cover_info = [
    [P("<b>Group Number</b>", "cell"), P("133", "cell")],
    [P("<b>Assigned Domain</b>", "cell"), P("Healthcare (medical infographics, anatomical diagrams, clinical briefs)", "cell")],
    [P("<b>System</b>", "cell"), P("FastAPI backend + Streamlit frontend + ChromaDB (MiniLM + CLIP embeddings)", "cell")],
    [P("<b>Date</b>", "cell"), P("15 December 2026", "cell")],
]
t = Table(cover_info, colWidths=[42 * mm, 118 * mm], hAlign="CENTER")
t.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (0, -1), LIGHT),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story += [t, Spacer(1, 14 * mm)]

members = [[P("<b>Group Members (fill in)</b>", "cellw"), P("<b>Name</b>", "cellw"),
            P("<b>University / Registration No.</b>", "cellw")]]
for i in range(1, 6):
    members.append([P(f"Member {i}", "cell"), P("__________________________", "cell"),
                    P("__________________________", "cell")])
mt = Table(members, colWidths=[45 * mm, 55 * mm, 60 * mm], hAlign="CENTER")
mt.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), TEAL),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")),
    ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ("LEFTPADDING", (0, 0), (-1, -1), 8),
]))
story += [mt, Spacer(1, 10 * mm)]
story += [P("Deliverables accompanying this report: source-code zip "
            "(Group133_Multimodal_RAG_Source.zip), Task-B enhancement-plan "
            "report, and the Part-B literature survey.", "subtitle")]
story += [PageBreak()]

# ---------------------------------------------------------------- 1 intro
story += [P("1. Problem Statement and Objectives", "h1")]
story += [P(
    "Real-world healthcare documents rarely consist of plain text alone. "
    "Clinical statistics sit in tables, disease burden is shown in charts, "
    "and anatomy is communicated through labelled diagrams. A conventional "
    "text-only RAG pipeline discards exactly the evidence a clinician or "
    "student would look at first. This project therefore designs and "
    "implements a <b>Multimodal RAG system</b> for the assigned healthcare "
    "domain that (i) ingests heterogeneous files - long PDFs, short visual "
    "PDFs, plain-text notes and standalone images; (ii) extracts text, "
    "tables and embedded images; (iii) embeds each modality with a model "
    "suited to it; and (iv) answers user questions from combined textual "
    "and visual evidence, with a working modality filter and an auditable "
    "record of how much each answer relied on text versus images.")]
story += [P("<b>Objectives.</b> (1) A clean web interface with multimodal "
            "upload and an All / Text-Only / Images-Charts-Only filter. "
            "(2) A sound multimodal indexing layer with an explicit, "
            "justified chunking and embedding strategy. (3) Seamless "
            "integration: bulk upload, in-UI rendering of retrieved images, "
            "real-time answers and exportable sessions with modality "
            "attribution.", "body")]
story += [architecture_diagram(),
          P("Figure 1 - System pipeline: ingestion, modality-aware chunking, "
            "dual embedding spaces, quota-based retrieval, generation and UI.", "caption")]

# ---------------------------------------------------------------- 2 dataset
story += [P("2. Dataset Curation", "h1")]
story += [P(
    "The dataset contains <b>14 files</b> across the four mandated types, "
    "all healthcare-domain and all publicly available (full per-file "
    "sources, licences and recreation commands are in "
    "dataset/DATASET_MANIFEST.md). The three plain-text files are original "
    "paraphrased study notes written for this coursework, each paired with "
    "a PDF/image on the same topic so cross-modal behaviour is testable. "
    "Every file was verified programmatically: PDFs must open with "
    "extractable text, and images must fully decode.")]
story += [P("Table 1 - Dataset composition by mandated file type", "tbl_title")]
story += [styled_table(
    ["Type", "Folder", "Files", "Examples in this dataset"],
    [
        ["Long PDF", "01_long_pdfs/", "3",
         "WHO World Health Statistics 2024 (96 pp), WHO NCD Progress Monitor 2022 (234 pp), WHO Global TB Report 2024 (69 pp) - dense with charts and statistical tables"],
        ["Short PDF", "02_short_pdfs/", "4",
         "WHO Patient Safety brochure (20 pp), WHO heart booklet (48 pp), WHO medication-safety infographic (1 p), NHS physical-activity infographic (1 p)"],
        ["Plain text", "03_text_notes/", "3",
         "Authored notes: cardiovascular prevention, type-2 diabetes, patient safety &amp; medication"],
        ["Standalone image", "04_images/", "4",
         "Labelled heart diagram, lungs/chest-wall diagram, numbered skeleton, cardiac-cycle schematic (Wikimedia Commons)"],
    ], [28 * mm, 32 * mm, 14 * mm, 96 * mm])]
story += [P(
    "Two deliberate hard cases are included: the NHS infographic contains "
    "only 363 extractable characters against 127 embedded image tiles, and "
    "the WHO medication-safety infographic is vector artwork with a text "
    "layer but no embedded raster image. A text-only system would have "
    "almost nothing to retrieve from the first and could not show the "
    "second as a picture; both therefore exercise the visual path.")]
story += [P(
    "<b>Provenance and licensing.</b> WHO reports are CC BY-NC-SA 3.0 IGO; "
    "the NHS infographic is Crown-copyright NHS material used for "
    "coursework; Commons images retain the licence shown on their file "
    "pages. Notes carry a 'not medical advice' disclaimer. Two candidate "
    "sources (CDC Health, United States 2019; an NHS Fairfield infographic) "
    "returned HTTP 403 to direct download and were replaced before freezing "
    "the dataset (recorded in the manifest).", "body")]

# ---------------------------------------------------------------- 3 ingestion
story += [P("3. Multimodal Ingestion Pipeline", "h1")]
story += [P("Table 2 - Extraction tools per modality", "tbl_title")]
story += [styled_table(
    ["Modality", "Tool", "What is extracted", "Notes"],
    [
        ["PDF prose", "PyMuPDF (fitz)", "Page-wise text in reading order",
         "Pages with &lt;40 chars are skipped as image-only (covered by image chunks)"],
        ["PDF tables", "pdfplumber", "Ruled tables -&gt; Markdown with headers", "pdfplumber's table finder outperforms PyMuPDF's on statistical reports; failures degrade to prose chunks, never abort ingestion"],
        ["PDF images", "PyMuPDF pixmaps", "Embedded raster images saved to disk", "Normalised to RGB (see Challenges); min 120x120 px; MD5 de-duplication removes repeated logos; max 80/doc"],
        ["TXT", "Built-in reader", "UTF-8 text", "Same prose chunker as PDFs"],
        ["Standalone images", "Pillow + captioning", "Image file + caption (+OCR if tesseract present)",
         "One chunk per image; thumbnail generated at ingest"],
        ["Thumbnails", "Pillow", "480 px JPEG per image", "UI renders thumbnails; originals linked in metadata (precursor of the Task-B storage design)"],
    ], [30 * mm, 34 * mm, 52 * mm, 54 * mm])]
story += [P(
    "Every image - embedded or standalone - is stored on disk under "
    "<i>data/extracted_images/</i> (or the upload folder) together with a "
    "480 px thumbnail, and both paths are written into the chunk metadata. "
    "The vector database therefore stores only vectors, short searchable "
    "text and metadata links; bulky image bytes never enter the index "
    "(see Section 6). A hardened /media endpoint serves files only from "
    "data/ and dataset/ (code files correctly return 404, verified).", "body")]

# ---------------------------------------------------------------- 4 chunking
story += [P("4. Chunking Strategy and Justification", "h1")]
story += [P("Table 3 - Chunking parameters (single source: app/config.py)", "tbl_title")]
story += [styled_table(
    ["Modality", "Chunking rule", "Parameters", "Why it suits healthcare documents"],
    [
        ["Text", "Sentence-aware packing: whole sentences accumulated until the size limit, trailing sentences carried into the next chunk",
         "512 chars (~120 words), 64-char overlap",
         "Clinical prose is fact-dense: one sentence often carries a complete fact ('smoking roughly doubles stroke risk'). Splitting mid-sentence would orphan numbers from their units; 512 chars stays well inside MiniLM's 256-token window, and sentence-level overlap rescues facts that straddle a boundary at low redundancy cost"],
        ["Tables", "Whole table as one Markdown chunk (header row + separator + rows); very large tables split into row-groups with the header repeated",
         "Max 2,000 chars; 8 rows per group when split",
         "A table row without its column headers is meaningless, and numerical QA needs header+row together. Markdown preserves alignment for both the embedder and the answering LLM"],
        ["Images", "Exactly one chunk per image; searchable text = caption (+OCR labels, +surrounding page text for embedded images)",
         "Min 120x120 px; MD5 dedupe; cap 80 images/doc",
         "The unit of visual meaning in a diagram/chart is the whole figure. The 120 px floor removes icons/bullets that pollute retrieval; de-duplication removes the repeated WHO banner on every page"],
    ], [22 * mm, 52 * mm, 38 * mm, 58 * mm])]
story += [P(
    "<b>Alternatives considered.</b> Fixed-size character chunking was "
    "rejected for prose because it routinely severs dosage units and "
    "percentages from their sentences. Splitting tables like prose was "
    "rejected because a header-less row chunk embeds into nonsense. "
    "Splitting images into tiles was rejected at this scale: our diagrams "
    "are single labelled figures whose meaning is global, and CLIP encodes "
    "the whole image in one vector (page-image tiling belongs to the "
    "ColPali-style enhancement in Task-B). One accepted redundancy: PDF "
    "table cell text also appears inside prose chunks (PyMuPDF reads what "
    "pdfplumber structures). This costs some index size but guarantees "
    "recall even where table detection fails, and the structured chunk is "
    "preferred at answer time because it carries headers.", "body")]

# ---------------------------------------------------------------- 5 embeddings
story += [P("5. Embedding Models and Vector Database", "h1")]
story += [P("Table 4 - Embedding and index configuration", "tbl_title")]
story += [styled_table(
    ["Component", "Choice", "Parameters", "Justification"],
    [
        ["Text embedding", "sentence-transformers/all-MiniLM-L6-v2", "384 dims, cosine, normalised vectors, batch 64",
         "Small and fast on CPU (~90 MB), strong semantic match for clinical prose; healthcare queries are short and conceptual ('warning signs of stroke'), where semantic beats lexical matching. Larger models (e.g. mpnet) were unnecessary at this corpus scale"],
        ["Image embedding", "CLIP ViT-B/32 (sentence-transformers)", "512 dims, cosine, normalised",
         "Joint image-text space: a text question embeds with CLIP's text encoder and matches diagrams/charts directly - no OCR dependency for visual retrieval. SigLIP is a credible upgrade but CLIP needs no extra infrastructure here"],
        ["Vector DB", "ChromaDB (persistent, on disk)", "Two collections; hnsw:space=cosine",
         "Zero-server deployment for a student project; metadata filtering and persistence built in. Two collections are required because MiniLM and CLIP vectors live in different spaces whose cosine scores are not comparable (see retrieval quotas)"],
        ["Fallback", "sklearn TF-IDF (1-2 grams)", "20k features, sublinear TF",
         "If model download/load fails (e.g. offline evaluator), the app still runs end-to-end with lexical ranking; the UI always discloses the active mode"],
    ], [28 * mm, 42 * mm, 44 * mm, 56 * mm])]
story += [P("5.1 Image captions: three honest fallbacks", "h2")]
story += [P(
    "Each image chunk needs searchable text for the answer layer. Captions "
    "are produced by the best available route, recorded per chunk as "
    "<i>caption_method</i>: <b>(1)</b> a vision-LLM caption when an "
    "OpenAI-compatible API key is configured; <b>(2)</b> otherwise CLIP "
    "zero-shot labelling - the image is scored against ten healthcare "
    "topic prompts ('labelled anatomical diagram of the human heart', "
    "'chart showing medical statistics', ...) and the top matches become "
    "the caption, so the caption literally reflects what the embedding "
    "sees; <b>(3)</b> otherwise OCR text (pytesseract if the binary is "
    "installed) plus filename and surrounding page text. Crucially, "
    "retrieval of images uses the CLIP image vector itself, so ranking "
    "quality does not depend on caption quality - only the extractive "
    "answer's description of a picture does, which is why mode (1) is "
    "recommended when an API is available.", "body")]
story += [P("5.2 Chunk metadata schema", "h2")]
story += [styled_table(
    ["Field", "Example", "Used for"],
    [
        ["chunk_id", "WHO_Global_Tuberculosis_Repor_a1b2c3:table:4", "Stable upsert identity; encodes doc, modality, page/group"],
        ["modality", "text | table | image", "Modality filter and attribution accounting"],
        ["source_file, page", "WHO_World_Health_Statistics_2024.pdf, 37", "Citation display in UI and answers"],
        ["image_path, thumb_path", "data/extracted_images/...jpg", "Render evidence thumbnail; keeps image bytes out of the DB"],
        ["caption, caption_method", "'Visual content (CLIP zero-shot match): ...'", "Human-readable visual evidence; audit of caption provenance"],
    ], [42 * mm, 62 * mm, 66 * mm])]

# ---------------------------------------------------------------- 6 retrieval
story += [P("6. Retrieval, Generation and Modality Attribution", "h1")]
story += [P(
    "<b>Modality-filtered retrieval.</b> Because text and image scores come "
    "from different embedding spaces they cannot be merged by raw score. "
    "Under <i>All Modalities</i> the retriever therefore applies a quota: "
    "top_k text/table chunks plus max(2, top_k//2) image chunks, each "
    "ranked within its own space. This guarantees visual evidence a place "
    "in every all-modality answer instead of being crowded out. "
    "<i>Text Only</i> searches only the text collection; <i>Images/Charts "
    "Only</i> embeds the question with CLIP's text encoder and searches "
    "only the image collection. Filter purity was verified by test "
    "(Section 8).", "body")]
story += [P(
    "<b>Generation.</b> With an LLM API configured (.env: LLM_API_KEY, "
    "LLM_BASE_URL, LLM_MODEL), the backend sends the numbered evidence "
    "plus up to three retrieved images as vision input and requires "
    "[n] citations. Without a key it uses an offline extractive "
    "synthesiser that composes a structured answer directly from the "
    "evidence (opening sentences of prose, first rows of tables, image "
    "captions) - every such answer is labelled "
    "<i>extractive_fallback</i> in the UI and exports, so offline "
    "behaviour is never disguised as LLM output. In the verification runs "
    "for this report no API key was configured, so all shown answers "
    "exercise the fallback path against real embeddings.", "body")]
story += [P(
    "<b>Modality attribution.</b> For each answer we sum the retrieval "
    "scores of text/table evidence and of image evidence separately; each "
    "group's share of the total is its attribution percentage. It is shown "
    "as progress bars under the answer, stored per question in the session "
    "state, and exported in both JSON and CSV (with per-question counts "
    "and sources), satisfying the exportable-reports requirement.", "body")]

# ---------------------------------------------------------------- 7 UI/API
story += [P("7. Web Interface and API", "h1")]
story += [P(
    "The Streamlit frontend (frontend/streamlit_app.py) provides: bulk "
    "multimodal upload (.pdf/.txt/.png/.jpg) with immediate indexing; a "
    "one-click 'Index default healthcare dataset' action; example-query "
    "presets; the modality filter and top-k slider; a <b>two-column "
    "result</b> - synthesised answer with attribution bars on the left, "
    "retrieved evidence on the right (text excerpts, table Markdown, image "
    "thumbnails, each with modality icon, similarity score, source file "
    "and page); and JSON/CSV session export. The sidebar shows live "
    "backend health, embedding mode and index counts by modality.", "body")]
story += [P("Table 5 - FastAPI endpoints (app/main.py)", "tbl_title")]
story += [styled_table(
    ["Endpoint", "Purpose"],
    [
        ["GET /health", "Status, embedding mode, LLM config, index counts"],
        ["GET /stats", "Chunk counts by modality"],
        ["POST /ingest-default?reset=true", "Index the curated dataset/ folder (14 files)"],
        ["POST /ingest (multipart files)", "Bulk-upload and index user files"],
        ["POST /query {question, modality, top_k}", "Retrieve + answer; returns evidence, attribution, generation mode"],
        ["GET /media/<path>", "Thumbnails/extracted/uploaded images, restricted to data/ and dataset/"],
    ], [62 * mm, 108 * mm])]

# ---------------------------------------------------------------- 8 results
story += [P("8. Implementation Results", "h1")]
story += [P("8.1 Indexing outcome", "h2")]
story += [P(
    "Indexing the 14-file dataset produced <b>2,440 chunks</b> in about "
    "four minutes on CPU including first-time model downloads (MiniLM + "
    "CLIP, ~0.5 GB). Table counts come from the World Health Statistics "
    "2024 report (45) and TB report (22), the heart booklet (5); the NCD "
    "Progress Monitor contributed none via ruled-table detection (see "
    "Challenges). The NHS infographic - 363 extractable characters - "
    "yielded 38 image chunks and 1 text chunk, demonstrating that the "
    "visual path carries genuinely text-poor documents.", "body")]
story += [chunk_chart(),
          P("Figure 2 - Indexed chunks by modality (2,266 text + 72 tables + 102 images = 2,440).", "caption")]
story += [P("Table 6 - Chunks produced per dataset file", "tbl_title")]
story += [styled_table(
    ["File", "Text", "Tables", "Images", "Total"],
    [
        ["WHO Global Tuberculosis Report 2024.pdf (69 pp)", "556", "22", "17", "595"],
        ["WHO NCD Progress Monitor 2022.pdf (234 pp)", "734", "0", "16", "750"],
        ["WHO World Health Statistics 2024.pdf (96 pp)", "665", "45", "5", "715"],
        ["WHO Avoiding Heart Attacks and Strokes.pdf (48 pp)", "202", "5", "0", "207"],
        ["WHO Patient Safety: Making health care safer (20 pp)", "86", "0", "22", "108"],
        ["WHO 5 Moments for Medication Safety infographic (1 p)", "4", "0", "0", "4"],
        ["NHS Physical Activity infographic (1 p)", "1", "0", "38", "39"],
        ["3 x authored .txt notes", "18", "0", "0", "18"],
        ["4 x standalone anatomy images", "0", "0", "4", "4"],
        ["<b>Total</b>", "<b>2,266</b>", "<b>72</b>", "<b>102</b>", "<b>2,440</b>"],
    ], [86 * mm, 21 * mm, 21 * mm, 21 * mm, 21 * mm])]
story += [P("8.2 Query verification", "h2")]
story += [P(
    "Five scripted queries were run against the live backend through the "
    "API (plus the same flows clicked through the browser UI). Filter "
    "purity held in every case: text-only returned no image chunks and "
    "images-only returned nothing else. Highlights: the images-only heart "
    "query ranked the labelled heart diagram first (CLIP score 0.345) "
    "ahead of the cardiac-cycle schematic (0.330); the diabetes query "
    "retrieved a structured table chunk from World Health Statistics 2024 "
    "(p.37) alongside prose; the medication-safety query combined the WHO "
    "infographic's text layer (0.852) with patient-safety images under "
    "All Modalities (83.3% text / 16.7% image attribution).", "body")]
story += [P("Table 7 - Verification queries (extractive generation mode; real MiniLM+CLIP embeddings)", "tbl_title")]
story += [styled_table(
    ["Filter", "Query", "Top evidence (score)", "Attribution T/I"],
    [
        ["All", "What are the five moments for medication safety?",
         "5 Moments infographic, text layer (0.852); +3 patient-safety images", "83.3 / 16.7"],
        ["Images only", "Labelled anatomical diagram of the human heart, aorta, ventricles",
         "anatomy_heart_diagram.jpg (0.345), cardiac schematic (0.330)", "0 / 100"],
        ["Text only", "What are the warning signs of a heart attack or stroke?",
         "Avoiding Heart Attacks booklet, p.20 (0.702)", "100 / 0"],
        ["All", "Which countries report the highest diabetes prevalence?",
         "World Health Statistics 2024, p.52 (0.601); table chunk p.37 (0.559)", "79.0 / 21.0"],
        ["Text only", "How many people are affected by tuberculosis globally?",
         "Global TB Report 2024, p.25 (0.808)", "100 / 0"],
    ], [24 * mm, 52 * mm, 66 * mm, 28 * mm])]
story += [P(
    "<b>Upload integration test.</b> A one-line hypertension note uploaded "
    "through POST /ingest was indexed instantly (index 2,440 -&gt; 2,441 "
    "chunks) and ranked first (0.629) for 'Why are regular blood pressure "
    "checks recommended?' - confirming the upload-to-answer loop. "
    "<b>Browser test.</b> The Streamlit UI was driven in a real browser: "
    "Ask with All Modalities and with Images/Charts Only both rendered "
    "the two-column result, thumbnails and export buttons (Figures 3-5).", "body")]
story += [Image(str(ROOT / "screenshots" / "ui_home.png"), width=170 * mm, height=170 * mm * 0.60),
          P("Figure 3 - Home screen: system status (2,441 chunks incl. the upload-test note), "
            "example query, modality filter and top-k control.", "caption")]
story += [Image(str(ROOT / "screenshots" / "ui_results.png"), width=170 * mm, height=170 * mm * 0.60),
          P("Figure 4 - All-Modalities result: synthesised answer (left) with generation-mode "
            "and embedding disclosure; retrieved evidence with scores (right).", "caption")]
story += [Image(str(ROOT / "screenshots" / "ui_images_only.png"), width=170 * mm, height=170 * mm * 0.60),
          P("Figure 5 - Images/Charts-Only result: visual-evidence answer bullets (left) and "
            "retrieved page-image thumbnails with score, source and page (right).", "caption")]

# ---------------------------------------------------------------- 9 challenges
story += [P("9. Challenges Faced and Design Trade-offs", "h1")]
story += [bullets([
    "<b>Colour-space crashes in embedded-image extraction.</b> CMYK and grey+alpha pixmaps raised 'unsupported colorspace' in PyMuPDF's PNG encoder and aborted a whole document. Fix: normalise every pixmap to RGB and drop the alpha channel, and isolate failures per image - exactly one SMask image in the TB report is now logged-and-skipped instead of failing ingestion.",
    "<b>Vector-artwork infographics have no embedded raster images.</b> The WHO medication-safety page is drawn with vector shapes: get_images() returns nothing, so there is no picture to index as an image chunk (its text layer still retrieves well, 0.852). The principled fix is page-image indexing (ColPali/ColQwen), proposed in the Task-B report.",
    "<b>Small spot illustrations are filtered out.</b> All 55 embedded images in the WHO heart booklet are under 120 px in at least one dimension (largest 152x47), so the min-size rule yields zero image chunks from that booklet. This is the correct side of the trade-off - sub-120 px tiles are icons, not evidence - but it is a real recall limitation for illustration-heavy lay booklets, mitigated by the booklet's strong text layer.",
    "<b>Unruled layout tables are missed.</b> pdfplumber found no ruled tables in the NCD Progress Monitor's country tables (0 table chunks, versus 45 in World Health Statistics). Values remain reachable as prose chunks, but header structure is lost; a layout-aware cell detector or the SQLite/Pandas table sub-pipeline (Task-B) addresses this.",
    "<b>Source access failures.</b> CDC and one NHS infographic returned HTTP 403 to direct download; both were replaced with WHO/NHS sources that archive cleanly, and the substitutions are documented in the dataset manifest rather than silently swapped.",
    "<b>Generic fallback captions.</b> CLIP zero-shot captions ('a medical infographic or poster ... (0.25)') rank images correctly - ranking uses the image vector - but make extractive answer descriptions coarse. Configuring the VLM path (or OCR, where a tesseract binary exists) is the intended upgrade; the caption_method metadata makes the provenance of every description auditable.",
    "<b>Incomparable cross-modal scores.</b> Cosine similarities from MiniLM (384-d) and CLIP (512-d) live on different scales; merging by raw score would systematically favour one modality. The per-modality quota (Section 6) is the pragmatic remedy and also makes attribution interpretable.",
    "<b>Model footprint.</b> Torch + CLIP is a heavy first-run download (~0.5 GB of models). The TF-IDF fallback keeps the app runnable offline, at the cost of lexical rather than semantic ranking - an explicit, disclosed trade-off rather than a hard failure.",
])]

# ---------------------------------------------------------------- 10 run
story += [P("10. How to Run the Application Locally", "h1")]
story += [P("Requirements: Python 3.10+ (developed on 3.13). First "
            "index/query downloads the embedding models (internet required "
            "once, ~0.5 GB). Optional: copy .env.example to .env and set "
            "LLM_API_KEY / LLM_BASE_URL / LLM_MODEL for LLM/VLM answers; "
            "without a key the labelled extractive synthesiser is used.", "body")]
story += [code_block([
    "python -m venv .venv",
    ".venv\\Scripts\\Activate.ps1          # Windows; source .venv/bin/activate on Linux/macOS",
    "pip install torch --index-url https://download.pytorch.org/whl/cpu",
    "pip install -r requirements.txt",
    "",
    "# Terminal 1 - backend (API docs at http://127.0.0.1:8000/docs)",
    "uvicorn app.main:app --host 127.0.0.1 --port 8000",
    "",
    "# Terminal 2 - frontend",
    "streamlit run frontend/streamlit_app.py",
    "",
    "# Then open http://localhost:8501 and click",
    "# 'Index default healthcare dataset' in the sidebar (or run the CLI):",
    ".venv\\Scripts\\python scripts/ingest_dataset.py",
])]
story += [Spacer(1, 4 * mm)]
story += [P(
    "Expected first-run behaviour: indexing the 14-file dataset takes a "
    "few minutes on CPU (model downloads + pdfplumber + CLIP encoding) and "
    "produces the 2,440-chunk index summarised in Table 6. The index "
    "persists under data/chroma/, so later runs start immediately; "
    "re-indexing with reset=true rebuilds it deterministically.", "body")]

# ---------------------------------------------------------------- 11 conclusion
story += [P("11. Conclusion", "h1")]
story += [P(
    "The system meets the assignment's functional core: four healthcare "
    "file types are ingested (prose, structured tables and images extracted "
    "from PDFs; standalone diagrams), indexed with modality-appropriate "
    "embeddings in ChromaDB, and retrieved under an explicit modality "
    "filter with per-modality quotas. Answers combine textual and visual "
    "evidence with citations, scores and a quantitative text-vs-image "
    "attribution, and sessions export to JSON/CSV. Every headline number "
    "in this report comes from a live run of the delivered code - "
    "including its failures, which are documented with their mitigations "
    "and carried forward into the Task-B enhancement plan (page-level "
    "late-interaction retrieval, a dedicated table-reasoning sub-pipeline, "
    "and decoupled image storage).", "body")]
story += [P("Appendix A - Project Structure", "h1")]
story += [code_block([
    "app/main.py            FastAPI endpoints (/query, /ingest, /media, ...)",
    "app/ingestion.py       PyMuPDF + pdfplumber extraction, thumbnails",
    "app/chunking.py        512/64 text, Markdown tables, 1 chunk/image",
    "app/captioning.py      VLM -> CLIP zero-shot -> OCR heuristic captions",
    "app/embeddings.py      MiniLM + CLIP; TF-IDF fallback",
    "app/vectorstore.py     ChromaDB collections, quotas, stats",
    "app/generation.py      LLM/VLM answers or extractive synthesis; attribution",
    "app/config.py          All chunking/embedding parameters (single source)",
    "frontend/streamlit_app.py  Upload, filter, two-column results, export",
    "scripts/ingest_dataset.py  CLI indexing without servers",
    "dataset/               14 curated healthcare files + DATASET_MANIFEST.md",
    "data/                  Runtime: uploads, extracted images, thumbnails, index",
    "screenshots/           UI captures used in this report",
])]
story += [Spacer(1, 4 * mm)]
story += [P("Appendix B - Example API Exchange", "h1")]
story += [code_block([
    "POST /query",
    '{"question": "labelled diagram of the human heart aorta ventricles",',
    ' "modality": "images_only", "top_k": 3}',
    "",
    "-> generation_mode: extractive_fallback   attribution: {text_pct: 0, image_pct: 100}",
    "   #1 image  anatomy_heart_diagram.jpg                 score 0.345",
    "   #2 image  cardiac_cycle_atrial_contraction.....png  score 0.330",
    "   #3 image  anatomy_lungs_chest_wall.jpg              score 0.289",
])]
story += [Spacer(1, 6 * mm)]
story += [P("Sources for dataset items (WHO CC BY-NC-SA 3.0 IGO publications, "
            "NHS infographic, Wikimedia Commons images) are listed with "
            "direct URLs in dataset/DATASET_MANIFEST.md.", "body")]

doc = SimpleDocTemplate(str(OUT), pagesize=A4,
                        leftMargin=20 * mm, rightMargin=20 * mm,
                        topMargin=18 * mm, bottomMargin=18 * mm,
                        title="Task-A Report - Multimodal RAG (Group 133, Healthcare)",
                        author="Group 133")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB)")
