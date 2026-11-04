#!/usr/bin/env python3
"""Download and cache cropped card artwork for every card in the dataset.

Following YGOPRODeck's guidance, images are downloaded once and served locally
instead of being hotlinked. Each image is resized to 300px wide JPEG.

Usage: python3 fetch_images.py DATA_JSON OUT_DIR
"""
import io
import json
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image

data = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
todo = [c for c in data["cards"] if c.get("img") and not (out / f"{c['id']}.jpg").exists()]
print(f"{len(todo)} images to fetch")
for i, c in enumerate(todo):
    url = f"https://images.ygoprodeck.com/images/cards_cropped/{c['id']}.jpg"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "DeckEvolutionFanProject/1.0"})
            raw = urllib.request.urlopen(req, timeout=30).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            w, h = im.size
            if w > 300:
                im = im.resize((300, round(h * 300 / w)), Image.LANCZOS)
            im.save(out / f"{c['id']}.jpg", "JPEG", quality=76, optimize=True, progressive=True)
            break
        except Exception as e:  # retry transient network errors
            print("retry", c["n"], e)
            time.sleep(2 * (attempt + 1))
    else:
        print("FAILED", c["n"], file=sys.stderr)
    time.sleep(0.08)  # stay well under the API rate limit
    if i % 50 == 0:
        print(i, c["n"])
print("done")
