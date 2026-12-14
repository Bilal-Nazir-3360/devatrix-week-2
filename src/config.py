# config.py - all settings in one place

# one embedding model for the whole project (small, runs on CPU)
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# the settings we compare in step 3
CHUNK_SIZES = [300, 600]
TOP_KS = [2, 4]
CHUNK_OVERLAP = 50

# FROZEN settings. Leave as None until the dev comparison is finished (step 4).
# Then fill them in ONCE and do not change them after the final test.
FINAL_CHUNK_SIZE = None
FINAL_TOP_K = None
SCORE_THRESHOLD = None

# file locations
SECTIONS_FILE = "data/sections.jsonl"
MANIFEST_FILE = "data/source_manifest.json"
INDEX_FOLDER = "index"