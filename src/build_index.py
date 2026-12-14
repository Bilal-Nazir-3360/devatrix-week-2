# build_index.py
# Step 2: split sections into chunks, turn chunks into vectors,
# and save a FAISS index for each chunk size (300 and 600 characters).

import json
import os

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from config import MODEL_NAME, CHUNK_SIZES, CHUNK_OVERLAP, SECTIONS_FILE, INDEX_FOLDER
from text_utils import split_text, make_slug

# read the sections saved by collect_docs.py
sections = []
with open(SECTIONS_FILE, encoding="utf-8") as f:
    for line in f:
        sections.append(json.loads(line))
print("Loaded", len(sections), "sections")

os.makedirs(INDEX_FOLDER, exist_ok=True)
model = SentenceTransformer(MODEL_NAME)

for size in CHUNK_SIZES:
    chunks = []
    for s in sections:
        pieces = split_text(s["text"], size, CHUNK_OVERLAP)
        number = 0
        for piece in pieces:
            chunk_id = s["doc"] + "-" + make_slug(s["section"]) + "-" + str(size) + "-" + str(number)
            chunks.append({
                "chunk_id": chunk_id,
                "doc": s["doc"],
                "section": s["section"],
                "source_url": s["source_url"],
                "text": piece,
            })
            number = number + 1

    # turn every chunk into a vector
    texts = [c["text"] for c in chunks]
    vectors = model.encode(texts, normalize_embeddings=True)
    vectors = np.array(vectors, dtype="float32")

    # put the vectors in a FAISS index (inner product = cosine, vectors have length 1)
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    faiss.write_index(index, INDEX_FOLDER + "/faiss_" + str(size) + ".index")
    with open(INDEX_FOLDER + "/chunks_" + str(size) + ".json", "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    average = sum(len(t) for t in texts) // len(texts)
    print("chunk size", size, "->", len(chunks), "chunks, average length", average)