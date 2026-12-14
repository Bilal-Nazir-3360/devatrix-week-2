# collect_docs.py
# Step 1: download 3 Git manual pages, split them into sections,
# save the sections and a source manifest (url, section names, date).
# Source: https://git-scm.com/docs  (Git documentation, GPL-2.0)

import json
import os
from datetime import date

import requests
from bs4 import BeautifulSoup

from config import SECTIONS_FILE, MANIFEST_FILE
from text_utils import clean_text, make_slug

pages = {
    "git-status": "https://git-scm.com/docs/git-status",
    "git-log": "https://git-scm.com/docs/git-log",
    "git-branch": "https://git-scm.com/docs/git-branch",
}

# Which sections to keep for each page.
# Empty {} means keep ALL sections (use this on the first run to look around).
# Later you can change it, for example:
#   KEEP = {"git-status": ["DESCRIPTION"], "git-log": ["DESCRIPTION"]}
KEEP = {}

today = date.today().isoformat()
all_sections = []
manifest = []

for doc_name in pages:
    url = pages[doc_name]
    print("Downloading", url)
    response = requests.get(url, headers={"User-Agent": "devatrix-week2-student"}, timeout=30)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    kept_names = []
    total_chars = 0

    for h2 in soup.find_all("h2"):
        heading = " ".join(h2.get_text().split()).upper()
        box = h2.find_parent("div", class_="sect1")
        if box is None:
            continue  # not a manual section (maybe a site menu)
        body = box.find("div", class_="sectionbody")
        if body is None:
            body = box
        text = clean_text(body.get_text("\n"))
        if len(text) < 30:
            continue
        if doc_name in KEEP and heading not in KEEP[doc_name]:
            continue

        anchor = h2.get("id")
        if anchor is None:
            anchor = "_" + make_slug(heading)

        section = {
            "doc": doc_name,
            "section": heading,
            "source_url": url + "#" + anchor,
            "text": text,
        }
        all_sections.append(section)
        kept_names.append(heading)
        total_chars = total_chars + len(text)
        print("   ", heading, "-", len(text), "characters")

    manifest.append({
        "doc": doc_name,
        "url": url,
        "retrieval_date": today,
        "sections": kept_names,
        "total_characters": total_chars,
    })

if len(all_sections) == 0:
    print("No sections found. The web page layout may have changed.")
else:
    os.makedirs("data", exist_ok=True)
    with open(SECTIONS_FILE, "w", encoding="utf-8") as f:
        for s in all_sections:
            f.write(json.dumps(s, ensure_ascii=False) + "\n")
    with open(MANIFEST_FILE, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print("Saved", len(all_sections), "sections to", SECTIONS_FILE)