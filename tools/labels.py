"""Find the game's 8x12 letters drawn inside the menu pictures (same shapes as the sheet in FONT.BIN).
  python -X utf8 tools/labels.py FILE...   (DATA/UN_DATA.BIN ...) -> picture offset, x, y, colour index, text"""
import os, re, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glyphs, paths


def tims(d):
    """-> [(offset, pixel data offset, width, height, palette, index array)] of the 4/8-bit TIM pictures"""
    out = []
    for m in re.finditer(rb'\x10\0\0\0[\x08\x09]\0\0\0', d):
        a = m.start(); q = a + 8
        L = struct.unpack_from('<I', d, q)[0]
        if not 12 < L < 5000: continue
        cl = struct.unpack_from('<%dH' % ((L - 12) // 2), d, q + 12); q += L
        n, x, y, w, h = struct.unpack_from('<I4H', d, q)
        if n != w * h * 2 + 12 or not w or not h or q + n > len(d): continue
        b = np.frombuffer(d, np.uint8, w * h * 2, q + 12)
        if d[a + 4] == 8: ix = np.stack([b & 15, b >> 4], 1).reshape(h, w * 4)
        else: ix = b.reshape(h, w * 2)
        out.append((a, q + 12, ix.shape[1], h, cl, ix))
    return out


def sheet():
    d = open(os.path.join(paths.DISCDIR, 'DATA', 'FONT.BIN'), 'rb').read()
    ix = tims(d)[2][5]
    G = {}
    for r, row in enumerate(glyphs.SHEET):
        for c, ch in enumerate(row):
            g = ix[r * 12:r * 12 + 12, c * 8:c * 8 + 8] > 0
            if g.sum() >= 8: G.setdefault(ch, g)
    return G


def find(ix, G):
    """-> [(x, y, colour, text)]"""
    from numpy.lib.stride_tricks import sliding_window_view as sw
    H, W = ix.shape
    if H < 12 or W < 8: return []
    hits = []
    for col in np.unique(ix):
        m = ix == col
        if m.sum() < 8 or m.mean() > .4: continue
        v = sw(m, (12, 8)).reshape(-1, 96)
        keys = np.packbits(v, 1)
        look = {}
        for i, k in enumerate(map(bytes, keys)): look.setdefault(k, []).append(i)
        for ch, g in G.items():
            for i in look.get(np.packbits(g.reshape(-1)).tobytes(), []):
                hits.append((i // (W - 7), i % (W - 7), int(col), ch))
    hits.sort()
    out = []
    for y, x, c, ch in hits:
        for L in out:
            if L[1] == y and L[2] == c and x - L[4] == 8: L[3] += ch; L[4] = x; break
        else: out.append([x, y, c, ch, x])
    return [(x, y, c, t) for x, y, c, t, _ in out]


if __name__ == '__main__':
    G = sheet()
    for f in sys.argv[1:]:
        d = open(os.path.join(paths.DISCDIR, f), 'rb').read()
        for a, p, w, h, cl, ix in tims(d):
            r = find(ix, G)
            if r: print(f, hex(a), '%dx%d' % (w, h), ' '.join('%d,%d,%d:%s' % t for t in r))
