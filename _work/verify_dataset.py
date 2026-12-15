"""Verify curated dataset files (read-only, data files passed as arg).

Usage: python -I _work/verify_dataset.py <dataset_root>

For each PDF: page count, extractable-text chars, embedded image count.
For each image: format and pixel dimensions (fully decoded via Pillow).
For each .txt: lines / words / chars.
"""
import sys
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image

root = Path(sys.argv[1])
print(f"{'FILE':<58} {'PAGES/SIZE':<22} {'TEXT CHARS':>10}  IMAGES  NOTES")
print("-" * 120)
totals = {"pdf": 0, "txt": 0, "img": 0}
for path in sorted(root.rglob("*")):
    if not path.is_file():
        continue
    rel = str(path.relative_to(root))
    ext = path.suffix.lower()
    if ext == ".pdf":
        totals["pdf"] += 1
        doc = fitz.open(path)
        chars = 0
        images = 0
        for page in doc:
            chars += len(page.get_text().strip())
            images += len(page.get_images(full=True))
        print(f"{rel:<58} {len(doc):<22} {chars:>10,}  {images:>6}  {path.stat().st_size/1e6:.2f} MB")
        doc.close()
    elif ext in {".jpg", ".jpeg", ".png"}:
        totals["img"] += 1
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            print(f"{rel:<58} {str(im.size):<22} {'-':>10}  {'-':>6}  {im.format} {path.stat().st_size/1024:.0f} KB")
    elif ext == ".txt":
        totals["txt"] += 1
        text = path.read_text(encoding="utf-8", errors="replace")
        words = len(text.split())
        lines = text.count("\n") + 1
        print(f"{rel:<58} {lines} lines{'':<12} {len(text):>10,}  {'-':>6}  {words} words")
    else:
        print(f"{rel:<58} SKIPPED (unknown type)")
print("-" * 120)
total = sum(totals.values())
print(f"TOTALS: {total} files = {totals['pdf']} PDFs + {totals['txt']} TXT + {totals['img']} images")
