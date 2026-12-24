"""English staff roll: redraws the 40 pages of BIN/STAFF.BIN + STAFF2.BIN (and page 31 = STF30.TIM) from script/staff.py.
Format: tools/stafflz.py. The pages are one strip, 640 wide (pixels half as wide as high), 40 x 256 lines; the English lines
stand where the Japanese ones stood. patch(staff, staff2, stf30) -> the three new files, same sizes."""
import os
import struct
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'script')]
import stafflz
from staff import LINES, CENTRE
FONT = os.path.join(HERE, 'fonts', 'CabinCondensed-Bold.ttf')
HEAD = 8 + 44 + 12


def pixels(u):
    b = np.frombuffer(u[HEAD:HEAD + 81920], np.uint8)
    n = np.empty(163840, np.uint8)
    n[::2], n[1::2] = b & 15, b >> 4
    return n.reshape(256, 640)


def lines(T):
    """text lines of the strip: (top, bottom, [(left, right) ...]); T = True where there is ink"""
    rows, o, y = T.any(1), [], 0
    while y < len(rows):
        if not rows[y]:
            y += 1
            continue
        z = y
        while z < len(rows) and rows[z:z + 2].any():
            z += 1
        xs = np.where(T[y:z].any(0))[0]
        cut = np.where(np.diff(xs) > 45)[0]
        o.append((y, z, list(zip(xs[np.r_[0, cut + 1]], xs[np.r_[cut, len(xs) - 1]]))))
        y = z
    return o


def word(t, h=17):
    """slanted, twice as wide (narrow pixels), smoothed -> picture"""
    S = 4
    f = ImageFont.truetype(FONT, h * S)
    w = int(f.getlength(t)) + 8 * S
    im = Image.new('L', (w + 6 * S, 24 * S))
    ImageDraw.Draw(im).text((2 * S, 19 * S), t, 255, font=f, anchor='ls')
    im = im.transform(im.size, Image.AFFINE, (1, .2, -.2 * 19 * S, 0, 1, 0), Image.BICUBIC)
    im = im.resize((round(im.width * 1.75 / S), 24), Image.LANCZOS)
    return im.crop((im.getbbox()[0], 0, im.getbbox()[2], 24))


