"""Package the deliverable source zip (code + dataset + docs).

Excludes the virtualenv, the runtime data/ index (regenerable), tooling
scratch (_work, .claude) and __pycache__.
Usage: python -I _work/make_zip.py <project_root> <output_zip>
"""
import sys
import zipfile
from pathlib import Path

root = Path(sys.argv[1])
out = Path(sys.argv[2])
EXCLUDE_DIRS = {".venv", "data", "_work", ".claude", "__pycache__"}

count = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if rel.name == out.name:
            continue
        zf.write(path, rel)
        count += 1
print(f"Wrote {out} with {count} files, {out.stat().st_size/1e6:.1f} MB")
