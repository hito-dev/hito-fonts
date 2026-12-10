"""Build Address Mono with Sans digits and half-width numeric separators."""
from pathlib import Path
import hashlib
import json
import sys
import uharfbuzz as hb

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from font_utils import STYLES, metadata, export, package

FAMILY = 'Hito Address Mono'
CELL = 600
HALF_CELL = 300
DIGIT_MARGIN = 20
COPYRIGHT = (
    'Copyright 2024 The Geist Project Authors (https://github.com/vercel/geist-font). '
    'Copyright 2016 The Inter Project Authors (https://github.com/rsms/inter). '
    '2026 GroundState and Hito modifications.'
)


def outline(source, name, transform=(1, 0, 0, 1, 0, 0)):
    recording = DecomposingRecordingPen(source.getGlyphSet())
    source.getGlyphSet()[name].draw(recording)
    pen = TTGlyphPen(None)
    recording.replay(TransformPen(pen, transform))
    return pen.glyph()


def build():
    reports = []
    for weight, style in STYLES:
        mono_path = ROOT.parent / f'hito-mono/fonts/HitoMono-{style}.ttf'
        sans_path = ROOT.parent / f'hito-sans/fonts/HitoSans-{style}.ttf'
        mono, sans = TTFont(mono_path), TTFont(sans_path)
        mc = mono.getBestCmap()
        # Bake the source's actual tnum substitutions into the default digits.
        shaper = hb.Font(hb.Face(sans_path.read_bytes()))
        buf = hb.Buffer()
        buf.add_str('0123456789')
        buf.guess_segment_properties()
        hb.shape(shaper, buf, {'tnum': True, 'pnum': False, 'kern': False})
        if len(buf.glyph_infos) != 10 or any(not g.codepoint for g in buf.glyph_infos):
            raise ValueError(f'Cannot resolve Hito Sans tabular digits for {style}')
        order = sans.getGlyphOrder()
        digit_names = {char: order[g.codepoint] for char, g in zip('0123456789', buf.glyph_infos)}
        # Match the cap height and baseline. Use one horizontal scale for the
        # whole digit set; at heavy weights, fit the widest digit into the cell.
        sy = mono['OS/2'].sCapHeight / sans['OS/2'].sCapHeight
        bounds = {}
        for char in '0123456789':
            pen = BoundsPen(sans.getGlyphSet())
            sans.getGlyphSet()[digit_names[char]].draw(pen)
            bounds[char] = pen.bounds
        sx = min(sy, (CELL - 2 * DIGIT_MARGIN) / max(b[2] - b[0] for b in bounds.values()))
        cmap = {cp: mc[cp] for cp in range(32, 127)}
        cmap[0x202F] = 'uni202F'
        order = ['.notdef'] + list(cmap.values())
        glyphs = {'.notdef': outline(mono, '.notdef')}
        transforms = {}
        for cp, name in cmap.items():
            char = chr(cp)
            if char in bounds:
                x0, _, x1, _ = bounds[char]
                dx = CELL / 2 - (x0 + x1) * sx / 2
                transform = (sx, 0, 0, sy, dx, 0)
                glyphs[name] = outline(sans, digit_names[char], transform)
                transforms[char] = list(transform)
            elif char in '.,':
                glyphs[name] = outline(mono, name, (1, 0, 0, 1, -HALF_CELL / 2, 0))
            elif cp == 0x202F:
                glyphs[name] = outline(mono, mc[32])
            else:
                glyphs[name] = outline(mono, name)
        metrics = {}
        for name, glyph in glyphs.items():
            glyph.recalcBounds(glyphs)
            advance = HALF_CELL if name in (mc[46], mc[44], 'uni202F') else CELL
            metrics[name] = (advance, getattr(glyph, 'xMin', 0))
        fb = FontBuilder(1000, isTTF=True)
        fb.setupGlyphOrder(order)
        fb.setupCharacterMap(cmap)
        fb.setupGlyf(glyphs)
        fb.setupHorizontalMetrics(metrics)
        fb.setupHorizontalHeader(ascent=mono['hhea'].ascent, descent=mono['hhea'].descent,
                                 lineGap=mono['hhea'].lineGap)
        fb.setupNameTable({
            'familyName': FAMILY, 'styleName': style,
            'copyright': COPYRIGHT,
            'licenseDescription': 'Licensed under the SIL Open Font License, Version 1.1.',
            'licenseInfoURL': 'https://openfontlicense.org',
        })
        os2 = mono['OS/2']
        fb.setupOS2(
            version=4,
            sTypoAscender=os2.sTypoAscender, sTypoDescender=os2.sTypoDescender,
            sTypoLineGap=os2.sTypoLineGap, usWinAscent=os2.usWinAscent,
            usWinDescent=os2.usWinDescent, sxHeight=os2.sxHeight,
            sCapHeight=os2.sCapHeight, usWeightClass=weight, fsType=0,
            fsSelection=os2.fsSelection,
        )
        fb.font['OS/2'].panose.bFamilyType = 2
        # Half-width separators make this a mixed-pitch font.
        fb.font['OS/2'].panose.bProportion = 0
        fb.setupPost(isFixedPitch=0)
        font = fb.font
        font['head'].created = mono['head'].created
        font['head'].modified = max(mono['head'].modified, sans['head'].modified)
        metadata(font, FAMILY, style, weight,
                 'Printable ASCII plus U+202F narrow no-break space. Hito Mono letters and '
                 'Hito Sans tabular (tnum) digits in 600-unit cells; period, comma and U+202F use 300 units. '
                 '1000 units/em. SIL OFL 1.1.', version='0.202')
        export(font, ROOT, FAMILY, style)
        reports.append({
            'family': FAMILY, 'style': style, 'weight': weight,
            'sources': {
                str(p.relative_to(ROOT.parent)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (mono_path, sans_path)
            },
            'unicode_ranges': ['U+0020-007E', 'U+202F'], 'encoded_characters': 96,
            'text_cell_units': CELL, 'upm': 1000,
            'half_width_characters': ['U+002C', 'U+002E', 'U+202F'],
            'separator_advance_units': HALF_CELL,
            'punctuation_translation_units': -HALF_CELL / 2,
            'letters_punctuation_space': 'Hito Mono', 'digits': 'Hito Sans',
            'digit_source_feature': 'tnum', 'digit_source_glyphs': digit_names,
            'digit_transforms': transforms, 'minimum_digit_sidebearing': DIGIT_MARGIN,
            'layout': 'No kerning, substitutions or ligatures; 600-unit cells with 300-unit numeric separators.',
        })
    (ROOT / 'design-changes.json').write_text(json.dumps(reports, indent=2) + '\n')
    package(ROOT, FAMILY, 'hito-address-mono.css', mono=True, unicode_range='U+0020-007E, U+202F')
    print('Built', len(reports), FAMILY, 'faces in TTF, WOFF and WOFF2.')


if __name__ == '__main__':
    build()
