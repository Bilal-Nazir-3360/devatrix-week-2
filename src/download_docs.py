import json
from datetime import date
from pathlib import Path

import requests
from bs4 import BeautifulSoup

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(exist_ok=True)

pages = ["git-status", "git-log", "git-branch"]
MAX_CHARS = 1600
manifest = []

for name in pages:
    url = f"https://git-scm.com/docs/{name}"
    response = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    response.encoding = "utf-8"
    html = response.text
    soup = BeautifulSoup(html, "html.parser")

    lines = []
    for title in ["description", "options"]:
        heading = None
        for h in soup.find_all("h2"):
            if h.get_text(strip=True).lower() == title:
                heading = h
                break
        if heading is None:
            continue
        for p in heading.parent.find_all("p"):
            line = " ".join(p.get_text().split())
            if line:
                lines.append(line)

    if not lines:
        print(name, "- nothing found, copy it by hand")
        continue

    text = ""
    for line in lines:
        if len(text) + len(line) > MAX_CHARS:
            break
        text += line + "\n\n"
    text = text.strip()

    if not text:
        text = lines[0][:MAX_CHARS]

    (DATA_DIR / f"{name}.txt").write_text(text, encoding="utf-8")

    manifest.append({
        "source_id": name,
        "url": url,
        "section": "DESCRIPTION and OPTIONS (excerpt)",
        "retrieved": str(date.today()),
        "file": f"{name}.txt",
    })
    print(name, len(text), "chars")

(DATA_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print("manifest.json written")