# run_test.py
# Step 5: run the FROZEN setting on the 5 new test questions.
# Run this ONCE. Do not change the settings after you see the results.
#
# Question file format (questions/test_questions.json): same as the dev file.

import json
import os
import sys
import time

from config import FINAL_CHUNK_SIZE, FINAL_TOP_K, SCORE_THRESHOLD
from answer import answer_question, settings_are_frozen
from search import search, source_found

if not settings_are_frozen():
    print("Freeze the settings in src/config.py first (step 4).")
    sys.exit(1)

if os.path.exists("results/final_results.json"):
    print("results/final_results.json already exists.")
    print("Delete it only if you really want to run the test again.")
    sys.exit(1)

with open("questions/test_questions.json", encoding="utf-8") as f:
    questions = json.load(f)
os.makedirs("results", exist_ok=True)

output = []
for q in questions:
    print("Running", q["id"], "-", q["question"])
    result = answer_question(q["question"])
    result["id"] = q["id"]
    result["supported"] = q["supported"]
    result["expected_doc"] = q["expected_doc"]
    result["expected_section"] = q["expected_section"]

    # automatic check: did retrieval bring back the expected section?
    if q["supported"]:
        results = search(q["question"], FINAL_CHUNK_SIZE, FINAL_TOP_K)
        result["retrieval_success"] = source_found(results, q["expected_doc"], q["expected_section"]) > 0
    else:
        result["retrieval_success"] = None

    # these two you fill in BY HAND after reading the answer
    result["answer_correct"] = "TODO"
    result["citation_supported"] = "TODO"
    result["notes"] = ""
    output.append(result)
    time.sleep(3)

with open("results/final_results.json", "w", encoding="utf-8") as f:
    json.dump({"chunk_size": FINAL_CHUNK_SIZE, "top_k": FINAL_TOP_K,
               "score_threshold": SCORE_THRESHOLD, "results": output},
              f, indent=2, ensure_ascii=False)
print("Saved results/final_results.json  (now fill answer_correct and citation_supported by hand)")