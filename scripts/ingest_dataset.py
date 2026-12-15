"""CLI: index the default healthcare dataset without starting the servers.

Usage (from the project root):
    .venv\\Scripts\\python scripts/ingest_dataset.py [--keep-existing]

The same ingestion is available in the UI via the
"Index default healthcare dataset" button (POST /ingest-default).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import config  # noqa: E402
from app.embeddings import Embedder  # noqa: E402
from app.vectorstore import VectorStore  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--keep-existing", action="store_true",
                        help="Do not reset the collections before indexing")
    args = parser.parse_args()

    embedder = Embedder()
    store = VectorStore(embedder)
    if not args.keep_existing:
        store.reset()
    files = [p for p in sorted(config.DATASET_DIR.rglob("*"))
             if p.is_file() and p.suffix.lower() in {".pdf", ".txt", ".png", ".jpg", ".jpeg"}]
    print(f"Indexing {len(files)} dataset files ...")
    result = store.ingest_files(files)
    print(json.dumps(result, indent=2))
    print("Final index stats:", json.dumps(store.stats(), indent=2))


if __name__ == "__main__":
    main()
