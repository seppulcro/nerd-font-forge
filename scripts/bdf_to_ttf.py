#!/usr/bin/env python3
"""Convert a BDF bitmap font to an outline TTF, one square contour per set pixel.

FontForge can fail to trace bitmap-only BDFs. This keeps the BDF metrics and encoding and produces an
outline font suitable for the Nerd Fonts patcher.
"""
from pathlib import Path
import re
import sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen


def parse_bdf(path: Path):
    text = path.read_text()
    em = int(re.search(r"^FONTBOUNDINGBOX\s+\d+\s+\d+\s+\d+\s+(-?\d+)", text, re.M).group(1))
    if em <= 0:
        em = 1000
    ascent = int(re.search(r"^FONT_ASCENT\s+(\d+)", text, re.M).group(1))
    descent = int(re.search(r"^FONT_DESCENT\s+(\d+)", text, re.M).group(1))
    glyphs = []
    for block in text.split("STARTCHAR ")[1:]:
        name = block.splitlines()[0].strip()
        encoding = int(re.search(r"^ENCODING\s+(\d+)", block, re.M).group(1))
        dwidth = int(re.search(r"^DWIDTH\s+(\d+)", block, re.M).group(1))
        w, h, xoff, yoff = map(int, re.search(r"^BBX\s+(\d+)\s+(\d+)\s+(-?\d+)\s+(-?\d+)", block, re.M).groups())
        bitmap = re.search(r"^BITMAP\s*\n(.*?)^ENDCHAR", block, re.M | re.S).group(1).split()
        glyphs.append((name, encoding, dwidth, w, h, xoff, yoff, bitmap))
    return em, ascent, descent, glyphs


def convert(source: Path, target: Path):
    em, ascent, descent, glyphs = parse_bdf(source)
    units_per_em = em
    scale = units_per_em / (ascent + descent)
    glyph_order = [".notdef"] + [f"uni{cp:04X}" for _, cp, *_ in glyphs]
    cmap = {}
    metrics = {}
    out = {}
    for name, cp, dwidth, w, h, xoff, yoff, bitmap in glyphs:
        glyph_name = f"uni{cp:04X}"
        cmap[cp] = glyph_name
        metrics[glyph_name] = (round(dwidth * scale), round(xoff * scale))
        pen = TTGlyphPen(None)
        for row, hexline in enumerate(bitmap):
            bits = bin(int(hexline, 16))[2:].zfill(len(hexline) * 4)[:w]
            for col, bit in enumerate(bits):
                if bit != "1":
                    continue
                x0 = round((xoff + col) * scale)
                x1 = round((xoff + col + 1) * scale)
                y0 = round((yoff + h - row - 1) * scale)
                y1 = round((yoff + h - row) * scale)
                pen.moveTo((x0, y0))
                pen.lineTo((x1, y0))
                pen.lineTo((x1, y1))
                pen.lineTo((x0, y1))
                pen.closePath()
        out[glyph_name] = pen.glyph()
    pen = TTGlyphPen(None)
    out[".notdef"] = pen.glyph()
    metrics[".notdef"] = (round(units_per_em / 2), 0)
    fb = FontBuilder(units_per_em, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(out)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=round(ascent * scale), descent=-round(descent * scale))
    fb.setupNameTable({"familyName": "Spleen 5x8", "styleName": "Regular", "uniqueFontIdentifier": "Spleen5x8-Regular", "fullName": "Spleen 5x8 Regular", "psName": "Spleen5x8-Regular"})
    fb.setupOS2(sTypoAscender=round(ascent * scale), sTypoDescender=-round(descent * scale), usWinAscent=round(ascent * scale), usWinDescent=round(descent * scale))
    fb.setupPost()
    fb.save(target)


if __name__ == "__main__":
    convert(Path(sys.argv[1]), Path(sys.argv[2]))
