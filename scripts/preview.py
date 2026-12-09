#!/usr/bin/env python3
"""Render a build preview: source text plus one glyph from every dependency, with versions."""
from pathlib import Path
import re
import subprocess
import sys
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
import yaml

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "upstream" / "nerd-fonts"


def dependencies():
    text = (UPSTREAM / "src/glyphs/README.md").read_text()
    deps = []
    for line in text.splitlines():
        if not line.startswith("|") or "---" in line or "Icon set name" in line:
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) >= 3:
            deps.append((cells[0], cells[2]))
    return deps


SAMPLES = {
    "Codicons": ("codicons/codicon.ttf", 0xEA60),
    "Devicons": ("devicons/devicons.otf", 0xE601),
    "extraglyphs": ("extraglyphs.sfd", 0x276C),
    "Font Awesome": ("font-awesome/FontAwesome.otf", 0xF07C),
    "Font Awesome Extension": ("font-awesome-extension.ttf", 0xE200),
    "Font Logos": ("font-logos.ttf", 0xF300),
    "MaterialDesign": ("materialdesign/MaterialDesignIconsDesktop.ttf", 0xF001),
    "Octicons": ("octicons/octicons.otf", 0xF27C),
    "Seti and original": ("original-source.otf", 0xE5FF),
    "Pomicons": ("pomicons/Pomicons.otf", 0xE000),
    "Powerline Extra": ("powerline-extra/PowerlineExtraSymbols.otf", 0xE0B4),
    "Powerline Symbols": ("powerline-symbols/PowerlineSymbols.otf", 0xE0B0),
    "Power Symbols IEC": ("Unicode_IEC_symbol_font.otf", 0x23FB),
    "Weather Icons": ("weather-icons/weathericons-regular-webfont.ttf", 0xF000),
}


def main(source_name: str):
    config = yaml.safe_load((ROOT / "sources" / f"{source_name}.yaml").read_text())
    built = next((ROOT / ".build" / source_name / "out").glob("*16x32*.ttf"), None)
    if built is None:
        built = next((ROOT / ".build" / source_name / "out").glob("*.ttf"))
    font = ImageFont.truetype(str(built), 32)
    small = ImageFont.truetype(str(built), 20)
    rows = [
        (f"Source: {source_name} {config['version']}", "Spleen ABC abc 0123"),
        (f"Patcher: Nerd Fonts {subprocess.check_output(['git', 'describe', '--tags', '--always'], cwd=UPSTREAM, text=True).strip()}", chr(0xE0B0)),
    ]
    for name, version in dependencies():
        sample = SAMPLES.get(name)
        if sample:
            glyph = chr(sample[1])
        else:
            glyph = "?"
        rows.append((f"{name}: {version}", glyph))
    icon_source = config.get("icon_source", {})
    icon_label = f"Extra icons: {icon_source.get('repo', 'custom')} {icon_source.get('tag', '')}".rstrip()
    rows.append((icon_label, chr(0xE90E) + " " + chr(0xE90F) + " " + chr(0xE91D)))
    width = 1100
    image = Image.new("RGB", (width, 30 + len(rows) * 48), (20, 20, 20))
    draw = ImageDraw.Draw(image)
    for i, (label, sample) in enumerate(rows):
        y = 15 + i * 48
        draw.text((15, y), label, font=small, fill=(160, 170, 180))
        draw.text((650, y - 4), sample, font=font, fill=(235, 235, 235))
    out = ROOT / "dist" / source_name / f"{source_name}-preview.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "spleen")
