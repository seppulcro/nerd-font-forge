#!/usr/bin/env python3
"""Build a small icon TTF from monochrome SVGs for the Nerd Fonts patcher's --custom option.

The patcher, not this script, scales and positions these glyphs in the target font. Keeping that work in one
place prevents the Claude/Kimi icons from drifting away from the other icon sets.
"""
from pathlib import Path
from xml.etree import ElementTree as ET
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.svgLib.path import parse_path


def svg_paths(path: Path):
    root = ET.fromstring(path.read_text())
    for el in root.iter():
        if el.tag.rsplit("}", 1)[-1] != "path":
            continue
        fill = (el.get("fill") or "#000").lower()
        if fill in ("#fff", "#ffffff", "#1783ff"):
            continue
        if el.get("d"):
            yield el.get("d")


def svg_glyph(path: Path, upm: int = 1000):
    paths = list(svg_paths(path))
    if not paths:
        raise ValueError(f"No usable paths in {path}")
    bounds = BoundsPen(None)
    for d in paths:
        parse_path(d, bounds)
    xmin, ymin, xmax, ymax = bounds.bounds
    scale = min(upm / (xmax - xmin), upm / (ymax - ymin))
    pen = TTGlyphPen(None)
    quadratic = Cu2QuPen(pen, 1.0)
    for d in paths:
        parse_path(d, TransformPen(quadratic, (scale, 0, 0, -scale, -xmin * scale, -ymin * scale)))
    return pen.glyph()


def make_icon_font(icons, target: Path):
    """icons: iterable of (codepoint, glyph name, SVG path)."""
    upm = 1000
    order = [".notdef"] + [name for _, name, _ in icons]
    glyphs = {".notdef": TTGlyphPen(None).glyph()}
    metrics = {".notdef": (upm, 0)}
    cmap = {}
    for codepoint, name, svg in icons:
        glyphs[name] = svg_glyph(Path(svg), upm)
        metrics[name] = (upm, 0)
        cmap[codepoint] = name
    fb = FontBuilder(upm, isTTF=True)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=upm, descent=0)
    fb.setupNameTable({"familyName": "Forge Custom Icons", "styleName": "Regular", "psName": "ForgeCustomIcons-Regular"})
    fb.setupOS2(sTypoAscender=upm, sTypoDescender=0, usWinAscent=upm, usWinDescent=0)
    fb.setupPost()
    fb.save(target)


if __name__ == "__main__":
    import sys
    make_icon_font([(int(cp, 0), name, svg) for cp, name, svg in (arg.split("=", 2) for arg in sys.argv[2:])], Path(sys.argv[1]))
