"""Build the Part-B Literature Survey PDF (Group 133, Healthcare).

Usage: .venv\\Scripts\\python -I _work/build_survey.py <project_root>
Output: reports/PartB_Group133_LiteratureSurvey.pdf
"""
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)

ROOT = Path(sys.argv[1]).resolve()
OUT = ROOT / "reports" / "PartB_Group133_LiteratureSurvey.pdf"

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
    "h3": ParagraphStyle("h3", fontName="Helvetica-Bold", fontSize=10.5,
                         leading=14, spaceBefore=8, spaceAfter=3, textColor=TEAL_DARK),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5,
                           leading=15.5, alignment=TA_JUSTIFY, spaceAfter=6),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=10.5,
                             leading=15, alignment=TA_LEFT, spaceAfter=3),
    "caption": ParagraphStyle("caption", fontName="Helvetica-Oblique", fontSize=9,
                              leading=12, alignment=TA_CENTER, textColor=GREY_TEXT,
                              spaceBefore=3, spaceAfter=10),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=11.5),
    "cellw": ParagraphStyle("cellw", fontName="Helvetica-Bold", fontSize=8.5,
                            leading=11.5, textColor=colors.white),
    "ref": ParagraphStyle("ref", fontName="Helvetica", fontSize=9.5,
                          leading=14, alignment=TA_LEFT, spaceAfter=4,
                          leftIndent=14, firstLineIndent=-14),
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


def styled_table(header, rows, col_widths):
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


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GREY_TEXT)
    canvas.drawString(20 * mm, 12 * mm,
                      "Group 133 - Multimodal RAG for Healthcare - Assignment 1 (GS-6), Part-B Literature Survey")
    canvas.drawRightString(190 * mm, 12 * mm, f"Page {doc.page}")
    canvas.setStrokeColor(TEAL)
    canvas.setLineWidth(0.6)
    canvas.line(20 * mm, 15 * mm, 190 * mm, 15 * mm)
    canvas.restoreState()


story = []

# ---------------------------------------------------------------- cover
story += [Spacer(1, 30 * mm), P("Assignment 1 - GS-6", "subtitle"), Spacer(1, 6 * mm)]
story += [P("Part-B Literature Survey", "title"), Spacer(1, 4 * mm)]
story += [P("Multimodal Retrieval-Augmented Generation and Visual "
            "Document Understanding", "title"), Spacer(1, 8 * mm)]
story += [P("Vision-language embeddings, layout-aware parsing, chart and "
            "table question answering, and page-image retrieval - "
            "fourteen papers reviewed and synthesised", "subtitle"),
          Spacer(1, 16 * mm)]
