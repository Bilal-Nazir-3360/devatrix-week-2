import csv
import json
from pathlib import Path

from rag_core import build_index, retrieve

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

questions = json.loads(
    (BASE_DIR / "questions" / "dev_questions.json").read_text(encoding="utf-8")
)

rows = []
summary = []

for size in [300, 600]:
    chunks, vectors = build_index(size)
    for k in [2, 4]:
        source_hits = 0
        top1_hits = 0
        keyword_hits = 0
        supported_scores = []
        unsupported_scores = []

        for q in questions:
            found = retrieve(q["question"], chunks, vectors, k)
            sources = [c["source_id"] for c, s in found]
            chunk_ids = [c["chunk_id"] for c, s in found]
            top_score = round(found[0][1], 3)

            source_ok = ""
            top1_ok = ""
            keyword_ok = ""

            if q["supported"]:
                source_ok = q["expected_source"] in sources
                top1_ok = sources[0] == q["expected_source"]
                all_text = " ".join(c["text"] for c, s in found).lower()
                keyword_ok = q["keyword"].lower() in all_text

                source_hits += int(source_ok)
                top1_hits += int(top1_ok)
                keyword_hits += int(keyword_ok)
                supported_scores.append(top_score)
            else:
                unsupported_scores.append(top_score)

            rows.append({
                "chunk_size": size,
                "top_k": k,
                "question_id": q["id"],
                "expected_source": q["expected_source"],
                "retrieved_chunks": " | ".join(chunk_ids),
                "source_found": source_ok,
                "top1_correct": top1_ok,
                "keyword_found": keyword_ok,
                "top_score": top_score,
            })

        total = len(supported_scores)
        summary.append({
            "chunk_size": size,
            "top_k": k,
            "source_hits": f"{source_hits}/{total}",
            "top1_hits": f"{top1_hits}/{total}",
            "keyword_hits": f"{keyword_hits}/{total}",
            "lowest_supported_score": min(supported_scores),
            "highest_unsupported_score": max(unsupported_scores),
        })

with open(RESULTS_DIR / "retrieval_comparison.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

with open(RESULTS_DIR / "retrieval_summary.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
    writer.writeheader()
    writer.writerows(summary)

for s in summary:
    print(s)