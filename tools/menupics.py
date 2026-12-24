"""English labels in the menu pictures (script/menulabels.py).  python -X utf8 tools/menupics.py -> captures/mp_*.png"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'script')]
import engtext, labels, paths, tinyfont
from menulabels import LABELS, COMPLETE


def paint(d, a, p, W, H, ix, L, font):
    src, ix = ix, ix.copy()
    four = d[a + 4] == 8
    done = []
    for x, y, room, t in L:
        w = tinyfont.width(t[1:]) if t[:1] == '~' else sum(font[ord(c) - 32][0] for c in t) - 1
        assert w <= room, (hex(a), t, w, room)
        box0 = box = src[y:y + 12, x:x + room]
        c = 6 if (box == 6).sum() > (box == 1).sum() and y >= 236 else 1
        assert (box == c).any(), (hex(a), t, 'nothing to replace')
        strip = (box0 == 0).mean() > .4          # a row of loose words outside the window: background 0
        for yy in range(y, y + 12):
            for xx in range(x, min(x + room, W)):
                if ix[yy, xx] == c:             # wipe: the nearest pixel of the same grid column that is not text
                    g = [int(src[yy, q]) for q in range(xx % 8, W, 8) if src[yy, q] != c and abs(q - xx) <= 64
                         and not 0 <= q - x < room]
                    if not t or a == 0xcce8 or t in ('Next', 'Prev', 'Sort'):      # small fields between other things: own row only
                        g = [int(v) for v in src[yy, max(0, x - 1):x + room] if v != c] or g
                    if len(g) < 3: g = [int(v) for v in box0[box0 != c]]
                    ix[yy, xx] = max(set(g), key=g.count) if g and not strip else 0     # most common colour of that grid column
        done.append((x, y, t, c))
    for x, y, t, c in done:
        if t[:1] == '~':
            def put(px, py, c=c): ix[py, px] = c
            tinyfont.draw(put, x, y + 2, t[1:])
            continue
        for ch in t:
            adv, rows = font[ord(ch) - 32]
            for r, b in enumerate(rows):
                for k in range(16):
                    if b >> (15 - k) & 1: ix[y + r, x + k] = c
            x += adv
    n = p + (W * H // (2 if four else 1))
    d[p:n] = (ix[:, 0::2] | ix[:, 1::2] << 4).tobytes() if four else ix.tobytes()
    return ix


def complete(show=None):
    """DATA/COMPLETE.BIN: taller words on plain backgrounds"""
    F = engtext.font()
    d = bytearray(open(os.path.join(paths.DISCDIR, 'DATA', 'COMPLETE.BIN'), 'rb').read())
    T = {t[0]: t for t in labels.tims(bytes(d))}
    for a, L in COMPLETE.items():
        _, p, W, H, cl, ix = T[a]
        ix = ix.copy()
        for x, y, w, h, c, mid, t in L:
            box = ix[y:y + h, x:x + w]
            assert (box == c).any(), (hex(a), t)
            rest = [int(v) for v in box[box != c]]
            box[box == c] = max(set(rest), key=rest.count)
            tiny = t[:1] == '~'
            n = tinyfont.width(t[1:]) if tiny else sum(F[ord(k) - 32][0] for k in t) - 1
            assert n <= w, (hex(a), t, n, w)
            px, py = x + (w - n) // 2 * mid, y + (h - 12) // 2
            if tiny:
                def put(qx, qy, c=c): ix[qy, qx] = c
                tinyfont.draw(put, px, py + 2, t[1:])
                continue
            for k in t:
                adv, rows = F[ord(k) - 32]
                for r, b in enumerate(rows):
                    for q in range(16):
                        if b >> (15 - q) & 1: ix[py + r, px + q] = c
                px += adv
        four = d[a + 4] == 8
        d[p:p + (W * H // (2 if four else 1))] = (ix[:, 0::2] | ix[:, 1::2] << 4).tobytes() if four else ix.tobytes()
        if show is not None: show.append(('DATA/COMPLETE.BIN', a, W, H, cl, ix))
    return bytes(d)


TWINS = ['DATA/UN_DATA0.BIN', 'DATA/UN_DATA.BIN', 'DATA/COMBAT.BIN', 'DATA/CHANGE.BIN']


def alllabels():
    """LABELS plus the same labels for every identical picture in the files of TWINS"""
    key, L = {}, {f: dict(p) for f, p in LABELS.items()}
    T = {f: labels.tims(open(os.path.join(paths.DISCDIR, f), 'rb').read()) for f in set(TWINS) | set(L)}
    for f, p in LABELS.items():
        for t in T[f]:
            if t[0] in p: key.setdefault(t[5].tobytes(), p[t[0]])
    for f in TWINS:
        for t in T[f]:
            if t[5].tobytes() in key and t[0] not in L.setdefault(f, {}): L[f][t[0]] = key[t[5].tobytes()]
    return L


def files(show=None):
    F, out = engtext.font(), {}
    for f, pics in alllabels().items():
        d = bytearray(open(os.path.join(paths.DISCDIR, f), 'rb').read())
        T = {t[0]: t for t in labels.tims(bytes(d))}
        for a, L in pics.items():
            _, p, W, H, cl, ix = T[a]
            r = paint(d, a, p, W, H, ix, L, F)
            if show is not None: show.append((f, a, W, H, cl, r))
        out['/' + f] = bytes(d)
    out['/DATA/COMPLETE.BIN'] = complete(show)
    return out


if __name__ == '__main__':
    from PIL import Image
    S = []
    files(S)
    for f in list(alllabels()) + ['DATA/COMPLETE.BIN']:
        sh = Image.new('RGB', (1300, 1100), (60, 0, 60)); x = y = rh = 0
        for g, a, W, H, cl, ix in S:
            if g != f: continue
            if x + W > 1300: x, y, rh = 0, y + rh + 6, 0
            im = Image.new('RGB', (W, H))
            im.putdata([((cl[i] & 31) << 3, (cl[i] >> 5 & 31) << 3, (cl[i] >> 10 & 31) << 3) for i in ix.reshape(-1)])
            sh.paste(im, (x, y)); x += W + 6; rh = max(rh, H)
        sh.crop((0, 0, 1300, y + rh)).save(os.path.join(paths.ROOT, 'captures', 'mp_%s.png' % f.split('/')[1][:-4]))
