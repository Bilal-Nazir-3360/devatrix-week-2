import os
import numpy as np
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from google import genai

load_dotenv()

paragraphs = [
    {
        "id": "para-1",
        "text": "git status shows which files are changed, which are staged for the next commit, and which files git is not tracking yet.",
    },
    {
        "id": "para-2",
        "text": "git log shows the commit history of a repository, starting from the newest commit. Each entry has the commit id, author, date and message.",
    },
    {
        "id": "para-3",
        "text": "git branch lists, creates or deletes branches. A branch lets you work on a new feature without touching the main code.",
    },
]

MIN_SCORE = 0.3

embed_model = SentenceTransformer("all-MiniLM-L6-v2")
vectors = embed_model.encode([p["text"] for p in paragraphs], normalize_embeddings=True)


def get_top_k(question, k=2):
    q_vector = embed_model.encode([question], normalize_embeddings=True)[0]
    scores = vectors @ q_vector
    best = np.argsort(scores)[::-1][:k]
    return [(paragraphs[i], float(scores[i])) for i in best]


question = input("Ask a question: ")
results = get_top_k(question)

print("\nRetrieved passages:")
for para, score in results:
    print(f"[{para['id']}] score={score:.3f}")
    print(para["text"])
    print()

if results[0][1] < MIN_SCORE:
    print("Answer:")
    print("Not enough information")
    raise SystemExit

context = ""
for para, score in results:
    context += f"[{para['id']}] {para['text']}\n"

prompt = f"""Answer the question using only the context below.
If the answer is not in the context, say: Not enough information.
Write the source id like [para-1] after your answer.

Context:
{context}
Question: {question}"""

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("GEMINI_API_KEY not found in .env")
    raise SystemExit

client = genai.Client(api_key=api_key)
model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

try:
    response = client.models.generate_content(model=model_name, contents=prompt)
    print("Answer:")
    print(response.text)
except Exception as e:
    print("Model call failed:", e)