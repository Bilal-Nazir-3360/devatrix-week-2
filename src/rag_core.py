import numpy as np
from sentence_transformers import SentenceTransformer
from load_docs import load_docs

embed_model = SentenceTransformer("all-MiniLM-L6-v2")


def split_text(text, size, overlap=50):
    chunks = []
    start = 0
    while start < len(text):
        chunks.append(text[start:start + size])
        if start + size >= len(text):
            break
        start += size - overlap
    return chunks


def build_index(size):
    chunks = []
    for doc in load_docs():
        pieces = split_text(doc["text"], size)
        for n, piece in enumerate(pieces, start=1):
            chunks.append({
                "chunk_id": f"{doc['source_id']}#{n}",
                "source_id": doc["source_id"],
                "url": doc["url"],
                "section": doc["section"],
                "text": piece,
            })
    vectors = embed_model.encode([c["text"] for c in chunks], normalize_embeddings=True)
    return chunks, vectors


def retrieve(question, chunks, vectors, k):
    q_vector = embed_model.encode([question], normalize_embeddings=True)[0]
    scores = vectors @ q_vector
    best = np.argsort(scores)[::-1][:k]
    return [(chunks[i], float(scores[i])) for i in best]


if __name__ == "__main__":
    for size in [300, 600]:
        chunks, vectors = build_index(size)
        print(f"chunk size {size}: {len(chunks)} chunks")
        for chunk, score in retrieve("How do I see commit history?", chunks, vectors, 2):
            print(" ", chunk["chunk_id"], round(score, 3))