"""Hitchin.AI logo and HAI icon artwork, in Recoleta, as outlined SVG (no font is shipped).

Settings measured from the published Hitchin.Cloud logo:
  "Hitchin"  Recoleta Bold, tracking -12 units per letter
  ".Cloud"   Recoleta Regular, tracking -6; its dot starts 65 units after the n
  (stem thickness of the suffix matches Regular, not Light)
The icons (HC, HIT) use a Bold first letter and Regular brand letters.

Usage: python3 build/logo.py /path/to/Recoleta-Bold.otf /path/to/Recoleta-Regular.otf OUTDIR
"""
import sys, os
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

BOLD, LIGHT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DARK, TEAL = '#4A4847', '#5CC6B8'
ICON_DARK, ICON_LIGHT = '#595755', '#F2F2EE'   # sampled from the HC / HIT icons

fonts = {p: hb.Font(hb.Face(open(p, 'rb').read())) for p in (BOLD, LIGHT)}

def shape(path, text, track=0.0):
    font = fonts[path]
    b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(font, b)
    return font, list(zip(b.glyph_infos, b.glyph_positions)), track

def lay(runs):
    """runs: [(font, glyphs, track, colour, gap_before_ink)] -> paths + ink bounds"""
    x = 0.0; paths = []; ink = [1e9, 1e9, -1e9, -1e9]
    for font, glyphs, track, colour, gap in runs:
        if gap is not None:                      # place this run's first ink `gap` units after previous ink
            bp = BoundsPen(None); font.draw_glyph_with_pen(glyphs[0][0].codepoint, bp)
            x = ink[2] + gap - bp.bounds[0]
        d = []
        for info, pos in glyphs:
            t = (1, 0, 0, -1, x + pos.x_offset, -pos.y_offset)
            pen = SVGPathPen(None); font.draw_glyph_with_pen(info.codepoint, TransformPen(pen, t)); d.append(pen.getCommands())
            bp = BoundsPen(None); font.draw_glyph_with_pen(info.codepoint, TransformPen(bp, t))
            if bp.bounds:
                a, b_, c, e = bp.bounds
                ink = [min(ink[0], a), min(ink[1], b_), max(ink[2], c), max(ink[3], e)]
            x += pos.x_advance + track
        paths.append((colour, ' '.join(d)))
    return paths, ink

def wordmark(brand, colour, ratio=1087 / 136):
    f1, g1, t1 = shape(BOLD, 'Hitchin', -12)
    f2, g2, t2 = shape(LIGHT, '.' + brand, -6)
    paths, ink = lay([(f1, g1, t1, DARK, None), (f2, g2, t2, colour, 65)])
    # Canvas: Hitchin's height, left-aligned, same proportions as the other brand logos
    h = ink[3] - ink[1]
    w = h * ratio if ratio else ink[2] - ink[0]
    body = ''.join(f'<path fill="{c}" d="{d}"/>' for c, d in paths)
    W = 1088; H = round(W * h / w)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{ink[0]:.1f} {ink[1]:.1f} {w:.1f} {h:.1f}" '
            f'width="{W}" height="{H}" role="img" aria-label="Hitchin {brand}">{body}</svg>')

def icon(size, cap_frac):
    f1, g1, _ = shape(BOLD, 'H')
    f2, g2, _ = shape(LIGHT, 'AI')
    capH = 750.0                                  # approx cap height in font units, refined below
    paths, ink = lay([(f1, g1, 0, ICON_DARK, None), (f2, g2, 0, ICON_LIGHT, 0)])
    capH = ink[3] - ink[1]
    gap = 0.135 * capH                            # H to C gap in the HC share image
    paths, ink = lay([(f1, g1, 0, ICON_DARK, None), (f2, g2, 0, ICON_LIGHT, gap)])
    s = size * cap_frac / (ink[3] - ink[1])
    s = min(s, size * 0.9 / (ink[2] - ink[0]))   # keep at least 5% clear each side
    tx = size / 2 - (ink[0] + ink[2]) / 2 * s
    ty = size / 2 - (ink[1] + ink[3]) / 2 * s
    body = ''.join(f'<path fill="{c}" d="{d}"/>' for c, d in paths)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">'
            f'<rect width="{size}" height="{size}" fill="{TEAL}"/>'
            f'<g transform="translate({tx:.2f} {ty:.2f}) scale({s:.5f})">{body}</g></svg>')

os.makedirs(OUT, exist_ok=True)
open(f'{OUT}/logo.svg', 'w').write(wordmark('AI', TEAL))
open(f'{OUT}/logo-cloud-check.svg', 'w').write(wordmark('Cloud', '#FFC755'))
open(f'{OUT}/icon.svg', 'w').write(icon(1200, 90 / 228))        # cap height as in the HC/HIT home-screen icons
open(f'{OUT}/share.svg', 'w').write(icon(1200, 355 / 1200))     # cap height as in the HC share image
print('ok')
