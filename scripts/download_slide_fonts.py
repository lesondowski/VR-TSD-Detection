"""Fetch the two open-source font families used by the current Canva deck."""
from pathlib import Path
from urllib.request import urlopen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

root = Path(__file__).resolve().parents[1] / "docs/slide_assets/revision_2026-12-21/fonts"
root.mkdir(parents=True, exist_ok=True)
files = {
    "Anton-Regular.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/anton/Anton-Regular.ttf",
    "Montserrat-variable.ttf": "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf",
    "Anton-OFL.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/anton/OFL.txt",
    "Montserrat-OFL.txt": "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/OFL.txt",
}
for filename, url in files.items():
    destination = root / filename
    if not destination.exists():
        with urlopen(url, timeout=40) as stream:
            destination.write_bytes(stream.read())
    print(filename, destination.stat().st_size)
for weight, name in [(400, "Montserrat-Regular.ttf"), (700, "Montserrat-Bold.ttf")]:
    font = instantiateVariableFont(TTFont(root / "Montserrat-variable.ttf"), {"wght": weight}, inplace=False)
    style = "Regular" if weight == 400 else "Bold"
    names = {1: "Montserrat", 2: style, 4: f"Montserrat {style}", 6: f"Montserrat-{style}", 16: "Montserrat", 17: style}
    for name_id, value in names.items():
        for platform, encoding, language in [(3, 1, 0x409), (1, 0, 0)]:
            font["name"].setName(value, name_id, platform, encoding, language)
    font.save(root / name)
