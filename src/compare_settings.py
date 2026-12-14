# compare_settings.py
# Step 3: run the same development questions with all 4 settings
# (chunk size 300/600 x top-k 2/4) and record if the expected source appears.
#
# Question file format (questions/dev_questions.json):
# [
#   {"id": "d1", "question": "...", "supported": true,
#    "expected_doc": "git-log", "expected_section": "DESCRIPTION"},
#   {"id": "d7", "question": "...", "supported": false,
#    "expected_doc": null, "expected_section": null}
# ]

import csv
import json
import os

from config import CHUNK_SIZES, TOP_KS
from search import search, source_found

with open("questions/dev_questions.json", encoding="utf-8") as f:
    questions = json.load(f)
os.makedirs("results", exist_ok=True)

detail_rows = []
summary_lines = []
summary_lines.append("| chunk size | top-k | expected source found | avg top score (supported) | avg top score (unsupported) | max top score (unsupported) |")
summary_lines.append("|---|---|---|---|---|---|")

for size in CHUNK_SIZES:
    for k in TOP_KS:
        found_count = 0
        supported_count = 0
        supported_scores = []
        unsupported_scores = []

        for q in questions:
            results = search(q["question"], size, k)
            top_score = results[0]["score"]

            if q["supported"]:
                supported_count = supported_count + 1
                rank = source_found(results, q["expected_doc"], q["expected_section"])
                if rank > 0:
                    found_count = found_count + 1
                supported_scores.append(top_score)
                expected = q["expected_doc"] + " / " + q["expected_section"]
            else:
                rank = ""
                unsupported_scores.append(top_score)
                expected = "none (unsupported)"

            detail_rows.append([size, k, q["id"], q["supported"], expected, rank,
                                round(top_score, 3), results[0]["chunk_id"]])

        avg_s = sum(supported_scores) / len(supported_scores)
        avg_u = sum(unsupported_scores) / len(unsupported_scores)
        max_u = max(unsupported_scores)
        summary_lines.append("| " + str(size) + " | " + str(k) + " | "
                             + str(found_count) + "/" + str(supported_count) + " | "
                             + str(round(avg_s, 3)) + " | " + str(round(avg_u, 3)) + " | "
                             + str(round(max_u, 3)) + " |")

# save the detail rows as CSV
with open("results/retrieval_comparison.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["chunk_size", "top_k", "question_id", "supported", "expected_source",
                     "found_at_rank (0 = missed)", "top_score", "top_chunk_id"])
    writer.writerows(detail_rows)

# save and print the summary table
with open("results/retrieval_comparison.md", "w", encoding="utf-8") as f:
    f.write("\n".join(summary_lines) + "\n")

print("\n".join(summary_lines))
print("")
print("MISSES (supported question, expected source not in results):")
for row in detail_rows:
    if row[3] and row[5] == 0:
        print("  chunk", row[0], "top-k", row[1], "question", row[2], "expected", row[4])
print("")
print("Saved results/retrieval_comparison.csv and results/retrieval_comparison.md")