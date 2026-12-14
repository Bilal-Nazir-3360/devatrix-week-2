# search.py - find the chunks closest to a question

import json

import faiss
from sentence_transformers import SentenceTransformer

from config import MODEL_NAME, INDEX_FOLDER

model = None      # the embedding model (loaded the first time we need it)
loaded = {}       # indexes already loaded, one per chunk size


def get_model():
    global model
    if model is None:
        model = SentenceTransformer(MODEL_NAME)
    return model


def load_index(chunk_size):
    if chunk_size not in loaded:
        index = faiss.read_index(INDEX_FOLDER + "/faiss_" + str(chunk_size) + ".index")
        with open(INDEX_FOLDER + "/chunks_" + str(chunk_size) + ".json", encoding="utf-8") as f:
            chunks = json.load(f)
        loaded[chunk_size] = (index, chunks)
    return loaded[chunk_size]


def search(question, chunk_size, top_k):
    """Return the top_k closest chunks, best first. Each has a score and rank."""
    index, chunks = load_index(chunk_size)
    question_vector = get_model().encode([question], normalize_embeddings=True)
    question_vector = question_vector.astype("float32")
    scores, positions = index.search(question_vector, top_k)

    results = []
    for rank in range(top_k):
        position = int(positions[0][rank])
        if position < 0:
            continue
        chunk = dict(chunks[position])
        chunk["score"] = float(scores[0][rank])
        chunk["rank"] = rank + 1
        results.append(chunk)
    return results


def source_found(results, expected_doc, expected_section):
    """Return the rank (1, 2, ...) of the first result from the expected
    section, or 0 if the expected section is not in the results."""
    for r in results:
        if r["doc"] == expected_doc and r["section"] == expected_section:
            return r["rank"]
    return 0