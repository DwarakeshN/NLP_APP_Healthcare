"""End-to-end query tests against a running backend (data-only checks).

Usage: python -I _work/test_queries.py [base_url]
Prints, for each test query: top evidence (modality/source/score),
attribution, and sanity assertions (modality-filter purity etc.).
Exits non-zero if any assertion fails.
"""
import json
import sys
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"


def post(path: str, payload: dict) -> dict:
    req = urllib.request.Request(
        BASE + path, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.load(resp)


def get(path: str) -> dict:
    with urllib.request.urlopen(BASE + path, timeout=60) as resp:
        return json.load(resp)


failures = []

stats = get("/stats")
print("STATS:", json.dumps(stats))
assert stats["total_chunks"] > 100, "index unexpectedly small"
assert stats["by_modality"]["image"] > 10, "too few image chunks"
assert stats["by_modality"]["table"] > 0, "no table chunks extracted"

TESTS = [
    ("all", "What are the five moments for medication safety?"),
    ("images_only", "labelled anatomical diagram of the human heart aorta ventricles"),
    ("text_only", "What are the warning signs of a heart attack or stroke?"),
    ("all", "Which countries report the highest diabetes prevalence?"),
    ("text_only", "How many people are affected by tuberculosis globally?"),
]

for modality, question in TESTS:
    out = post("/query", {"question": question, "modality": modality, "top_k": 6})
    print(f"\n=== [{modality}] {question}")
    print(f"mode={out['generation_mode']} embeddings={out['embedding_mode']} "
          f"attribution={out['attribution']}")
    for r in out["results"]:
        print(f"  #{r['rank']} {r['modality']:<6} score={r['score']:.3f} "
              f"{r['source_file']} p.{r['page']} :: {r['text'][:110]!r}")
    mods = {r["modality"] for r in out["results"]}
    if modality == "text_only" and "image" in mods:
        failures.append(f"text_only leaked images: {question}")
    if modality == "images_only" and mods - {"image"}:
        failures.append(f"images_only leaked non-images {mods}: {question}")
    if modality == "all" and not out["results"]:
        failures.append(f"all returned nothing: {question}")
    if not out["answer"].strip():
        failures.append(f"empty answer: {question}")

print("\n" + ("FAILURES: " + "; ".join(failures) if failures else "ALL QUERY TESTS PASSED"))
sys.exit(1 if failures else 0)
