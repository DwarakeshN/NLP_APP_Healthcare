"""Build the Part-A Task-B Enhancement Plan PDF (Group 133, Healthcare).

Usage: .venv\\Scripts\\python -I _work/build_taskB_report.py <project_root>
Output: reports/TaskB_Group133_EnhancementPlan.pdf
"""
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image, ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT = Path(sys.argv[1]).resolve()
OUT = ROOT / "reports" / "TaskB_Group133_EnhancementPlan.pdf"

TEAL = colors.HexColor("#0F766E")
TEAL_DARK = colors.HexColor("#134E4A")
AMBER = colors.HexColor("#B45309")
LIGHT = colors.HexColor("#ECFDF5")
LIGHT_A = colors.HexColor("#FFFBEB")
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


def styled_table(header, rows, col_widths, accent=TEAL):
    data = [[P(h, "cellw") for h in header]]
    for row in rows:
        data.append([P(str(c), "cell") for c in row])
    t = Table(data, colWidths=col_widths, repeatRows=1, hAlign="CENTER")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), accent),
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


def pipeline_diagram(labels, accent=TEAL, fill=LIGHT, title=None):
    """Compact vertical pipeline drawn with reportlab graphics."""
    h_each, gap = 26, 10
    height = len(labels) * (h_each + gap) + 6
    d = Drawing(470, height)
    x, w = 55, 360
    y = height
    dark = accent
    for i, label in enumerate(labels):
        y -= h_each
        d.add(Rect(x, y, w, h_each, strokeColor=dark, fillColor=fill, strokeWidth=1))
        tw = stringWidth(label, "Helvetica", 9.5)
        d.add(String(x + (w - tw) / 2, y + 9.5, label,
                     fontName="Helvetica", fontSize=9.5, fillColor=dark))
        if i < len(labels) - 1:
            d.add(Line(x + w / 2, y, x + w / 2, y - gap, strokeColor=dark, strokeWidth=1.2))
            d.add(String(x + w / 2 - 3, y - gap + 1, "v",
                         fontName="Helvetica-Bold", fontSize=8, fillColor=dark))
        y -= gap
    return d


def storage_chart():
    """Current on-disk footprint by component (measured, bytes)."""
    data = [
        ("ChromaDB index", 23.6, TEAL),
        ("Extracted images (98 files)", 3.13, colors.HexColor("#0EA5E9")),
        ("Thumbnails (102 files)", 1.04, colors.HexColor("#F59E0B")),
    ]
    d = Drawing(470, 100)
    maxv = 23.6
    x0, label_w, bar_max = 55, 125, 240
    y = 82
    for name, val, col in data:
        d.add(String(0, y + 4, name, fontName="Helvetica-Bold", fontSize=9.5,
                     fillColor=TEAL_DARK))
        d.add(Rect(x0 + label_w, y, bar_max, 13, strokeColor=None,
                   fillColor=colors.HexColor("#E5E7EB")))
        d.add(Rect(x0 + label_w, y, max(3, bar_max * val / maxv), 13,
                   strokeColor=None, fillColor=col))
        d.add(String(x0 + label_w + bar_max + 8, y + 4, f"{val} MB",
                     fontName="Helvetica", fontSize=10, fillColor=GREY_TEXT))
        y -= 31
    return d


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY_TEXT)
    canvas.drawString(20 * mm, 12 * mm,
                      "Group 133 - Multimodal RAG for Healthcare - Assignment 1 (GS-6), Task-B Enhancement Plan")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(0.6)
    canvas.line(20 * mm, 15 * mm, 190 * mm, 15 * mm)
    canvas.restoreState()


story = []

# ---------------------------------------------------------------- cover
story += [Spacer(1, 30 * mm)]
story += [P("Assignment 1 - GS-6", "subtitle"), Spacer(1, 6 * mm)]
story += [P("Part-A, Task-B Report", "title"), Spacer(1, 4 * mm)]
story += [P("Multimodal Enhancement Plan", "title"), Spacer(1, 8 * mm)]
story += [P("Scaling the healthcare Multimodal RAG system: late-interaction "
            "visual retrieval, exact table reasoning, and decoupled image "
            "storage", "subtitle"), Spacer(1, 16 * mm)]
