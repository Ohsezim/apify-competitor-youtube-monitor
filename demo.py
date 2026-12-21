"""Offline demo: builds the report from SYNTHETIC sample data, no Apify account needed.
Usage: python demo.py [path/to/items.json]   (a dataset exported from Apify as JSON also works)"""
import json, sys
from pathlib import Path
from src.metrics import analyze
from src.report import render_html

src = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("tests/fixtures/sample_items.json")
items = json.loads(src.read_text())
rows, summaries = analyze(items, own_channel_urls=["Sample Neobank B"])
synthetic = src.name == "sample_items.json"
html = render_html(summaries, rows, {
    "subtitle": f"{len(summaries)} channels · {len(rows)} videos · source: {src.name}",
    "banner": "Synthetic sample data for demo purposes, not real channels." if synthetic else "",
})
Path("report.html").write_text(html)
print("wrote report.html")
