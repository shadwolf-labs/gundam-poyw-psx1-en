"""Title / option menu words (BIN/TITDATA.BIN 0x29458) and the credit line in the logo picture (0x2F4B8).
python -X utf8 tools/titlepics.py -> captures/title.png"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'script')]
import engtext, paths
from mapwords import Pic
# bold capitals, 11 rows, strokes 2 wide
G = {
    'A': '.#####. ####### ##...## ##...## ##...## ####### ####### ##...## ##...## ##...## ##...##',
    'B': '######. ####### ##...## ##...## ######. ######. ##...## ##...## ##...## ####### ######.',
    'C': '.###### ####### ##..... ##..... ##..... ##..... ##..... ##..... ##..... ####### .######',
    'D': '######. ####### ##...## ##...## ##...## ##...## ##...## ##...## ##...## ####### ######.',
    'E': '####### ####### ##..... ##..... ######. ######. ##..... ##..... ##..... ####### #######',
    'G': '.###### ####### ##..... ##..... ##..... ##.#### ##.#### ##...## ##...## ####### .######',
    'I': '## ## ## ## ## ## ## ## ## ## ##',
    'L': '##..... ##..... ##..... ##..... ##..... ##..... ##..... ##..... ##..... ####### #######',
    'M': '##.....## ###...### ####.#### ######### ##.###.## ##..#..## ##.....## ##.....## ##.....## ##.....## ##.....##',
    'N': '##...## ###..## ###..## ####.## ####.## ##.#### ##.#### ##..### ##..### ##...## ##...##',
    'O': '.#####. ####### ##...## ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.',
    'P': '######. ####### ##...## ##...## ##...## ####### ######. ##..... ##..... ##..... ##.....',
    'R': '######. ####### ##...## ##...## ##...## ####### ######. ##.##.. ##..##. ##...## ##...##',
    'S': '.###### ####### ##..... ##..... ######. .###### .....## .....## .....## ####### ######.',
    'T': '######## ######## ...##... ...##... ...##... ...##... ...##... ...##... ...##... ...##... ...##...',
    'U': '##...## ##...## ##...## ##...## ##...## ##...## ##...## ##...## ##...## ####### .#####.',
    'V': '##...## ##...## ##...## ##...## ##...## ##...## ##...## .##.##. .##.##. ..###.. ..###..',
    'W': '##.....## ##.....## ##.....## ##.....## ##.....## ##..#..## ##.###.## ######### ####.#### ###...### ##.....##',
    'Y': '##....## ##....## .##..##. .##..##. ..####.. ...##... ...##... ...##... ...##... ...##... ...##...',
    ' ': '.... .... .... .... .... .... .... .... .... .... ....',
}
G = {k: v.split() for k, v in G.items()}
# row (16 pixels each), first and last pixel of the old word, English, letters apart, position (c middle, l left)
WORDS = [(0, 40, 189, 'SOTSU AGENCY', 2, 'l'), (2, 10, 91, 'SUNRISE', 2, 'l'), (2, 97, 182, 'CONTINUE', 1, 'c'), (2, 184, 248, 'SOUND', 1, 'l'),
         (4, 0, 79, 'OPTION', 1, 'c'), (4, 80, 198, 'GRID LINES', 1, 'l'), (4, 200, 255, 'START', 1, 'c'), (6, 0, 70, 'VOLUME', 1, 'l'),
         (6, 72, 132, 'SYSTEM', 1, 'l'), (6, 134, 168, 'DEMO', 1, 'l'), (8, 0, 56, 'BATTLE', 1, 'l'), (8, 162, 238, 'NEW GAME', 1, 'c'),
         (9, 0, 119, 'PARALLEL MODE', 1, 'c'), (9, 120, 255, 'COMPLETE MODE', 1, 'c'), (10, 0, 139, 'ORIGINAL MODE', 1, 'c')]
CREDIT = 'Translation by shadwolf-labs'


def width(t, gap): return sum(len(G[c][0]) + gap for c in t) - gap


def patch(d):
    p = Pic(d, 0x29458)
    for r, x0, x1, t, gap, how in WORDS:
        ink = {}
        for y in range(r * 16, r * 16 + 16):
            for x in range(x0, x1 + 1):
                c = p.get(x, y)
                if c: ink[c] = ink.get(c, 0) + 1
                p.put(x, y, 0)
        c, w = max(ink, key=ink.get), width(t, gap)
        assert w <= x1 - x0 + 1, (t, w, x1 - x0 + 1)
        x = x0 + ((x1 - x0 + 1 - w) // 2 if how == 'c' else 0)
        for ch in t:
            for dy, row in enumerate(G[ch]):
                for dx, k in enumerate(row):
                    if k == '#': p.put(x + dx, r * 16 + 3 + dy, c)
            x += len(G[ch][0]) + gap
    # credit: picture of 640 x 240 (8 bits per pixel), black band above the logo; our letters twice as wide, because the pixels are half as wide
    a = 0x2F4B8
    n = struct.unpack_from('<I', d, a + 8)[0]
    cl = struct.unpack_from('<256H', d, a + 20)
    q = a + 8 + n + 12
    white = max(range(256), key=lambda i: sum(cl[i] >> k & 31 for k in (0, 5, 10)))
    F = engtext.font()
    x, y = (640 - 2 * sum(F[ord(c) - 32][0] for c in CREDIT)) // 2, 20
    dark = set(d[q + 640 * y:q + 640 * (y + 12)])
    assert all(sum(cl[i] >> k & 31 for k in (0, 5, 10)) < 12 for i in dark), 'the band is not black'
    for c in CREDIT:
        adv, rows = F[ord(c) - 32]
        for r, b in enumerate(rows):
            for k in range(16):
                if b >> (15 - k) & 1:
                    o = q + 640 * (y + r) + x + 2 * k
                    d[o] = d[o + 1] = white
        x += 2 * adv


if __name__ == '__main__':
    from PIL import Image
    d = bytearray(open(os.path.join(paths.DISCDIR, 'BIN', 'TITDATA.BIN'), 'rb').read())
    patch(d)
    p = Pic(d, 0x29458)
    im = Image.new('L', (256, 192))
    for y in range(192):
        for x in range(256): im.putpixel((x, y), min(255, p.get(x, y) * 60 + (90 if p.get(x, y) else 0)))
    im.resize((1024, 768), Image.NEAREST).save(os.path.join(paths.ROOT, 'captures', 'title.png'))
