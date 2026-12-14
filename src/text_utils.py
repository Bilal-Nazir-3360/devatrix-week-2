# text_utils.py - small helper functions for cleaning and splitting text

import re


def clean_text(text):
    """Remove extra spaces and empty lines."""
    lines = []
    for line in text.split("\n"):
        line = " ".join(line.split())
        if line != "":
            lines.append(line)
    return "\n".join(lines)


def make_slug(heading):
    """DESCRIPTION -> description, 'SEE ALSO' -> see-also"""
    slug = re.sub(r"[^a-z0-9]+", "-", heading.lower())
    return slug.strip("-")


def split_text(text, size, overlap):
    """Cut text into pieces of about `size` characters.
    Each piece starts `overlap` characters before the previous one ended."""
    pieces = []
    start = 0
    while start < len(text):
        end = start + size
        if end < len(text):
            # try to cut at a space or new line, so no word is cut in half
            cut = max(text.rfind(" ", start, end), text.rfind("\n", start, end))
            if cut > start + size // 2:
                end = cut
        piece = text[start:end].strip()
        if piece != "":
            pieces.append(piece)
        if end >= len(text):
            break
        start = end - overlap
    return pieces