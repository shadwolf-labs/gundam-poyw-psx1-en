"""Versus mode end: the two victory signs (DATA/USTIM.BIN 0x3050, ZNTIM.BIN 0x2B8C) and the end menu DATA/SWIN_E.TIM.
Signs: 224 x 27, 16 colours, 8 palettes that make the gold shimmer: fill 4-14 rises to the right, outline 1-3.
Menu words are cut out of the picture at (u, 160), 16 high, by 0x800179F0...: 0+48, 48+72, 120+80, 200+40 pixels. files() -> {path: data}"""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import engtext, paths

SIGNS = {'USTIM.BIN': (0x3050, 128, 'FEDERATION WINS'), 'ZNTIM.BIN': (0x2B8C, 128, 'ZEON WINS')}
WORDS = [(0, 48, 'Save'), (48, 72, 'New Rematch'), (120, 80, 'Same Rematch'), (200, 40, 'Quit')]
#        save the units   again with new settings   again under the same conditions   end


def sign(text):
    S = 4
    for size in range(24, 10, -1):
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', 'DejaVuSerif-Bold.ttf'), size * S)
        if f.getlength(text) <= 214 * S * 1.12: break
    im = Image.new('L', (int(f.getlength(text)) + 8 * S, 27 * S))
    ImageDraw.Draw(im).text((4 * S, 13.5 * S), text, 255, font=f, anchor='lm')
    w = min(218, im.width // S)
    m = np.zeros((27, 224), bool); x = (224 - w) // 2
    m[:, x:x + w] = np.asarray(im.resize((w, 27), Image.BOX)) > 120
    big = m.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): big |= np.roll(m, (dy, dx), (0, 1))
    y, x = np.mgrid[:27, :224]
    o = np.where(m, 4 + (x + y) // 4 % 11, np.where(big, 1 + (x + y) // 7 % 3, 0))
    return o.astype(np.uint8)


def put(d, at, ix):
    n = ix.ravel()
    b = (n[::2] | n[1::2] << 4).astype(np.uint8).tobytes()
    d[at:at + len(b)] = b


def files():
    out = {}
    for n, (a, col, t) in SIGNS.items():
        d = bytearray(open(os.path.join(paths.DISCDIR, 'DATA', n), 'rb').read())
        cl = struct.unpack_from('<I', d, a + 8)[0]
        assert struct.unpack_from('<2H', d, a + 8 + cl + 8) == (56, 27), n
        put(d, a + 8 + cl + 12, sign(t)); out['/DATA/' + n] = bytes(d)
    d = bytearray(open(os.path.join(paths.DISCDIR, 'DATA', 'SWIN_E.TIM'), 'rb').read())
    b = np.frombuffer(bytes(d[96:96 + 24576]), np.uint8); p = np.empty((192, 256), np.uint8)
    p[:, ::2], p[:, 1::2] = b.reshape(192, 128) & 15, b.reshape(192, 128) >> 4
    p[160:176, :240] = 0
    F = engtext.font()
    for x, w, t in WORDS:
        tw = sum(F[ord(c) - 32][0] for c in t) - 1
        assert tw <= w, (t, tw, w)
        for c in t:
            a, rows = F[ord(c) - 32]
            for y, r in enumerate(rows):
                for k in range(16):
                    if r >> 15 - k & 1: p[162 + y, x + k] = 1
            x += a
    put(d, 96, p); out['/DATA/SWIN_E.TIM'] = bytes(d)
    return out


if __name__ == '__main__':
    r = files(); W = Image.new('RGB', (224 * 4, 27 * 8 + 80))
    for i, (n, (a, _, t)) in enumerate(SIGNS.items()):
        cl = struct.unpack_from('<16H', r['/DATA/' + n], a + 20)
        im = Image.new('RGB', (224, 27)); im.putdata([((cl[v] & 31) << 3, (cl[v] >> 5 & 31) << 3, (cl[v] >> 10 & 31) << 3) for v in sign(t).ravel()])
        W.paste(im.resize((896, 108), 0), (0, 108 * i))
    b = np.frombuffer(r['/DATA/SWIN_E.TIM'][96 + 128 * 158:96 + 128 * 178], np.uint8).reshape(20, 128); q = np.empty((20, 256), np.uint8); q[:, ::2], q[:, 1::2] = b & 15, b >> 4
    W.paste(Image.fromarray((q > 0).astype(np.uint8) * 255).resize((768, 60), 0), (0, 220))
    W.save(os.path.join(HERE, '..', 'captures', 'versus_en.png'))
