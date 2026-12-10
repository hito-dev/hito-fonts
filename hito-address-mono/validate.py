"""Check coverage, source outlines, metadata, exports and every ASCII pair."""
from io import BytesIO
from itertools import product
from pathlib import Path
import hashlib
import json
import sys

import uharfbuzz as hb
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from font_utils import STYLES, check_metadata

FAMILY = 'Hito Address Mono'


def recording(font, name, transform=None):
    pen = DecomposingRecordingPen(font.getGlyphSet())
    font.getGlyphSet()[name].draw(pen)
    if transform is None:
        return pen.value
    transformed = DecomposingRecordingPen(font.getGlyphSet())
    pen.replay(TransformPen(transformed, transform))
    return transformed.value


def equivalent(a, b):
    if len(a) != len(b):
        return False
    for (op_a, pts_a), (op_b, pts_b) in zip(a, b):
        if op_a != op_b or len(pts_a) != len(pts_b):
            return False
        for pa, pb in zip(pts_a, pts_b):
            if pa is None or pb is None:
                if pa != pb:
                    return False
            elif any(abs(x - y) > 0.51 for x, y in zip(pa, pb)):
                return False
    return True


def main():
    results, failures = [], []
    changes = json.loads((ROOT / 'design-changes.json').read_text())
    assert [(c['weight'], c['style']) for c in changes] == STYLES
    chars = ''.join(chr(cp) for cp in range(32, 127))
    for change in changes:
        style, weight = change['style'], change['weight']
        stem = 'HitoAddressMono-' + style

        def check(ok, kind, detail=None):
            if not ok:
                failures.append({'font': stem, 'check': kind, 'detail': detail})

        for relative, expected in change['sources'].items():
            check(hashlib.sha256((ROOT.parent / relative).read_bytes()).hexdigest() == expected,
                  'source_hash', relative)
        mono = TTFont(ROOT.parent / f'hito-mono/fonts/HitoMono-{style}.ttf')
        sans = TTFont(ROOT.parent / f'hito-sans/fonts/HitoSans-{style}.ttf')
        mc, sc = mono.getBestCmap(), sans.getBestCmap()
        new = TTFont(ROOT / f'fonts/{stem}.ttf')
        cm = new.getBestCmap()
        check(set(cm) == set(range(32, 127)), 'exact_ascii_coverage')
        check(len(new.getGlyphOrder()) == 96, 'no_extra_glyphs')
        check(all(not new['glyf'][n].isComposite() for n in new.getGlyphOrder()), 'self_contained_outlines')
        for char in chars:
            cp = ord(char)
            if char.isdigit():
                transform = change['digit_transforms'][char]
                sx, xy, yx, sy, dx, dy = transform
                check(sy == mono['OS/2'].sCapHeight / sans['OS/2'].sCapHeight,
                      'digit_cap_height', char)
                check(0 < sx <= sy and xy == yx == dy == 0, 'digit_transform', char)
                check(equivalent(recording(new, cm[cp]), recording(sans, sc[cp], transform)),
                      'sans_digit_outline', char)
                g = new['glyf'][cm[cp]]
                check(abs(g.xMin + g.xMax - 600) <= 1, 'centered_digit', char)
                check(g.xMin >= 20 and g.xMax <= 580, 'digit_sidebearings', char)
                check(recording(new, cm[cp]) != recording(mono, mc[cp]), 'digit_replaced', char)
            else:
                check(recording(new, cm[cp]) == recording(mono, mc[cp]), 'mono_outline_preserved', char)
        pair_count = 0
        for ext in ('ttf', 'woff', 'woff2'):
            font = TTFont(ROOT / f'fonts/{stem}.{ext}')
            for error in check_metadata(font, FAMILY, style, weight):
                check(False, error, ext)
            check(font.getBestCmap() == cm, 'format_cmap', ext)
            check(font['post'].isFixedPitch == 1, 'fixed_pitch', ext)
            check(all(advance == 600 for advance, lsb in font['hmtx'].metrics.values()), 'all_advances', ext)
            check(not any(tag in font for tag in ('GSUB', 'GPOS', 'kern')), 'no_layout_overrides', ext)
            check(font['head'].unitsPerEm == 1000, 'units_per_em', ext)
            check('Geist' in font['name'].getDebugName(0) and 'Inter' in font['name'].getDebugName(0),
                  'both_attributions', ext)
            for cp, name in cm.items():
                check(recording(font, name) == recording(new, name), 'format_outline', [ext, cp])
                g = font['glyf'][name]
                if hasattr(g, 'xMin'):
                    check(0 <= g.xMin <= g.xMax <= 600, 'cell_bounds', [ext, chr(cp)])
                    check(-font['OS/2'].usWinDescent <= g.yMin <= g.yMax <= font['OS/2'].usWinAscent,
                          'vertical_bounds', [ext, chr(cp)])
            # HarfBuzz takes sfnt bytes; decompress web exports before shaping.
            font.flavor = None
            buffer = BytesIO()
            font.save(buffer)
            shaper = hb.Font(hb.Face(buffer.getvalue()))
            shaper.scale = (1000, 1000)
            for a, b in product(chars, repeat=2):
                buf = hb.Buffer()
                buf.add_str(a + b)
                buf.guess_segment_properties()
                hb.shape(shaper, buf, {'kern': True, 'liga': True, 'calt': True, 'tnum': True})
                check(len(buf.glyph_infos) == 2 and all(g.codepoint for g in buf.glyph_infos)
                      and all((p.x_advance, p.y_advance, p.x_offset, p.y_offset) == (600, 0, 0, 0)
                              for p in buf.glyph_positions), 'ascii_pair_grid', [ext, a + b])
                pair_count += 1
        results.append({
            'font': stem, 'weight': weight, 'encoded_characters': len(cm),
            'glyph_count': len(new.getGlyphOrder()), 'text_advance_units': 600,
            'mono_characters_verified': 85, 'sans_digits_verified': 10,
            'ascii_pair_grid_checks': pair_count, 'formats_reloaded': ['TTF', 'WOFF', 'WOFF2'],
        })
    report = {'family': FAMILY, 'version': '0.2', 'results': results, 'failures': failures,
              'limitations': ['Printable ASCII only.', 'No native macOS/Windows installation tests.',
                              'Unhinted static upright fonts.']}
    (ROOT / 'validation.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps({'faces': len(results), 'failures': failures,
                      'ascii_pair_checks': sum(r['ascii_pair_grid_checks'] for r in results)}))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
