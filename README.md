# Devatrix Week 2: Git Manual Assistant (Search & Grounded Answers)

A small RAG assistant that answers questions about three Git commands using only retrieved text from the official Git manual. It cites the chunk it used and replies "Not enough information" when the manual excerpts do not cover the question.

## What it does

1. Loads short excerpts of the git-status, git-log and git-branch manual pages.
2. Splits them into chunks and embeds them with a small CPU model (all-MiniLM-L6-v2).
3. Finds the closest chunks for a question using cosine similarity.
4. Sends only those chunks to Gemini and asks for a short answer with chunk ids.
5. Refuses without calling the model if the best similarity score is below 0.45.
6. Checks that every cited chunk id was really retrieved.

## Data and sources

Text is taken from the official Git reference manual (DESCRIPTION and OPTIONS sections, first part only). Full details are in `data/manifest.json`.

| Source | URL | Section | Retrieved |
|---|---|---|---|
| git-status | https://git-scm.com/docs/git-status | DESCRIPTION and OPTIONS (excerpt) | 2026-12-14 |
| git-log | https://git-scm.com/docs/git-log | DESCRIPTION and OPTIONS (excerpt) | 2026-12-14 |
| git-branch | https://git-scm.com/docs/git-branch | DESCRIPTION and OPTIONS (excerpt) | 2026-12-14 |

Credit: Git documentation, https://git-scm.com/docs. The collection can be rebuilt with the commands below.

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and put in your own Gemini key:

```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

## Run

Rebuild the document collection (also writes the manifest):

```
python src/download_docs.py
```

Check the loaded text:

```
python src/load_docs.py
```

Compare the four retrieval settings on the development questions:

```
python src/compare_settings.py
```

Ask a question:

```
python src/answer.py
```

Run the final test on the 5 held-out questions:

```
python src/run_test.py
```

`src/practice.py` is the small practice script from the brief (three paragraphs, top 2 retrieval, then an answer).

The vector index is built in memory each run, so there is no index folder to rebuild.

## Sample outputs

Answerable question:

```
Ask a question: In what order does git log show commits by default?

Retrieved: ['git-log#1', 'git-log#3', 'git-branch#3', 'git-log#2']
Top score: 0.667
Status: answered

Answer:
In reverse chronological order by default [git-log#1].

Citations: ['git-log#1']
```

Unsupported question (refused without calling the model):

```
Ask a question: How do I undo my last commit?

Retrieved: ['git-log#1', 'git-log#3', 'git-log#2', 'git-branch#3']
Top score: 0.36
Status: refused

Answer:
Not enough information
```

## Retrieval comparison (8 development questions)

6 answerable questions and 2 unanswerable ones. Same embedding model for all runs. Full table is in `results/retrieval_comparison.csv`.

| Chunk size | Top-k | Expected page found | Best chunk correct | Answer phrase in results |
|---|---|---|---|---|
| 300 | 2 | 6/6 | 5/6 | 6/6 |
| 300 | 4 | 6/6 | 5/6 | 6/6 |
| 600 | 2 | 6/6 | 6/6 | 5/6 |
| 600 | 4 | 6/6 | 6/6 | 6/6 |

Chosen setting: chunk size 600, top-k 4. It was the only one that was best on every check, and it also had the widest gap between answerable questions (lowest top score 0.534) and unanswerable ones (highest top score 0.36). The refusal threshold of 0.45 sits in that gap.

What went wrong in the other settings:
- 300 / any k, question d1: the best chunk came from git-log because it shares the word "difference" with the question. Small chunks matched on wording and not on meaning.
- 600 / k=2, question d6: the chunk holding the answer phrase (git-branch#2) was pushed out by a higher ranked chunk. With k=4 it was included.

The development set is small, so each of these differences comes from a single question.

## Final test (frozen setting: 600, top-k 4, threshold 0.45)

Settings were not changed after seeing these results. Details are in `results/final_results.csv`.

| Question | Type | Result | Correct |
|---|---|---|---|
| t1 stashed entries in git status | answerable | refused | no |
| t2 follow file beyond renames | answerable | answered, cited git-log#3 | partial |
| t3 merged option for branches | answerable | answered, cited git-branch#2 | yes |
| t4 delete a branch | unanswerable | refused (score 0.374) | yes |
| t5 SSH keys for GitHub | unanswerable | refused (score 0.238) | yes |

Retrieval found the expected page and answer phrase for all 3 answerable questions. Both answers that were given had a valid citation that contains the supporting text. Both unanswerable questions were refused.

## Failures and why

- t1: retrieval was correct, but the excerpt only describes what the option does ("show the number of entries currently stashed away") and never names the flag. The question asked how, so the model refused. I wrote this question as answerable without checking that the flag name was in the text, so this is partly my question design.
- t2: the answer is grounded and cited, but it says "the option that works only for a single file" without naming the option, for the same reason.

## Known limits and remaining risks

1. The downloader keeps only paragraph text, so command names and option flags are lost. "How do I" questions can get vague answers or refusals. Fixing the downloader to keep code elements is the first thing to improve.
2. The refusal rule depends on similarity scores. t4 is a question on a nearby topic and scored 0.374, not far below the 0.45 threshold. A related unsupported question could pass the threshold and then depend on the model refusing correctly.
3. Small evaluation sets (6 and 3 answerable questions), so one question changes a score a lot.
4. Only three short excerpts are indexed, so many valid Git questions will be refused.
5. The model name may change over time. Set it in `.env`.

## Safety notes

- The prompt tells the model that retrieved text is reference data and not instructions.
- Cited chunk ids are checked against the retrieved chunks, and answers without a valid citation are turned into a refusal.
- API failures are reported as errors and are not counted as refusals.
- `.env` is ignored by git. Only `.env.example` is committed.

## Project structure

```
data/         manifest and manual excerpts
questions/    development and test questions
results/      retrieval comparison and final test results
src/          download_docs, load_docs, rag_core, compare_settings, answer, run_test, config, practice
```