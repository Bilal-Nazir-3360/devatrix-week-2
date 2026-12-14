import csv
import json
import time
from pathlib import Path

from answer import ask, chunks
from config import CHUNK_SIZE, TOP_K, MIN_SCORE

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "results"
RESULTS_DIR.mkdir(exist_ok=True)

questions = json.loads(
    (BASE_DIR / "questions" / "test_questions.json").read_text(encoding="utf-8")
)

chunk_text = {c["chunk_id"]: c["text"].lower() for c in chunks}

rows = []

for q in questions:
    r = ask(q["question"])

    sources = [cid.split("#")[0] for cid in r["retrieved"]]
    retrieved_text = " ".join(chunk_text[cid] for cid in r["retrieved"])

    if q["supported"]:
        retrieval_ok = (
            q["expected_source"] in sources
            and q["keyword"].lower() in retrieved_text
        )
        citation_ok = any(
            q["keyword"].lower() in chunk_text[cid] for cid in r["citations"]
        ) and not r["bad_citations"]
        behavior_ok = r["status"] == "answered"
    else:
        retrieval_ok = ""
        citation_ok = ""
        behavior_ok = r["status"] == "refused"

    rows.append({
        "question_id": q["id"],
        "question": q["question"],
        "supported": q["supported"],
        "retrieved_chunks": " | ".join(r["retrieved"]),
        "top_score": r["top_score"],
        "status": r["status"],
        "answer": r["answer"].replace("\n", " "),
        "citations": " | ".join(r["citations"]),
        "retrieval_ok": retrieval_ok,
        "citation_supports_answer": citation_ok,
        "behavior_ok": behavior_ok,
        "answer_correct_manual": "",
        "error": r["error"][:100],
    })

    print(q["id"], r["status"], r["top_score"], r["citations"])
    time.sleep(2)

with open(RESULTS_DIR / "final_results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)

with open(RESULTS_DIR / "final_results.json", "w", encoding="utf-8") as f:
    json.dump(
        {
            "config": {"chunk_size": CHUNK_SIZE, "top_k": TOP_K, "min_score": MIN_SCORE},
            "results": rows,
        },
        f,
        indent=2,
    )

print("saved results/final_results.csv and results/final_results.json")