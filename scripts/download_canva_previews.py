"""Download Canva-provided previews for visual review."""
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parents[1]
target = root / "docs/slide_assets/revision_2026-12-21"
manifest = json.loads((target / "preview_urls.json").read_text(encoding="utf-8"))
for name, url in manifest.items():
    if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise ValueError("Invalid preview filename")
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in {"media.canva.com", "export-download.canva.com"}:
        raise ValueError("Only Canva preview hosts are supported")
    output = target / f"{name}.png"
    with urllib.request.urlopen(url, timeout=40) as response:
        output.write_bytes(response.read())
    print(name, output.stat().st_size)