def strip(ink):
    L = lines(ink)
    assert len(L) == len(LINES), (len(L), len(LINES))
    out = Image.new('L', (640, len(ink)))
    for i, ((a, b, seg), t) in enumerate(zip(L, LINES)):
        t = t.split('|')
        if t == ['']:
            continue
        if t[0] == '' and len(seg) == 1:
            seg = [None] + seg
        if i in CENTRE:
            place = [((seg[0][0] + seg[-1][1]) // 2, 'm', t[0])]
        elif len(seg) < len(t):                     # one piece of ink held two texts
            first = seg[0][0]
            place = [(first, 'l', t[0]), (365 if first < 100 else 402, 'l', t[1])]
        else:
            place = [(s[0], 'l', x) for s, x in zip(seg, t) if x]
            if i <= 31 and seg[0]:                  # the cast: characters stand against the right edge
                place[0] = (seg[0][1], 'r', t[0])
        if i in (33, 35, 56, 71):
            place[1] = (365, 'l', t[1])
        end = 636
        for x, how, w in reversed(place):
            p = word(w)
            x = x - p.width // 2 if how == 'm' else x - p.width if how == 'r' else x
            x = max(8, x)
            room = end - x
            if p.width > room:
                p = p.resize((room, 24), Image.LANCZOS)
            out.paste(p, (int(x), a + (b - a) // 2 - 12), p)
            end = x - 10
    return np.asarray(out)


def patch(s1, s2, s30):
    B = [('a', 16000 * k) for k in range(1, 19)] + [('b', 16000 * k) for k in range(22)]
    src = {'a': s1, 'b': s2}
    U = [stafflz.unpack(src[f][o:o + 16000])[0] for f, o in B]
    P = [pixels(u) for u in U]
    ink = np.vstack([p != np.bincount(p.ravel()).argmax() for p in P])
    new = strip(ink)
    out = {'a': bytearray(s1), 'b': bytearray(s2)}
    big = 0
    for k, ((f, o), u, p) in enumerate(zip(B, U, P)):
        cl = np.array([c & 31 for c in struct.unpack_from('<16H', u, 20)])
        bg = np.bincount(p.ravel()).argmax()
        g = new[256 * k:256 * k + 256].astype(int) * 31 // 255
        lut = np.array([np.abs(cl - v).argmin() for v in range(32)])
        lut[0] = lut[1] = bg
        n = lut[g].astype(np.uint8).ravel()
        v = u[:HEAD] + (n[::2] | n[1::2] << 4).astype(np.uint8).tobytes() + u[HEAD + 81920:]
        q = stafflz.pack(v)
        assert stafflz.unpack(q)[0] == v and len(q) <= 16000, (k, len(q))
        big = max(big, len(q))
        out[f][o:o + 16000] = q.ljust(16000, b'\0')
        if k == 30:
            assert s30[HEAD:HEAD + 81920] == u[HEAD:HEAD + 81920]
            s30 = s30[:HEAD] + v[HEAD:HEAD + 81920] + s30[HEAD + 81920:]
    out['a'][:16000] = rates(bytes(out['a'][:16000]))
    return bytes(out['a']), bytes(out['b']), s30, big, new


def rates(d):
    """block 0 of STAFF.BIN = the picture 352 x 56 of the last page: event / movie completion rate, percent signs, digits"""
    assert struct.unpack_from('<2H', d, HEAD - 4) == (88, 56)
    b = np.frombuffer(d[HEAD:HEAD + 9856], np.uint8)
    n = np.empty(19712, np.uint8)
    n[::2], n[1::2] = b & 15, b >> 4
    p = n.reshape(56, 352)
    p[:40, :240] = 15
    cl = np.array([c & 31 for c in struct.unpack_from('<16H', d, 20)])
    lut = np.array([np.abs(cl - v).argmin() for v in range(32)])
    lut[0] = lut[1] = 15
    for t, y in (('Event Completion', 0), ('Movie Completion', 21)):
        g = np.asarray(word(t, 14))[6:23].astype(int) * 31 // 255
        assert g.shape[1] < 232, t
        p[y:y + 17, 4:4 + g.shape[1]] = lut[g]
    n = p.ravel()
    return d[:HEAD] + (n[::2] | n[1::2] << 4).astype(np.uint8).tobytes() + d[HEAD + 9856:]


def codes(d):
    """KATUSI.TIM, 480 x 90, shown after the roll: two button codes. The words become English, the button signs stay."""
    b = np.frombuffer(d[64:], np.uint8)
    n = np.empty(43200, np.uint8)
    n[::2], n[1::2] = b & 15, b >> 4
    p = n.reshape(90, 480)
    cl = np.array([c & 31 for c in struct.unpack_from('<16H', d, 20)])
    old = Image.fromarray((cl[p] * (p != 15) * 255 // 31).astype(np.uint8))
    im = Image.new('L', (480, 90))

    def text(t, x, y, w=None):
        q = word(t)
        q = q.resize((w, 24), Image.LANCZOS) if w else q
        im.paste(q, (x if x >= 0 else 240 - q.width // 2, y), q)
        return q.width
    text('At the Bandai logo:', -1, 1)
    sign = [(49, 78), (142, 171), (232, 257), (318, 346)]           # triangle, square, cross, circle
    x = 6
    for t, (a, z) in zip(('Up,', 'Left,', 'Down,', 'Right,'), sign):
        x += text(t, x, 19, {'Up,': 32, 'Left,': 42, 'Down,': 54, 'Right,': 54}[t]) + 5
        im.paste(old.crop((a, 20, z + 1, 42)), (x, 20))
        x += z - a + 1
        text(',', x, 19)
        x += 11
    im.paste(old.crop((369, 20, 476, 42)).resize((min(107, 476 - x), 22), Image.LANCZOS), (x, 20))
    text('At PRESS ANY BUTTON:', -1, 47)
    im.paste(old.crop((100, 67, 370, 85)), (100, 67))
    lut = np.array([np.abs(cl - v).argmin() for v in range(32)])
    lut[0] = lut[1] = 15
    n = lut[np.asarray(im).astype(int) * 31 // 255].astype(np.uint8).ravel()
    os.makedirs(os.path.join(HERE, '..', 'captures'), exist_ok=True)
    im.save(os.path.join(HERE, '..', 'captures', 'codes_en.png'))
    return d[:64] + (n[::2] | n[1::2] << 4).astype(np.uint8).tobytes() + d[64 + 21600:]


if __name__ == '__main__':
    D = os.path.join(HERE, '..', 'work', 'disc', 'BIN')
    a, b, c, big, new = patch(*(open(os.path.join(D, n), 'rb').read() for n in ('STAFF.BIN', 'STAFF2.BIN', 'STF30.TIM')))
    codes(open(os.path.join(D, 'KATUSI.TIM'), 'rb').read())
    print('largest page', big, 'of 16000')
    im = Image.fromarray(new.astype(np.uint8))
    im.save(os.path.join(HERE, '..', 'work', 'staffstrip_en.png'))
    W = Image.new('L', (640 * 5, 2048))
    for i in range(5):
        W.paste(im.crop((0, 2048 * i, 640, 2048 * i + 2048)), (640 * i, 0))
    W.resize((1600, 2048)).save(os.path.join(HERE, '..', 'captures', 'staff_en.png'))
