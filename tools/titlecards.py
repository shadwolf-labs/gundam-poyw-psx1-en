"""English title cards (script/titles.py): a 320 x 32 strip kept as two rows of 256 in a 256 x 64 picture, 4 bits per pixel, 14 = white.
python -X utf8 tools/titlecards.py -> captures/cards.png"""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'script')]
import labels, paths
from titles import CARDS
FONT, SIZE, WIDTH, MID = r'C:\Windows\Fonts\arialbi.ttf', 24, 272, 150      # same slanted bold look, inside the safe area


def strip(t):
    size = SIZE
    while True:
        f = ImageFont.truetype(FONT, size)
        x0, y0, x1, y1 = f.getbbox(t)
        if x1 - x0 <= WIDTH: break
        size -= 1
    im = Image.new('L', (320, 32))
    ImageDraw.Draw(im).text((MID - (x1 - x0) // 2 - x0, 24), t, font=f, fill=255, anchor='ls')   # same base line for all
    return (np.asarray(im).astype(int) * 14 + 127) // 255, size


def patch(d, count):
    """d: STGT.BIN or SUBTIT.BIN, pictures 1..count"""
    t = labels.tims(bytes(d))
    for i in range(1, count + 1):
        a, p, w, h, cl, ix = t[i]
        assert (w, h) == (256, 64) and all(cl[k] <= cl[k + 1] for k in range(14)), (i, w, h)
        s, _ = strip(CARDS[i - 1])
        pic = np.zeros((64, 256), int)
        pic[:32], pic[32:, :64] = s[:, :256], s[:, 256:]
        d[p:p + 8192] = (pic[:, ::2] | pic[:, 1::2] << 4).astype('uint8').tobytes()


if __name__ == '__main__':
    sh = Image.new('L', (4 * 324, 25 * 34), 60)
    for i, t in enumerate(CARDS):
        s, z = strip(t)
        if z < SIZE: print(i + 1, t, z)
        sh.paste(Image.fromarray((s * 18).astype('uint8')), (i % 4 * 324, i // 4 * 34))
    sh.save(os.path.join(paths.ROOT, 'captures', 'cards.png'))
