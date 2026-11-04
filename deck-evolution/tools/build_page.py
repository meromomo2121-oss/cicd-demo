#!/usr/bin/env python3
"""Assemble the playable page from src/app.html and the verified dataset.

Writes:
  dist/artifact.html  page body for the claude.ai Artifact (no document skeleton)
  index.html          standalone page for any static host (open via a local server)

Usage: python3 build_page.py DATA_JSON
"""
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
data = Path(sys.argv[1]).read_text()
src = (root / "src" / "app.html").read_text()
css = (root / "src" / "styles.css").read_text()
js = (root / "src" / "app.js").read_text()
for token in ("__CSS__", "__JS__", "__GAME_DATA__"):
    assert token in src + js, token
page = src.replace("__CSS__", css).replace("__JS__", js.replace("__GAME_DATA__", data.replace("</", "<\\/")))
(root / "dist").mkdir(exist_ok=True)
(root / "dist" / "artifact.html").write_text(page)
(root / "data").mkdir(exist_ok=True)
(root / "data" / "game-data.json").write_text(data)
standalone = ('<!doctype html><html lang="en" dir="ltr"><head><meta charset="utf-8">'
              '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"></head><body>'
              + page + "</body></html>")
(root / "index.html").write_text(standalone)
print(f"page {len(page) / 1024:.0f} KB")