cover_info = [
    [P("<b>Group Number</b>", "cell"), P("133", "cell")],
    [P("<b>Assigned Domain</b>", "cell"), P("Healthcare", "cell")],
    [P("<b>Baseline System</b>", "cell"),
     P("Task-A system: FastAPI + Streamlit + ChromaDB, MiniLM (text) + CLIP (images), "
       "2,440 indexed chunks (2,266 text, 72 tables, 102 images)", "cell")],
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
story += [P("Each enhancement below is motivated by a measured limitation of "
            "the Task-A baseline, specified as a concrete pipeline change, "
            "and paired with an evaluation that can falsify it on our own "
            "dataset before any scale-up commitment.", "subtitle")]
story += [PageBreak()]

# ---------------------------------------------------------------- summary
story += [P("Executive Summary", "h1")]
story += [P(
    "The Task-A baseline works, but its verification exposed three "
    "structural limits that no amount of tuning removes. <b>First</b>, "
    "retrieval still depends on a text layer and on layout parsing: the "
    "WHO medication-safety infographic is vector artwork with no embedded "
    "raster image to index, the NHS infographic offers only 363 extractable "
    "characters, and the NCD Progress Monitor's unruled country tables "
    "yielded zero structured table chunks. <b>Second</b>, tables are "
    "embedded as Markdown text, so numerical questions ('which region "
    "reports the highest diabetes prevalence?', 'sum the top three "
    "countries') depend on an LLM doing arithmetic in prose - unreliable "
    "exactly where healthcare statistics demand exactness. <b>Third</b>, "
    "image bytes, thumbnails and vector metadata all live on one local "
    "disk with ad-hoc naming; that does not scale to a hospital corpus and "
    "wastes bandwidth re-serving full images. The three enhancements in "
    "this plan answer those limits in the assignment's terms: (A) "
    "late-interaction visual retrieval with ColPali/ColQwen so dense pages "
    "are indexed as images and the OCR/layout pipeline can be retired for "
    "those pages; (B) a specialised table-reasoning sub-pipeline that "
    "lands tables in SQLite and answers aggregations by executing SQL, "
    "not by hoping the LLM adds correctly; and (C) content-addressed "
    "object storage (S3/MinIO) with derivative thumbnails/previews and "
    "immutable HTTP caching, decoupled from the vector database through "
    "the metadata links the baseline already maintains.")]
story += [P("Table 1 - Enhancement map: measured limitation to proposed fix", "tbl_title")]
story += [styled_table(
    ["#", "Baseline limitation (measured)", "Enhancement", "Success criterion"],
    [
        ["A", "Vector infographic: 0 image chunks; NHS infographic: 363 chars; charts need surrounding-text captions",
         "ColPali/ColQwen page-image late-interaction index (hybrid with current index)",
         "Page recall@5 on a 20-query hard-page test set beats baseline; zero OCR/layout steps for indexed pages"],
        ["B", "Tables are embedded Markdown; LLM must do arithmetic; NCD tables missed entirely (0 chunks)",
         "Table store: extraction + normalisation into SQLite; schema-aware text-to-SQL for aggregation queries",
         "Exact-match on 15 held-out numeric questions (compute/compare/aggregate) vs prose baseline"],
        ["C", "Images/thumbs/index on one disk; 98 extracted images (3.13 MB) + 102 thumbs (1.04 MB) + 23.6 MB index; full images served to UI",
         "S3/MinIO content-addressed buckets, WebP derivatives, ETag/immutable caching, lazy preview loading",
         "Bytes-per-evidence-page and time-to-thumbnail reduced on a 1,000-page synthetic load test; zero vector-DB changes required"],
    ], [10 * mm, 58 * mm, 52 * mm, 50 * mm])]

# ---------------------------------------------------------------- A ColPali
story += [P("1. Enhancement A - Late-Interaction Visual Retrieval (ColPali / ColQwen)", "h1")]
story += [P("1.1 Why the current pipeline needs replacing for dense pages", "h2")]
story += [P(
    "Today a PDF page must survive three brittle steps before it can be "
    "found: PyMuPDF must recover text in reading order, pdfplumber must "
    "detect ruled tables, and embedded raster images must be extracted and "
    "captioned from neighbouring text. Each step failed somewhere in our "
    "14-file dataset: a vector infographic produced no image chunk at all; "
    "an unruled 234-page report produced no table chunks; a 55-image "
    "booklet contributed zero images because its illustrations are small "
    "spot graphics. Dense clinical PDFs - guideline scans, slide decks, "
    "chart-dense statistical annexes - are exactly where these failures "
    "compound, because the meaning lives in layout: which bar belongs to "
    "which country, which cell sits under which year column.")]
story += [P("1.2 How ColPali-style late interaction works", "h2")]
story += [P(
    "ColPali (M. Faysse et al., 2024) replaces the whole parse-then-embed "
    "chain with one vision-language model over <b>page images</b>. Each "
    "page is rendered to an image and passed through a VLM (PaliGemma in "
    "ColPali; Qwen2-VL in ColQwen2/2.5): the vision tower cuts the page "
    "into patches and the language-model backbone projects every patch to "
    "a multi-vector representation - one embedding <i>per patch</i>, not "
    "one per page. A query is tokenised and embedded by the same VLM. "
    "Scoring uses <b>MaxSim late interaction</b> (from ColBERT): every "
    "query token takes its maximum similarity over all page patches, and "
    "the page score is the sum over query tokens. The effect is "
    "fine-grained grounding without explicit OCR: the token 'diabetes' "
    "can match the patch region of a chart title, 'Kerala' the patch of a "
    "table row, '178,000' the patch of a cell - layout, typography, charts "
    "and tables are all just pixels to the same encoder. No text layer, "
    "reading-order recovery, table detection or image captioning is "
    "involved at index or query time, which is precisely the pipeline "
    "complexity the assignment asks to eliminate.")]
story += [pipeline_diagram([
    "Render page to image (200 dpi JPEG/WebP) - no text extraction",
    "VLM encodes page: one vector per image patch (multi-vector)",
    "Store patch vectors + page/posting metadata (compressed)",
    "Query -> VLM token embeddings -> MaxSim over patches",
    "Top pages -> VLM reads page image -> cited answer",
    "Hybrid: rank-fuse with MiniLM/CLIP index for prose-heavy pages",
]), P("Figure 1 - Proposed page-image retrieval flow. Steps 1-4 replace OCR, "
      "layout parsing, table detection and captioning for indexed pages.", "caption")]
story += [P("1.3 Concrete integration into our system", "h2")]
story += [bullets([
    "<b>Hybrid dual index, not a migration.</b> Add a third Chroma-equivalent collection (in production, a dedicated multi-vector store such as a PLAID-style index) holding page-level patch vectors for dense/visual pages - the three hard documents first (NHS infographic, WHO 5-moments page, NCD report pages), then all PDFs. Prose-heavy pages keep MiniLM retrieval; a lightweight router (page text-density + image-coverage heuristics, the same signals that produced Table 6 of the Task-A report) decides which index answers, and reciprocal-rank fusion merges when both fire. The existing modality filter maps naturally: 'Images/Charts Only' becomes ColPali page retrieval.",
    "<b>Indexing.</b> Render pages with PyMuPDF at 200 dpi (quality tuned so a page JPEG is roughly 150-300 KB - see Section 3 for storage). Encode with ColQwen2.5 (preferred over ColPali for its stronger OCR-free text spotting) on GPU in batches; cache patch vectors fp16. For our 469 PDF pages (96+234+69+48+20+1+1 across the seven PDFs; exact page inventory is in the dataset manifest) this is a one-off batch job of minutes on a single modest GPU, versus permanent CPU parsing complexity.",
    "<b>Query path.</b> Embed the question once with the same VLM, run MaxSim against candidate pages (with approximate pruning - centroid pre-filtering as in PLAID - once the corpus exceeds ~10k pages), fetch the top page images, and let the VLM answer from the pixels with page citations. The current caption/OCR chain is bypassed; if the VLM path is unavailable, the baseline indexes remain the fallback, so availability never regresses.",
    "<b>Storage arithmetic (why Section 3 matters).</b> A page yields on the order of 1,000 patch vectors of dimension 128: at fp16 that is roughly 1000 x 128 x 2 bytes = 256 KB per page before compression - two orders of magnitude above our current 384-dim single vectors (~1.5 KB). At 469 pages that is ~120 MB raw; at hospital scale (100k pages) it is ~25 GB. The design therefore mandates patch pooling (merging neighbouring patch vectors, shown to cut storage several-fold with small quality cost), residual/binary compression of patch vectors, and - critically - the object-storage tier in Section 3 for the page images themselves. These numbers are planning estimates from the published ColPali configuration, to be re-measured in the pilot (Section 1.4).",
])]
story += [P("1.4 Pilot evaluation (falsifiable, on our own data)", "h2")]
story += [P(
    "Before committing, build a 20-query hard-page test set by hand: "
    "queries whose answers live in the NHS infographic tiles, the vector "
    "medication-safety page, NCD country-table pages, and chart pages of "
    "the TB/WHS reports, each labelled with the correct page. Measure "
    "page recall@5 and nDCG for (i) the baseline (MiniLM + CLIP + "
    "captions), (ii) ColPali/ColQwen alone, (iii) the hybrid. Success "
    "criterion: the hybrid must not lose to the baseline on prose queries "
    "(regression suite from Task-A Table 7) and must win clearly on the "
    "hard-page set - in particular it must retrieve the vector "
    "infographic page, which the baseline cannot index as an image at "
    "all. Latency (query-embed time on CPU vs GPU) and index bytes/page "
    "are recorded alongside, feeding the Section-3 budgets. If ColQwen's "
    "GPU footprint proves too large for our lab hardware, the fallback "
    "ladder is ColPali (3B) then patch-pooled ColPali - each still "
    "removing the OCR/layout chain.", "body")]
story += [P(
    "<b>Expected gain.</b> Dense, visually-structured healthcare PDFs - "
    "the assignment's motivating case - become uniformly searchable: "
    "scanned guidelines with no text layer work unchanged, charts are "
    "found by their axis labels, and the three brittle extraction steps "
    "and their failure modes disappear for every page routed to the "
    "visual index. The trade is explicit: GPU compute and multi-vector "
    "storage in exchange for deleting a perennial source of silent data "
    "loss.", "body")]

# ---------------------------------------------------------------- B tables
story += [P("2. Enhancement B - Complex Table Reasoning Sub-Pipeline", "h1")]
story += [P("2.1 Why embedded Markdown tables are not enough", "h2")]
story += [P(
    "In the baseline, a table becomes a Markdown chunk and is embedded "
    "like prose. That is adequate for lookup ('what is the TB treatment "
    "coverage target?') but fails the questions clinicians and analysts "
    "actually ask of statistical reports: superlatives ('highest diabetes "
    "prevalence'), aggregations ('total deaths across the five "
    "high-burden countries'), ratios and trends ('percentage change since "
    "2015'). An LLM answering from retrieved Markdown must locate the "
    "right rows, parse numbers with units/thousand-separators, and do "
    "exact arithmetic in tokens - a measured weakness of LLM generation "
    "and an unacceptable one for health statistics. Worse, extraction "
    "itself is incomplete: ruled-table detection found 45 tables in World "
    "Health Statistics 2024 and 22 in the TB report but none in the NCD "
    "Progress Monitor's unruled country tables, so whole tables never "
    "reach the answer layer.")]
story += [pipeline_diagram([
    "Extract tables: pdfplumber (ruled) + VLM-from-page-image (unruled)",
    "Normalise: clean headers, infer types, parse numbers/units/dates",
    "Load SQLite (+ registry table mapping table_id -> doc/page)",
    "Route query: aggregation/comparison intents -> SQL path",
    "Generate SELECT from schema - validate - execute read-only",
    "Answer with result rows cited to doc/page + SQL shown",
], accent=AMBER, fill=LIGHT_A),
    P("Figure 2 - Table-reasoning sub-pipeline. Vector retrieval still finds "
      "candidate tables; computation is delegated to SQLite.", "caption")]
story += [P("2.2 Design", "h2")]
story += [bullets([
    "<b>Extraction, two routes.</b> Ruled tables keep the pdfplumber path (already producing 72 table chunks). Unruled tables - the NCD gap - are recovered by sending the rendered page image (Section 1's render step) to a VLM with a strict JSON-table prompt (headers + typed rows + units + page number), validated cell-by-cell (row/column counts consistent, numeric parse rate above a threshold) before acceptance. This reuses infrastructure from Enhancement A instead of adding a second parser family.",
    "<b>Normalisation.</b> Headers are cleaned ('Diabetes prevalence (%)' -&gt; diabetes_prevalence_pct) and stored with their original display names; cell strings are parsed into typed values (integers with thousand-separators stripped, decimals, percentages kept as numeric + unit column, years as integers, missing markers normalised to NULL). A per-column unit note ('per 100 000 population', 'US$ millions') is retained in the registry so the answer can state units correctly. Each normalised table lands in SQLite as its own typed table, e.g. whs2024_p37_region_deaths, plus a registry row: (table_id, sqlite_table, source_file, page, columns_json, units_json, row_count).",
    "<b>Query routing.</b> A cheap intent gate (keyword/regex rules first, small classifier later) diverts aggregation-shaped questions - superlatives, sums, averages, counts, comparisons, percentage change, 'top-k' - to the SQL path; everything else keeps the vector path. Vector retrieval runs first either way to identify candidate table_ids, whose schemas are the only ones the SQL generator may reference.",
    "<b>Safe text-to-SQL.</b> The LLM receives the question plus the candidate schemas and emits a single SELECT. The backend then: parses it (sqlglot/sqlparse) and whitelists read-only SELECT only; executes against a SQLite connection opened with mode=ro (URI query_only) with a statement timeout and a 100-row cap; and returns rows to the answer composer, which must present the computed value, its unit, the SQL used, and the doc/page citation. Any validation failure falls back to the prose/Markdown answer with the failure logged - the sub-pipeline can only add precision, never remove the baseline.",
    "<b>Worked example.</b> 'Which WHO region reported the highest diabetes prevalence in 2021, and how does it compare with the global figure?' Baseline behaviour: embed-and-hope arithmetic over Markdown. Enhanced flow: intent gate fires (superlative + comparison); vector retrieval surfaces whs2024 diabetes tables (+registry schemas); generated SQL - SELECT region, MAX(diabetes_prevalence_pct) ... GROUP BY region, plus the global row - executes in milliseconds; the answer states the region and both percentages with the executed SQL shown for audit. The number is computed by SQLite, not estimated by the LLM.",
])]
story += [P("2.3 Evaluation and risks", "h2")]
story += [P(
    "Build a 15-question numeric test set over the dataset's real tables "
    "(5 lookup, 5 comparison/superlative, 5 aggregation/ratio), each with "
    "a hand-computed expected value. Primary metric: exact match within a "
    "stated rounding tolerance, comparing (i) baseline LLM-over-Markdown, "
    "(ii) SQL path. Secondary: extraction recall on the NCD report (target: "
    "recover the country tables pdfplumber missed, verified page by page). "
    "Risks and mitigations: SQL injection or runaway queries (whitelist "
    "parser + read-only connection + timeout/row caps); schema ambiguity "
    "(registry display names + candidate-schema restriction + SQL echo in "
    "the UI for human audit); unit errors (mandatory unit column in every "
    "answer); VLM extraction hallucinating cells (structural validation "
    "plus spot-check rate reported, unvalidated tables flagged "
    "caption_method-style in metadata). A Pandas code-execution variant "
    "was considered for multi-step analytics; SQL is preferred here "
    "because single-statement aggregation covers the report's question "
    "shapes, executes sandboxed by construction, and produces an auditable "
    "query string - Pandas remains the fallback for free-form analysis "
    "questions the SQL generator rejects.", "body")]

# ---------------------------------------------------------------- C storage
story += [P("3. Enhancement C - Storage and Bandwidth Optimisation", "h1")]
story += [P("3.1 Baseline footprint (measured)", "h2")]
story += [P(
    "The Task-A system already separates vectors from image bytes, but "
    "everything lives on one local disk with filename-based paths "
    "(data/extracted_images/, data/thumbnails/, data/chroma/). Measured "
    "footprint of the verification index: 98 extracted images totalling "
    "3.13 MB (median just 7.7 KB - most are small figures - but a 450 KB "
    "tail), 102 thumbnails at 1.04 MB, uploads negligible, and a 23.6 MB "
    "ChromaDB index. Two structural problems follow at scale: serving a "
    "full-resolution image when the UI shows a thumbnail wastes the "
    "dominant bandwidth cost, and local-disk paths bake the deployment "
    "topology into vector metadata, so moving to shared/object storage "
    "later would require re-indexing. Enhancement A multiplies both "
    "problems (page renders plus multi-vector indexes), which is why "
    "storage is designed now rather than patched later.", "body")]
story += [storage_chart(),
          P("Figure 3 - Measured baseline footprint: the vector index already "
            "dominates local disk; image bytes are small today but are the "
            "tier that grows with page-image indexing.", "caption")]
story += [P("3.2 Design: content-addressed object storage with derivatives", "h2")]
story += [pipeline_diagram([
    "Ingest: hash image (SHA-256) - content-addressed key, global dedupe",
    "Derivatives: thumb 320px WebP - preview 768px WebP - original archived",
    "Store in S3/MinIO buckets: originals/ previews/ thumbs/",
    "Vector DB metadata keeps bucket+key+hash+size only (no bytes)",
    "Serve: presigned/CDN URL, ETag + immutable cache headers",
    "UI loads thumbnail first; full image only on user request",
], accent=colors.HexColor("#0369A1"), fill=colors.HexColor("#F0F9FF")),
    P("Figure 4 - Decoupled image storage. A StorageBackend interface "
      "(local disk today, S3/MinIO in production) keeps the change "
      "invisible to retrieval.", "caption")]
story += [P("Table 2 - Storage design decisions", "tbl_title")]
story += [styled_table(
    ["Concern", "Design", "Effect (target, to be validated)"],
    [
        ["Deduplication", "SHA-256 content addressing at ingest (generalising the baseline's per-document MD5 to a global content store); repeated banners/logos across reports collapse to one object",
         "Eliminates cross-document duplicates entirely; keys become immutable, enabling aggressive caching"],
        ["Compression", "Originals archived losslessly/as-is; serving derivatives re-encoded to WebP (quality ~78, alpha preserved where needed); page renders stored as JPEG/WebP at 200 dpi",
         "WebP derivatives typically 20-35% smaller than equivalent JPEG at matched quality (pilot to confirm on our image mix)"],
        ["Thumbnail caching", "Thumbnails/previews generated once at ingest (as today), stored as first-class objects, served with Cache-Control: immutable + ETag; browser/CDN keeps them after first view",
         "Repeat evidence views cost ~0 origin bandwidth; time-to-thumbnail drops to cache latency"],
        ["Decoupled object storage", "S3/MinIO buckets originals/, previews/, thumbs/; vector metadata stores (bucket, key, sha256, width, height, bytes, mime) - the same separation the baseline already uses, with paths replaced by keys behind a StorageBackend interface",
         "Vector DB stays small and portable; buckets scale/version independently; migration needs no re-embedding"],
        ["Bandwidth", "UI requests the 320px thumbnail by default (as today) and the full image only on click; presigned URLs with short expiry for non-public corpora; range-request support for large page images",
         "Typical evidence view transfers a few KB (our median extracted image is 7.7 KB; thumbnails ~10 KB) instead of hundreds of KB"],
        ["Access & lifecycle", "Bucket versioning for audit; presigned-URL expiry for patient-adjacent material; lifecycle rules move cold originals to infrequent-access storage while derivatives stay hot",
         "Healthcare-appropriate retention without paying hot-storage prices for rarely-viewed originals"],
    ], [32 * mm, 74 * mm, 64 * mm], accent=colors.HexColor("#0369A1"))]
story += [P(
    "<b>Why MinIO/S3 rather than a bigger disk.</b> Object storage gives "
    "durability, versioning and presigned access as primitives, and MinIO "
    "runs anywhere S3 does - including a single lab machine for this "
    "coursework - so the pilot needs no cloud account. The baseline's "
    "existing metadata links (image_path/thumb_path) become (bucket, key) "
    "pairs behind one interface, so the migration in Section 4 touches "
    "ingestion and the media endpoint only; the 2,440 vectors and all "
    "retrieval behaviour are untouched. The ChromaDB index itself (23.6 MB "
    "today) is similarly decoupled: its multi-vector successor from "
    "Enhancement A is the component that demands compressed, "
    "object-adjacent storage, and the same principles (fp16 storage, "
    "product quantization/residual compression, patch pooling) apply there "
    "with bytes-per-page as the tracked budget metric.", "body")]
story += [P("3.3 Validation", "h2")]
story += [P(
    "Replay the full ingestion into the new backend and compare: total "
    "stored bytes (originals + derivatives + index) per indexed page "
    "against the 3.13 MB / 1.04 MB / 23.6 MB baseline split; median "
    "thumbnail payload and time-to-first-evidence-image in the UI under a "
    "throttled connection; and cache-hit behaviour on repeat views "
    "(ETag revalidation should return 304). Acceptance thresholds are set "
    "from the pilot measurements rather than asserted here - the design "
    "targets are the table above, and any derivative whose measured "
    "saving is under 10% is dropped in favour of plain JPEG.", "body")]

# ---------------------------------------------------------------- roadmap
story += [P("4. Integrated Roadmap, Evaluation and Risks", "h1")]
story += [P("Table 3 - Phased implementation plan (indicative student effort)", "tbl_title")]
story += [styled_table(
    ["Phase", "Work", "Effort", "Gate to next phase"],
    [
        ["1. Quick wins", "WebP derivatives + ETag/immutable caching on the local-disk backend; SQLite table store for the existing 72 extracted tables; SQL path behind the intent gate",
         "1-2 weeks", "Numeric test set (Section 2.3) shows SQL path beating prose baseline; cache headers verified"],
        ["2. Table completeness", "VLM table extraction for unruled pages (start: NCD report); validation harness; registry + units in UI",
         "1-2 weeks", "NCD country tables recovered and spot-checked; extraction precision reported"],
        ["3. ColPali pilot", "Render + encode the 3 hard documents (subset of the 469-page inventory) with ColQwen2.5; hybrid router; 20-query hard-page test set",
         "2-3 weeks (GPU needed)", "Hybrid wins hard-page recall@5 without regressing prose suite; bytes/page measured"],
        ["4. Object storage", "MinIO buckets + StorageBackend migration; presigned URLs; lifecycle rules; load test at 1,000 synthetic pages",
         "1 week", "Same retrieval results through the new media path; per-page storage budget met"],
        ["5. Scale-out (optional)", "Full-corpus ColPali indexing with patch pooling/quantization; PLAID-style pruning; multi-vector store evaluation",
         "2-4 weeks", "Latency p95 and storage/page within budget at 10k pages"],
    ], [30 * mm, 72 * mm, 28 * mm, 40 * mm])]
story += [P(
    "<b>Consolidated evaluation.</b> Retrieval: page recall@5/nDCG on the "
    "hard-page set and the Task-A prose regression suite. Answering: "
    "exact-match numeric accuracy (Section 2.3) and citation presence. "
    "Systems: index bytes/page, thumbnail payload/latency, query p95 "
    "under each routing mode. Each enhancement ships only if its own gate "
    "passes - the phases are ordered so the cheapest, lowest-risk wins "
    "(caching, SQL over already-extracted tables) land before the GPU and "
    "storage commitments.", "body")]
story += [P(
    "<b>Principal risks.</b> (i) ColQwen GPU memory/latency in a teaching "
    "lab - mitigated by the ColPali-3B and patch-pooled fallbacks and by "
    "routing only dense pages to the visual index. (ii) Multi-vector "
    "storage growth - mitigated by pooling/quantization and by tracking "
    "bytes/page as a budget from the pilot. (iii) VLM table extraction "
    "errors - structural validation, precision reporting, and fallback to "
    "prose chunks. (iv) Text-to-SQL safety/correctness - whitelist "
    "parsing, read-only execution, SQL echoed in the UI. (v) Privacy: "
    "real hospital corpora would need the presigned-URL and audit "
    "controls of Section 3 plus institutional approval; this coursework "
    "system uses only public documents, and no enhancement changes that "
    "data boundary.", "body")]
story += [P("5. Conclusion", "h1")]
story += [P(
    "The three enhancements form one coherent story rather than three "
    "independent wishes. Page-image late-interaction retrieval (A) removes "
    "the fragile parse step that silently lost information in the baseline "
    "- the vector infographic it could not index, the unruled tables it "
    "could not see. The table sub-pipeline (B) admits that even perfectly "
    "retrieved tables must be <i>computed over</i>, not narrated, and "
    "delegates arithmetic to SQLite under schema-validated SQL. Decoupled "
    "content-addressed storage (C) pays for both: it keeps image and "
    "multi-vector growth off the vector database, serves thumbnails from "
    "cache, and makes the whole system deployable beyond one laptop disk. "
    "Each step is gated by an evaluation on our own healthcare dataset "
    "with pre-registered success criteria, so scale-up follows evidence "
    "rather than enthusiasm - the same standard the Task-A verification "
    "applied to the baseline.", "body")]
story += [P("References (selected)", "h1")]
story += [bullets([
    "Faysse, M. et al. (2024). ColPali: Efficient Document Retrieval with Vision Language Models. arXiv:2407.01449 (ICLR 2025). - Page-image multi-vector retrieval that eliminates OCR/layout parsing; basis of Enhancement A.",
    "Qwen Team (2024-2025). Qwen2-VL / ColQwen2(-VLM) technical reports and the ViDoRe benchmark. - VLM backbone and document-retrieval evaluation used for the proposed pilot.",
    "Khattab, O. and Zaharia, M. (2020). ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT. arXiv:2005.00313. - MaxSim late interaction adopted by ColPali/ColQwen.",
    "Santhanam, K. et al. (2022). ColBERTv2: Effective and Efficient Retrieval via Lightweight Late Interaction. NAACL 2022. - Residual compression and PLAID-style pruning referenced for multi-vector storage budgets.",
    "Baseline system and dataset: Group 133 Task-A report and dataset/DATASET_MANIFEST.md (WHO CC BY-NC-SA 3.0 IGO reports; NHS infographic; Wikimedia Commons anatomy images) - source of all measured baseline figures quoted here.",
])]
story += [Spacer(1, 4 * mm)]
story += [P("Appendix - Proposed Schema and Storage Layouts", "h1")]
story += [code_block([
    "-- SQLite table store (Enhancement B)",
    "CREATE TABLE _table_registry (",
    "  table_id TEXT PRIMARY KEY, sqlite_table TEXT, source_file TEXT,",
    "  page INTEGER, columns_json TEXT, units_json TEXT, row_count INTEGER);",
    "CREATE TABLE whs2024_p37_region_deaths (",
    "  region TEXT, deaths_2021 INTEGER, deaths_2019 INTEGER);",
    "",
    "-- Object storage layout (Enhancement C), key = SHA-256 of original",
    "s3://grp133-originals/sha256/ab/<hash>.jpg        # archived original",
    "s3://grp133-previews/sha256/ab/<hash>.webp        # 768px derivative",
    "s3://grp133-thumbs/sha256/ab/<hash>.webp          # 320px derivative",
    "-- Vector-DB metadata keeps: bucket, key, sha256, w, h, bytes, mime",
    "",
    "-- Page-image index (Enhancement A), per page",
    "{doc_id, page, image_key, n_patches, dim=128, dtype=fp16, bytes}",
])]
story += [Spacer(1, 6 * mm)]
story += [P("All baseline measurements in this plan (2,440 chunks; 98 "
            "extracted images / 3.13 MB; 102 thumbnails / 1.04 MB; 23.6 MB "
            "index; per-document extraction failures) are from live "
            "verification runs of the Task-A system documented in the "
            "Task-A report; forward-looking savings are labelled as "
            "targets to be validated by the pilots specified above.", "body")]

doc = SimpleDocTemplate(str(OUT), pagesize=A4,
                        leftMargin=20 * mm, rightMargin=20 * mm,
                        topMargin=18 * mm, bottomMargin=18 * mm,
                        title="Task-B Enhancement Plan - Multimodal RAG (Group 133, Healthcare)",
                        author="Group 133")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB)")
