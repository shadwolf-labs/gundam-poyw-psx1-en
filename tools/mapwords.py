"""English words in the letter picture (704,0) and the map window picture. patch(font, window) changes both files in place.
python -X utf8 tools/mapwords.py -> captures/mw.png"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'script')]
import glyphs, tinyfont
from mapwords_list import STRIP, WINDOWS, WORDS
SHEETS = {'FONT': 0x80D0, 'WINDOW': 0xFBDC}
WIN = 0x7B1C


class Pic:
    """4-bit picture of a TIM inside a file"""
    def __init__(s, d, a):
        s.d, q = d, a + 8 + struct.unpack_from('<I', d, a + 8)[0]
        s.w, s.h = struct.unpack_from('<2H', d, q + 8); s.p = q + 12
    def get(s, x, y): return s.d[s.p + y * s.w * 2 + x // 2] >> 4 * (x & 1) & 15
    def put(s, x, y, c):
        i = s.p + y * s.w * 2 + x // 2
        s.d[i] = s.d[i] & (0xF0 if not x & 1 else 0x0F) | c << 4 * (x & 1)


def word(p, x, y, w, h, t, fg, old, bg):
    """wipe the colours `old` in the box to bg, then write t in the middle"""
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if p.get(xx, yy) in old: p.put(xx, yy, bg)
    n = tinyfont.width(t)
    assert n <= w, (t, n, w)
    tinyfont.draw(lambda a, b: p.put(a, b, fg), x + (w - n) // 2, y + (h - 8) // 2, t)


def patch(font, window):
    T = glyphs.table()
    for d, a in ((font, SHEETS['FONT']), (window, SHEETS['WINDOW'])):
        p = Pic(d, a)
        for c in WORDS:                                      # first wipe all cells (some overlap), then write
            _, w, h, u, v = T[c][:5]
            for y in range(v, v + h):
                for x in range(u, u + w): p.put(x, y, 0)
        for y in range(196, 208):                            # tails of the old words between the cells
            for x in range(140, 216): p.put(x, y, 0)
        for c, (_, t) in WORDS.items():
            _, w, h, u, v = T[c][:5]
            if c == 37: w = 20                               # shares its last columns with code 38
            word(p, u, v, w, h, t, 1, (), 0)
    for p in (Pic(window, WIN), Pic(font, 0x10)):            # FONT.BIN holds the same picture
        for x, y, w, h, t, fg, old, bg in WINDOWS: word(p, x, y, w, h, t, fg, old, bg)



def strip(undata):
    p = Pic(undata, 0x1B50C)
    for i, t in enumerate(STRIP):
        x, y = i % 10 * 16, 92 + i // 10 * 12
        cs = [c for yy in range(y, y + 12) for xx in range(x, x + 16) if (c := p.get(xx, yy))]
        word(p, x, y, 16, 12, t, max(set(cs), key=cs.count), range(1, 16), 0)


if __name__ == '__main__':
    import paths
    from PIL import Image
    f, w = (bytearray(open(os.path.join(paths.DISCDIR, 'DATA', n), 'rb').read()) for n in ('FONT.BIN', 'WINDOW.BIN'))
    patch(f, w)
    im = Image.new('L', (520, 256))
    for i, a in enumerate((WIN, SHEETS['WINDOW'])):
        p = Pic(w, a)
        for y in range(256):
            for x in range(256): im.putpixel((x + 262 * i, y), 255 if p.get(x, y) == 1 and i else p.get(x, y) * 20)
    im.resize((1560, 768), Image.NEAREST).save(os.path.join(paths.ROOT, 'captures', 'mw.png'))
