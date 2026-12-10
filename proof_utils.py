"""HarfBuzz/FreeType proof text, including on Pillow builds without libraqm."""
from functools import lru_cache
from pathlib import Path
import freetype
import uharfbuzz as hb
from PIL import Image, ImageDraw


@lru_cache(maxsize=256)
def fonts(path, size):
    shaper = hb.Font(hb.Face(Path(path).read_bytes()))
    shaper.scale = (round(size * 64), round(size * 64))
    rasterizer = freetype.Face(path)
    rasterizer.set_char_size(round(size * 64))
    return shaper, rasterizer


class ProofDraw:
    """The small ImageDraw subset used by this repository's proof scripts."""
    def __init__(self, image):
        self.image = image
        self.draw = ImageDraw.Draw(image)

    def line(self, *args, **kwargs):
        self.draw.line(*args, **kwargs)

    def text(self, xy, text, font, fill, features=None):
        shaper, face = fonts(str(font.path), font.size)
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        feature_map = {tag.lstrip('-'): not tag.startswith('-') for tag in features or []}
        hb.shape(shaper, buf, feature_map)
        x = round(xy[0] * 64)
        baseline = round((xy[1] + font.getmetrics()[0]) * 64)
        y = 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            px, dx = divmod(x + pos.x_offset, 64)
            py, dy = divmod(baseline - y - pos.y_offset, 64)
            face.set_transform(freetype.Matrix(65536, 0, 0, 65536), freetype.Vector(dx, -dy))
            face.load_glyph(info.codepoint, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
            slot = face.glyph
            bitmap = slot.bitmap
            if bitmap.width and bitmap.rows:
                data = bytes(bitmap.buffer)
                if bitmap.pitch != bitmap.width:
                    data = b''.join(data[row * bitmap.pitch:row * bitmap.pitch + bitmap.width]
                                    for row in range(bitmap.rows))
                mask = Image.frombytes('L', (bitmap.width, bitmap.rows), data)
                left, top = px + slot.bitmap_left, py - slot.bitmap_top
                self.image.paste(fill, (left, top, left + bitmap.width, top + bitmap.rows), mask)
            x += pos.x_advance
            y += pos.y_advance
