"""Render all weights, fixed cells, digit sources and small-size address samples."""
from pathlib import Path
import sys
from PIL import Image, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from font_utils import STYLES
from proof_utils import ProofDraw

BG, FG, MUTED = '#f3f5f1', '#17231f', '#728177'


def font(family, style, size):
    directory = family.lower().replace(' ', '-')
    return ImageFont.truetype(str(ROOT.parent / directory / 'fonts' /
                                  f'{family.replace(" ", "")}-{style}.ttf'), size)


def main():
    (ROOT / 'proofs').mkdir(exist_ok=True)
    ui = lambda size: font('Hito Sans', 'Regular', size)
    im = Image.new('RGB', (1400, 140 + 180 * len(STYLES)), BG)
    draw = ProofDraw(im)
    draw.text((50, 35), 'Hito Address Mono / 0.202 / all nine weights', font=ui(32), fill=FG)
    for row, (weight, style) in enumerate(STYLES):
        y = 110 + row * 180
        draw.text((50, y), f'{style} / {weight}', font=ui(21), fill=MUTED)
        draw.text((50, y + 36), '0xAbCdEf0123456789 / hito.ai:443', font=font('Hito Address Mono', style, 38), fill=FG)
        draw.text((50, y + 92), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz',
                  font=font('Hito Address Mono', style, 30), fill=FG)
    im.save(ROOT / 'proofs/all-weights.png')

    im = Image.new('RGB', (1400, 1850), BG)
    draw = ProofDraw(im)
    draw.text((50, 30), 'Digit sources and the fixed-width grid', font=ui(32), fill=FG)
    for row, family in enumerate(['Hito Sans', 'Hito Mono', 'Hito Address Mono']):
        y = 100 + row * 170
        label = family + (' / tabular digits (tnum)' if family == 'Hito Sans' else '') + ' / Regular'
        draw.text((50, y), label, font=ui(22), fill=MUTED)
        draw.text((50, y + 35), '0123456789  Il1 O0Q', font=font(family, 'Regular', 64), fill=FG,
                  features=['tnum', '-pnum'] if family == 'Hito Sans' else [])
    y = 640
    draw.text((50, y), '600-unit cells / 48 px / Regular', font=ui(22), fill=MUTED)
    for row, text in enumerate(['0123456789ABCDEF', '0x1234abcdABCDEF', 'Il1O0Q2Z5S8B|[]']):
        yy = y + 40 + row * 66
        for col in range(len(text) + 1):
            x = round(50 + col * 48 * 0.6)
            draw.line((x, yy, x, yy + 58), fill='#c9d2c9')
        draw.text((50, yy), text, font=font('Hito Address Mono', 'Regular', 48), fill=FG)
    for row, style in enumerate(['Thin', 'Regular', 'Black']):
        yy = 930 + row * 290
        draw.text((50, yy), style + ' / reading sizes', font=ui(22), fill=MUTED)
        yy += 40
        for size in (12, 14, 16, 20, 28, 36):
            draw.text((50, yy), f'{size}px', font=ui(14), fill=MUTED)
            draw.text((120, yy), '0xAbCdEf0123456789 / Il1 O0Q / hito.ai:443',
                      font=font('Hito Address Mono', style, size), fill=FG)
            yy += size + 15
    im.save(ROOT / 'proofs/digits-and-grid.png')
    im = Image.new('RGB', (1400, 130 + 190 * len(STYLES)), BG)
    draw = ProofDraw(im)
    draw.text((50, 30), 'Half-width period, comma and narrow no-break space', font=ui(30), fill=FG)
    for row, (weight, style) in enumerate(STYLES):
        y = 110 + row * 190
        draw.text((50, y), f'{style} / {weight}', font=ui(21), fill=MUTED)
        draw.text((50, y + 34), '1\u202f234\u202f567.89   1\u202f234\u202f567,89',
                  font=font('Hito Address Mono', style, 38), fill=FG)
        draw.text((50, y + 95), '1 234 567.89',
                  font=font('Hito Address Mono', style, 38), fill=FG)
        draw.text((440, y + 105), 'Regular spaces (600 units); row above uses U+202F (300).',
                  font=ui(20), fill=MUTED)
    im.save(ROOT / 'proofs/number-separators.png')
    print('Rendered Address Mono weight, source, grid, number-separator and reading-size proofs.')


if __name__ == '__main__':
    main()
