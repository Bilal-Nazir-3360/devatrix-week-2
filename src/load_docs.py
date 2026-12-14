import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_docs():
    manifest = json.loads((DATA_DIR / "manifest.json").read_text(encoding="utf-8"))
    docs = []
    for item in manifest:
        text = (DATA_DIR / item["file"]).read_text(encoding="utf-8").strip()
        docs.append({**item, "text": text})
    return docs


if __name__ == "__main__":
    for doc in load_docs():
        print(doc["source_id"], len(doc["text"]), "characters")