cover_info = [
    [P("<b>Group Number</b>", "cell"), P("133", "cell")],
    [P("<b>Research Area</b>", "cell"),
     P("Multimodal Retrieval Augmented Generation and Visual Document Understanding", "cell")],
    [P("<b>Papers Reviewed</b>", "cell"), P("14 (2020-2025), across four clusters", "cell")],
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
story += [mt, PageBreak()]

# ---------------------------------------------------------------- 1 intro
story += [P("1. Introduction: Why Multimodal RAG, and How This Survey Is Organised", "h1")]
story += [P(
    "Retrieval-Augmented Generation (RAG) grounded language models in "
    "external corpora, but its first implementations assumed the corpus was "
    "already clean text. Healthcare documents violate that assumption "
    "structurally: statistics live in tables, disease burden is drawn as "
    "charts, and anatomy is taught with labelled diagrams. The research "
    "arc reviewed here explains how the field responded in three waves. "
    "First, <b>vision-language foundations</b> (CLIP, BLIP, LLaVA) made it "
    "possible to embed and generate over images and text in one space "
    "[2][3][4]. Second, <b>document-understanding models</b> attacked the "
    "parsing problem directly - either by injecting layout into text "
    "encoders (LayoutLM family [5][6]) or by removing OCR altogether "
    "(Donut [7], Nougat [8]). Third, <b>structured-reasoning benchmarks</b> "
    "for charts and tables (TaPas [9], ChartQA [10]) showed that retrieval "
    "alone is insufficient when the answer must be computed. These strands "
    "converge in <b>late-interaction page-image retrieval</b> (ColBERT "
    "[11], ColPali [12]) and its RAG systems (VisRAG [13], M3DocRAG [14]), "
    "which treat a document page as an image end-to-end.")]
story += [P(
    "<b>Review method.</b> This is a narrative survey of 14 representative "
    "papers (2020-2025) selected for influence and direct relevance to the "
    "four mandated strands - vision-language embeddings, layout-aware "
    "parsing, chart/table QA, and multimodal RAG architectures - "
    "verified against arXiv and proceedings records at writing time. "
    "Papers are reviewed cluster-wise (Sections 2-5), compared in a single "
    "landscape table (Section 6), and then synthesised: Section 7 draws "
    "the convergences, unresolved problems and consequences for a "
    "healthcare multimodal RAG system such as the one built in Part-A of "
    "this assignment, whose design choices (CLIP image indexing, "
    "captioning, Markdown tables) correspond to - and are measurably "
    "superseded by - specific reviewed approaches.")]
story += [P("Table 1 - Field timeline (milestone papers by year)", "tbl_title")]
story += [styled_table(
    ["Year", "Milestone", "Why it mattered"],
    [
        ["2020", "RAG [1]; LayoutLM [5]; TaPas [9]; ColBERT [11]",
         "Retrieval grounding, layout-aware document encoding, table QA without logical forms, and late-interaction retrieval all arrive in one year"],
        ["2021", "CLIP [2]",
         "Contrastive image-text pretraining creates a shared embedding space usable zero-shot"],
        ["2022", "BLIP [3]; LayoutLMv3 [6]; Donut [7]; ChartQA [10]",
         "Generative VLM pretraining matures; unified text+image masking; OCR-free document understanding; chart reasoning benchmark"],
        ["2023", "LLaVA [4]; Nougat [8]",
         "Instruction-tuned VLMs become practical generators; neural OCR for scientific pages at scale"],
        ["2024-25", "ColPali [12]; VisRAG [13]; M3DocRAG [14]",
         "Page-image late-interaction retrieval and full vision-based RAG systems; ViDoRe/M3DocVQA benchmarks"],
    ], [22 * mm, 58 * mm, 90 * mm])]

# ---------------------------------------------------------------- 2 foundations
story += [P("2. Foundations: Retrieval-Augmented Generation and Vision-Language Models", "h1")]
story += [P("2.1 Lewis et al. (2020) - Retrieval-Augmented Generation [1]", "h3")]
story += [P(
    "The RAG paper established the now-canonical retrieve-then-generate "
    "architecture: a dense passage retriever over a frozen corpus feeds "
    "passages to a sequence-to-sequence generator, which improves "
    "knowledge-intensive QA and generation while making provenance "
    "inspectable. Its enduring lesson for multimodal work is architectural "
    "rather than textual: retrieval and generation are separable problems "
    "with separate failure modes, and improving the retriever improves the "
    "system even with the generator fixed. Every multimodal RAG system "
    "reviewed below inherits this contract - and its blind spot: the "
    "corpus was assumed to be text, so [1] offers no account of what to "
    "retrieve when evidence is a chart region or a table cell.")]
story += [P("2.2 Radford et al. (2021) - CLIP [2]", "h3")]
story += [P(
    "Contrastive Language-Image Pre-training learns a joint embedding "
    "space from 400M image-caption pairs: images and their captions are "
    "pulled together, mismatched pairs pushed apart. Retrieval, zero-shot "
    "classification and cross-modal search then reduce to nearest-neighbour "
    "geometry. For document systems CLIP's gift is <i>caption-free visual "
    "matching</i>: a text query can retrieve an image it has never seen "
    "described. Its limits are equally defining: a single vector per image "
    "compresses away layout and fine detail, its 224-pixel input is coarse "
    "for dense pages, and contrastive training on web captions transfers "
    "imperfectly to charts and tables - weaknesses the ViDoRe benchmark "
    "later quantified for document retrieval (vanilla SigLIP/CLIP-class "
    "models score far below page-image late interaction [12]). CLIP "
    "remains, however, the pragmatic baseline our Part-A system uses, and "
    "the source of the 'embed the picture, embed the query, meet in the "
    "middle' intuition."),
]
story += [P("2.3 Li et al. (2022) - BLIP [3]; Liu et al. (2023) - LLaVA [4]", "h3")]
story += [P(
    "BLIP added caption bootstrapping and generative (not only "
    "contrastive) pretraining, showing that image-text models could be "
    "<i>writers</i> as well as matchers - the capability later exploited "
    "to caption retrieved images for text pipelines. LLaVA brought "
    "instruction tuning to VLMs: a CLIP vision encoder projected into a "
    "large language model, fine-tuned on machine-generated multimodal "
    "instruction data, yielding a general-purpose visual assistant. "
    "Together with contemporaneous few-shot VLMs (Flamingo), they define "
    "the generator side of modern multimodal RAG: given retrieved page "
    "images, a VLM can read, reason and cite - but also hallucinate, which "
    "is why retrieval quality and grounding, not generation fluency, "
    "dominate system reliability (Sections 5 and 7).")]

# ---------------------------------------------------------------- 3 parsing
story += [P("3. Layout-Aware Document Parsing: From OCR-Dependent to OCR-Free", "h1")]
story += [P("3.1 Xu et al. (2020) - LayoutLM [5]; Huang et al. (2022) - LayoutLMv3 [6]", "h3")]
story += [P(
    "LayoutLM encodes words with their 2-D bounding-box coordinates "
    "alongside text embeddings, pretraining on scanned documents so that "
    "'where' on the page informs 'what'. It set the pattern for the "
    "layout-aware family: document understanding becomes sequence "
    "labelling over (text, x, y) triples. LayoutLMv3 unified the picture "
    "by masking both text <i>and</i> image patches and aligning words to "
    "patches, reaching leading results on forms, receipts and document "
    "VQA (ACM Multimedia 2022). Both families nevertheless presuppose an "
    "OCR engine upstream to supply words and boxes - LayoutLMv3 consumes "
    "OCR tokens - so OCR errors, reading-order mistakes and missing text "
    "layers propagate silently, exactly the brittleness measured in our "
    "baseline (text-poor and vector-only pages). They excel when OCR is "
    "good; clinical scans and infographics are where it is not.")]
story += [P("3.2 Kim et al. (2022) - Donut [7]; Blecher et al. (2023) - Nougat [8]", "h3")]
story += [P(
    "Donut removes OCR entirely: a Swin vision encoder reads the document "
    "image and an autoregressive decoder emits structured output (e.g. "
    "JSON fields) directly, pretrained with a synthetic-data engine. "
    "Nougat applies the same OCR-free recipe at scale to academic PDFs, "
    "converting pages to structured markup including mathematics and "
    "tables, and releasing a large paired PDF/markup corpus. The OCR-free "
    "line proves pixels suffice for <i>transcription</i>, but transcription "
    "is still parsing: these systems must decide reading order and "
    "structure explicitly, and their outputs are linearised text/markup - "
    "the very representation whose lossiness motivates skipping parsing "
    "for retrieval (Section 5). Their lasting contribution is "
    "architectural evidence that a vision encoder + decoder can own the "
    "whole page, paving the way for models that skip text altogether when "
    "the task is finding, rather than transcribing, evidence.")]

# ---------------------------------------------------------------- 4 chart/table
story += [P("4. Chart and Table Question Answering: Retrieval Is Not Reasoning", "h1")]
story += [P("4.1 Herzig et al. (2020) - TaPas [9]", "h3")]
story += [P(
    "TaPas pretrains BERT over tables with row/column positional "
    "embeddings on millions of Wikipedia table-text pairs, then answers "
    "questions by <i>selecting cells</i> and optionally applying an "
    "aggregation operator - no logical-form generation, trained from weak "
    "supervision (denotations only). Its lesson endures: table QA is "
    "structurally different from prose QA. The answer is usually a cell "
    "or an aggregate over cells, row/column identity matters more than "
    "sentence semantics, and an embedding of linearised Markdown - our "
    "baseline's approach - throws away exactly the structure these models "
    "reintroduce. TaPas also demonstrates transfer: pretraining on "
    "general tables improves downstream table QA substantially, suggesting "
    "domain tables (clinical statistics) benefit from the same recipe.")]
story += [P("4.2 Masry et al. (2022) - ChartQA [10]", "h3")]
story += [P(
    "ChartQA (Findings of ACL 2022) benchmarks questions over real charts "
    "requiring visual plus logical/arithmetic reasoning: reading values "
    "off axes, comparing bars, computing differences and ratios. Human "
    "questions deliberately exceed template-generated ones in reasoning "
    "depth, and even strong models of the era lagged far behind humans, "
    "exposing compositional weaknesses: value extraction errors compound "
    "into wrong arithmetic. ChartQA's systems (VisionTaPas and relatives) "
    "must first recover a data table from pixels - via chart-to-table "
    "extraction - before reasoning, foreshadowing both the difficulty of "
    "our NCD tables for ruled-line parsers and the Task-B proposal to "
    "execute computations in SQLite rather than in LLM tokens. The "
    "benchmark's verdict generalises: for healthcare statistics, "
    "<i>where the number came from</i> and <i>who added it</i> are "
    "correctness requirements, not niceties.")]

# ---------------------------------------------------------------- 5 multimodal RAG
story += [P("5. Late Interaction and Vision-Based Multimodal RAG", "h1")]
story += [P("5.1 Khattab &amp; Zaharia (2020) - ColBERT [11]", "h3")]
story += [P(
    "ColBERT introduced late interaction for text retrieval: documents "
    "and queries are encoded as <i>sets</i> of token vectors, scored by "
    "MaxSim (each query token matches its best document token; scores "
    "sum). Unlike single-vector bi-encoders, late interaction preserves "
    "token-level granularity for re-ranking while keeping offline "
    "indexing cheap, and unlike cross-encoders it remains retriever-fast. "
    "ColBERT is the conceptual bridge to document-image retrieval: "
    "replace text tokens with image patches and the same scoring finds "
    "the page region that answers each part of the query - the move "
    "ColPali makes [12]. Its costs - multi-vector storage and scoring "
    "overhead - also transfer, and dominate the engineering discussion "
    "below.")]
story += [P("5.2 Faysse et al. (2024) - ColPali [12]", "h3")]
story += [P(
    "ColPali feeds page images through a vision-language model "
    "(PaliGemma) to obtain one embedding per image patch, then applies "
    "ColBERT-style MaxSim between query tokens and patches. On the "
    "authors' ViDoRe benchmark (10 page-level retrieval tasks over PDFs "
    "containing text, figures, infographics and tables), ColPali reaches "
    "81.3 nDCG@5 versus 67.0 for the strongest text pipeline (BGE-M3 over "
    "captioned pages) and 65.5 for OCR-based retrieval - and 94.4 on the "
    "healthcare-themed task, among its highest scores. The ablation is "
    "the important part for practitioners: <i>captioning and OCR "
    "pipelines lose to simply embedding the pixels</i>, with the largest "
    "gaps exactly on visually dense infographic and table tasks. The "
    "price is index size (roughly a thousand 128-dimensional patch "
    "vectors per page) and VLM compute at query time - costs our Task-B "
    "plan budgets explicitly with pooling, quantization and hybrid "
    "routing.")]
story += [P("5.3 Yu et al. (2024) - VisRAG [13]; Cho et al. (2024) - M3DocRAG [14]", "h3")]
story += [P(
    "VisRAG (ICLR 2025) completes the vision-only loop: a VLM-based "
    "retriever embeds document pages as images, and a VLM generator "
    "answers from retrieved page images, trained on open plus synthetic "
    "data; the authors report 20-40% end-to-end gains over text-based "
    "RAG with strong data efficiency. M3DocRAG (Cho et al.) assembles "
    "the same pattern for multi-page, multi-document visual QA - "
    "ColPali-style page retrieval feeding a multimodal generator "
    "(Qwen2-VL) - and contributes the M3DocVQA benchmark (3,000+ PDFs, "
    "40,000+ pages), reporting state-of-the-art results on multi-page "
    "document VQA. Read together, [13] and [14] mark the field's "
    "consensus architecture for document RAG in 2024-25: <b>retrieve "
    "pages as images, generate from images, cite pages</b> - with text "
    "indices retained where prose volume or cost dominates, an "
    "explicitly hybrid stance our Task-B roadmap adopts.")]

# ---------------------------------------------------------------- 6 comparison
story += [P("Table 2 - Landscape of Reviewed Papers", "tbl_title")]
story += [styled_table(
    ["Paper (year)", "Input", "Core idea", "Principal limitation"],
    [
        ["RAG [1] 2020", "Text passages", "Dense retrieval + generator with provenance", "Assumes a text corpus; silent on visual evidence"],
        ["CLIP [2] 2021", "Image + caption", "Contrastive joint embedding; zero-shot matching", "One vector/image; coarse for dense pages, charts, tables"],
        ["BLIP [3] 2022", "Image + text", "Bootstrapped captioning; generative + contrastive pretraining", "Caption quality bounds downstream text pipelines"],
        ["LLaVA [4] 2023", "Image + instruction", "CLIP vision encoder projected into LLM; instruction tuning", "Hallucination; no retrieval grounding by itself"],
        ["LayoutLM [5] 2020", "OCR words + boxes", "Layout-aware pretraining (text + coordinates)", "OCR-dependent; reading-order errors propagate"],
        ["LayoutLMv3 [6] 2022", "OCR words + image patches", "Unified text/image masking; word-patch alignment", "Still consumes OCR tokens upstream"],
        ["Donut [7] 2022", "Document image", "OCR-free encoder-decoder to structured output", "Must linearise structure; transcription, not retrieval"],
        ["Nougat [8] 2023", "PDF page image", "Neural OCR to markup at scale (Donut recipe)", "Same linearisation limits; academic-domain focus"],
        ["TaPas [9] 2020", "Table + question", "Cell selection + aggregation operators; table pretraining", "Needs a recovered table; limited operators"],
        ["ChartQA [10] 2022", "Chart image + question", "Benchmark demanding visual + arithmetic reasoning", "Shows extraction errors compound; hard for all models then"],
        ["ColBERT [11] 2020", "Text query/passage", "Late interaction (MaxSim over token vectors)", "Multi-vector storage/scoring cost (text only)"],
        ["ColPali [12] 2024", "Page image + text query", "VLM patch multi-vectors + MaxSim; no OCR/parsing", "GPU compute; ~100x single-vector index size"],
        ["VisRAG [13] 2024", "Page images end-to-end", "Vision-only retriever + VLM generator trained for documents", "VLM cost/latency; training data dependence"],
        ["M3DocRAG [14] 2024", "Multi-page documents", "ColPali retrieval + MLM answering; M3DocVQA benchmark", "Multi-hop/cross-document reasoning still fragile"],
    ], [38 * mm, 38 * mm, 52 * mm, 42 * mm])]
story += [P("6. Synthesis: Convergences, Open Problems, and Consequences for Healthcare Multimodal RAG", "h1")]
story += [P("<b>Convergence 1 - from parsing to pixels.</b> The arc "
            "LayoutLM (OCR + layout) -&gt; Donut/Nougat (no OCR, still "
            "transcribe) -&gt; ColPali/VisRAG (no OCR, no transcription; "
            "retrieve pages) is a steady deletion of pipeline stages, "
            "each deletion motivated by measured losses at the deleted "
            "stage. ViDoRe's gaps (81.3 vs 65-67 nDCG@5 for OCR/caption "
            "pipelines [12]) quantify what our own baseline experienced "
            "qualitatively: a vector infographic with no extractable "
            "image, an infographic with 363 characters of text, and "
            "unruled tables the parser missed entirely. The reviewed "
            "evidence says these are not edge cases to patch but the "
            "expected failure surface of parse-first designs on visual "
            "documents.", "body")]
story += [P("<b>Convergence 2 - retrieval granularity beats embedding "
            "size.</b> Single-vector CLIP-style matching [2] is "
            "systematically beaten on documents by token/patch-level "
            "late interaction [11][12], because a page's answer-bearing "
            "region is small relative to the page. Healthcare pages "
            "amplify this: the critical cell in a 40-column statistics "
            "table, or the label on one anatomical structure, is exactly "
            "what a single page/document vector averages away. "
            "Granularity - patches, cells, regions - is the axis along "
            "which document retrieval improved fastest.", "body")]
story += [P("<b>Convergence 3 - generation is solved enough; grounding "
            "is not.</b> Instruction-tuned VLMs [4][13][14] can read "
            "retrieved pages fluently, yet ChartQA [10] and the RAG "
            "literature [1] agree that errors concentrate in locating "
            "the right evidence and computing over it faithfully. "
            "Systems therefore compete on retriever quality, citation "
            "discipline and - for numbers - on delegating arithmetic to "
            "executable structures (TaPas's operators [9] are the "
            "learned ancestor of our proposed SQL sub-pipeline). "
            "Adaptive-retrieval work such as Self-RAG (Asai et al., 2024) "
            "extends the same lesson to the query side: retrieve/compute "
            "only when the question's shape demands it.", "body")]
story += [P("<b>Open problems.</b> (i) <i>Cost of granularity</i>: "
            "multi-vector indexes and VLM query encoding are 1-2 orders "
            "of magnitude heavier than single-vector ones; pooling, "
            "quantization and pruning [11][12] mitigate but do not "
            "erase this, and benchmarks rarely report bytes/page or "
            "latency alongside nDCG. (ii) <i>Numeric faithfulness</i>: "
            "no reviewed system guarantees exact aggregation over "
            "extracted tables; ChartQA-style reasoning remains brittle "
            "when cell extraction errs [10]. (iii) <i>Domain and "
            "language transfer</i>: ViDoRe includes a healthcare task "
            "(where ColPali scores 94.4 [12]) but clinical documents "
            "add scanners, handwriting, privacy constraints and "
            "terminology shift largely absent from public benchmarks. "
            "(iv) <i>Evaluation mismatch</i>: page-level nDCG "
            "[12][14] does not measure answer faithfulness, citation "
            "correctness or numeric exactness end-to-end; VisRAG's "
            "end-to-end gains [13] are the exception and use custom "
            "training. (v) <i>Modality attribution and audit</i>: "
            "clinical deployment needs to know whether an answer came "
            "from text, a table cell or a figure - a requirement none "
            "of the reviewed systems exposes natively.", "body")]
story += [P("<b>Consequences for our system.</b> Read against this "
            "survey, our Task-A baseline is a faithful specimen of the "
            "pre-ColPali generation: CLIP single-vector image retrieval "
            "[2], VLM/CLIP captioning in the BLIP spirit [3], "
            "pdfplumber tables as Markdown (the representation TaPas "
            "and ChartQA warn against for computation [9][10]), and "
            "layout-blind text chunking. That it works as well as it "
            "does on prose questions and fails precisely where the "
            "literature predicts (vector pages, unruled tables, "
            "arithmetic) is corroboration, not coincidence. The Task-B "
            "roadmap therefore tracks the reviewed convergence rather "
            "than inventing against it: page-image late-interaction "
            "retrieval for dense pages [12][13][14], executable table "
            "reasoning instead of narrated arithmetic [9][10], and "
            "storage engineering sized for multi-vector reality "
            "[11][12]. The added modality-attribution accounting is our "
            "small, deployment-driven extension beyond the reviewed "
            "systems, targeting open problem (v).", "body")]
story += [P("7. Conclusion", "h1")]
story += [P(
    "Fourteen papers across five years tell one story with three "
    "morals. Vision-language embeddings made images searchable [2][3]; "
    "layout-aware and OCR-free parsing made documents machine-readable "
    "without (eventually) OCR [5][6][7][8]; chart/table QA proved that "
    "finding evidence and computing over it are different problems "
    "[9][10]; and late-interaction page retrieval with VLM generation "
    "fused the strands into vision-based RAG that outperforms "
    "parse-first pipelines on exactly the visually dense documents "
    "healthcare produces [11][12][13][14]. The open frontier is no "
    "longer whether pixels beat parsing for retrieval - ViDoRe settles "
    "that - but how to pay for granularity, guarantee numeric "
    "faithfulness, and audit which modality an answer relied on. A "
    "healthcare multimodal RAG system designed today should therefore "
    "retrieve pages as images where layout carries meaning, compute "
    "over tables executably, keep single-vector text retrieval where "
    "prose dominates, and report its evidence trail - which is "
    "precisely the enhancement path specified in Part-A Task-B of this "
    "assignment.", "body")]

# ---------------------------------------------------------------- refs
story += [P("References", "h1")]
refs = [
    "[1] Lewis, P. et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. Advances in Neural Information Processing Systems (NeurIPS) 33.",
    "[2] Radford, A. et al. (2021). Learning Transferable Visual Models From Natural Language Supervision. International Conference on Machine Learning (ICML). (CLIP)",
    "[3] Li, J. et al. (2022). BLIP: Bootstrapping Language-Image Pre-training for Unified Vision-Language Understanding and Generation. ICML.",
    "[4] Liu, H. et al. (2023). Visual Instruction Tuning. Advances in Neural Information Processing Systems (NeurIPS). (LLaVA)",
    "[5] Xu, Y. et al. (2020). LayoutLM: Pre-training of Text and Layout for Document Image Understanding. ACM SIGKDD.",
    "[6] Huang, Y. et al. (2022). LayoutLMv3: Pre-training for Document AI with Unified Text and Image Masking. ACM Multimedia.",
    "[7] Kim, G. et al. (2022). OCR-free Document Understanding Transformer (Donut). European Conference on Computer Vision (ECCV).",
    "[8] Blecher, L. et al. (2023). Nougat: Neural Optical Understanding and Generation Reading Tools. arXiv:2308.13418.",
    "[9] Herzig, J. et al. (2020). TaPas: Weakly Supervised Table Parsing via Pre-training. Annual Meeting of the Association for Computational Linguistics (ACL).",
    "[10] Masry, A. et al. (2022). ChartQA: A Benchmark for Question Answering about Charts with Visual and Logical Reasoning. Findings of ACL 2022.",
    "[11] Khattab, O. and Zaharia, M. (2020). ColBERT: Efficient and Effective Passage Search via Contextualized Late Interaction over BERT. ACM SIGIR.",
    "[12] Faysse, M. et al. (2024). ColPali: Efficient Document Retrieval with Vision Language Models. arXiv:2407.01449 (ICLR 2025).",
    "[13] Yu, S. et al. (2024). VisRAG: Vision-based Retrieval-augmented Generation on Multi-modality Documents. arXiv:2410.10594 (ICLR 2025).",
    "[14] Cho, J. et al. (2024). M3DocRAG: Multi-modal Retrieval is What You Need for Multi-page Multi-document Understanding. arXiv:2411.04952.",
]
for r in refs:
    story += [P(r, "ref")]
story += [Spacer(1, 6 * mm)]
story += [P(
    "Bibliographic details (authors, venues, arXiv identifiers and the "
    "ViDoRe/M3DocVQA figures quoted in Sections 5-6) were verified "
    "against arXiv and proceedings records in December 2026. Dataset "
    "and system references to our own Part-A work are documented in "
    "the Task-A report and dataset/DATASET_MANIFEST.md.", "body")]

doc = SimpleDocTemplate(str(OUT), pagesize=A4,
                        leftMargin=20 * mm, rightMargin=20 * mm,
                        topMargin=18 * mm, bottomMargin=18 * mm,
                        title="Part-B Literature Survey - Multimodal RAG (Group 133)",
                        author="Group 133")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Wrote {OUT} ({OUT.stat().st_size/1024:.0f} KB)")
