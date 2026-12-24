r"""Movie subtitles. NOTES.md "Movie subtitles".

Player = PRG/MOVIE.BIN (part 9), loaded at 0x8007E7C4; the file itself contains the player's (empty) buffers:
  ring 0x8007FC68 | unpacked picture data A 0x8008FC68, B 0x800B5468 (0x25800 each) | strips 0x800DAC68 ... 0x800E4C68
The largest picture of all 37 movies needs 0xEE00 bytes (work/strmax.py), so 0x9FC68..0xB5468 is never written: our
code, letters and texts are simply part of MOVIE.BIN there. No extra file, no video memory, no GPU drawing.
Hooks: 0x8007F3CC jal StGetNext -> NEXT   notes the picture's own number (stream header +8: timing follows the movie at
                                          any CD speed); when the subtitle changes, renders it into the spare mask
       0x8007F2F4 jal LoadImage -> STRIP  (strip callback) draws the mask into the 16 x 176 16-bit strip, then LoadImage;
                                          a new mask is taken only at the first strip of a picture (no half-changed one)
Movie = index in the player's table 0x8007F678 (36 bytes each: name, ...), number in 0x80063D54.
Text: script/movies.json {"G00": [[start_s, end_s, "English|second line"], ...]}, 15 pictures a second.
  python -X utf8 tools/moviesubs.py [G00 ...]    checks everything; preview captures/moviesubs.png   (Pillow: no -I)
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from mipsasm import assemble

OVL = 0x8007E7C4
BLOB, BLOB_END = 0x8009FC68, 0x800B5468
TABLE, NMOVIES = 0x8007F678, 40
FPS = 15
W, SX, SY = 288, 16, 32            # picture width and place on the 320 x 240 screen
BOTTOM = 172                       # lowest row of the box inside the 176-row picture (screen row 204: TV-safe)
SIZE, LINE = 16, 17
H = 2 * LINE + 4                   # rows of a mask
SUBS = os.path.join(paths.ROOT, 'script', 'movies.json')
FONT = os.path.join(paths.ROOT, 'tools', 'fonts', 'CabinCondensed-Bold.ttf')

ASM = r"""
NEXT:                         # StGetNext(&address, &header)
    addiu sp, sp, -0x20
    sw ra, 0x18(sp)
    sw a1, 0x14(sp)
    jal 0x8001EDBC
    nop
    bne v0, zero, NX_RET      # no picture yet
    nop
    lw a1, 0x14(sp)
    nop
    lw t0, 0(a1)
    nop
    lw a0, 8(t0)              # picture number
    jal TICK
    nop
    move v0, zero
NX_RET:
    lw ra, 0x18(sp)
    nop
    jr ra
    addiu sp, sp, 0x20

TICK:                         # a0 = picture number
    lui t0, 0x8006
    lw t0, 0x3D54(t0)         # movie
    la t1, LISTS
    sll t0, t0, 2
    addu t1, t1, t0
    lw t1, 0(t1)              # its list: start, end (u16), text; ends with start = 0xFFFF
    li t9, 0xFFFF
    move t8, zero             # text to show (0 = none)
TK_1:
    lhu t2, 0(t1)
    lhu t3, 2(t1)
    beq t2, t9, TK_2
    sltu t4, a0, t2
    bne t4, zero, TK_N
    sltu t4, a0, t3
    beq t4, zero, TK_N
    nop
    lw t8, 4(t1)
    b TK_2
    nop
TK_N:
    b TK_1
    addiu t1, t1, 8
TK_2:
    la t0, VARS
    lw t1, 0(t0)
    nop
    beq t1, t8, TK_RET        # nothing changed
    nop
    sw t8, 0(t0)
    bne t8, zero, RENDER
    nop
    sw zero, 4(t0)            # next picture: no mask
TK_RET:
    jr ra
    nop

RENDER:                       # t8 = text record: y, rows, first strip, strips, edge masks (2 words), lines (x, letters, 0), 0xFF
    lw t1, 8(t0)              # mask in use now
    la t2, MASK0
    bne t1, t2, RN_1
    nop
    la t2, MASK1
RN_1:
    move t3, t2
    li t4, MASKW
RN_CLR:
    sw zero, 0(t3)
    addiu t4, t4, -1
    bne t4, zero, RN_CLR
    addiu t3, t3, 4
    addiu t1, t8, 12          # first line
    addiu t7, t2, 12          # header (y, rows, first, count, 2 edge masks) then pixels, strip by strip
    lw t3, 0(t8)
    lw t4, 4(t8)
    lw t5, 8(t8)
    sw t3, 0(t2)
    sw t4, 4(t2)
    sw t5, 8(t2)
    addiu t7, t7, 4           # first text row
RN_LINE:
    lbu a0, 0(t1)
    lbu a1, 1(t1)
    li t3, 0xFF
    beq a1, t3, RN_END
    sll a1, a1, 8
    or a0, a0, a1             # x, from the first strip's left edge
    addiu t1, t1, 2
RN_CH:
    lbu a1, 0(t1)
    addiu t1, t1, 1
    beq a1, zero, RN_NL
    addiu a1, a1, -32
    la t3, ADV
    addu t3, t3, a1
    lbu v1, 0(t3)             # width
    sll t4, a1, 6
    sll t5, a1, 2
    addu t4, t4, t5           # * 68
    la t3, FONT
    addu t4, t4, t3
    srl t5, a0, 4             # strip
    sll t6, t5, 7
    sll t9, t5, 4
    addu t6, t6, t9
    sll t9, t5, 3
    addu t6, t6, t9           # * 152 = bytes of a strip's rows
    addu t6, t6, t7
    andi t5, a0, 15
    sll t5, t5, 1             # shift
    li t9, 17
RN_ROW:
    lw a2, 0(t4)
    nop
    beq a2, zero, RN_RN
    nop
    lw a3, 0(t6)
    sllv v0, a2, t5
    or a3, a3, v0
    sw a3, 0(t6)
    beq t5, zero, RN_RN
    addiu v0, zero, 32
    subu v0, v0, t5
    srlv v0, a2, v0
    lw a3, 152(t6)
    nop
    or a3, a3, v0
    sw a3, 152(t6)
RN_RN:
    addiu t4, t4, 4
    addiu t9, t9, -1
    bne t9, zero, RN_ROW
    addiu t6, t6, 4
    b RN_CH
    addu a0, a0, v1
RN_NL:
    b RN_LINE
    addiu t7, t7, 68          # 17 rows down
RN_END:
    sw t2, 4(t0)              # shown from the next picture's first strip on
    jr ra
    nop

STRIP:                        # a0 = rectangle, a1 = pixels (16-bit, 32 bytes a row)
    lh t0, 0(a0)
    la t1, VARS
    addiu t0, t0, -16         # the picture starts at x = 16; a strip is 16 wide
    bne t0, zero, ST_1
    nop
    lw t2, 4(t1)
    nop
    sw t2, 8(t1)
ST_1:
    lw t2, 8(t1)              # mask of this picture
    nop
    beq t2, zero, ST_GO
    nop
    lbu t3, 2(t2)             # first strip
    lbu t4, 3(t2)             # strips
    sll t5, t3, 4
    subu t0, t0, t5           # distance from the first strip
    bltz t0, ST_GO
    addiu t9, zero, -1                 # edge mask
    srl t3, t0, 4             # strip number
    sltu t5, t3, t4
    beq t5, zero, ST_GO
    nop
    bne t3, zero, ST_4
    nop
    lw t9, 4(t2)
    nop
ST_4:
    addiu t4, t4, -1
    bne t3, t4, ST_5
    nop
    lw t5, 8(t2)
    nop
    and t9, t9, t5
ST_5:
    sll t5, t3, 7
    sll t6, t3, 4
    addu t5, t5, t6
    sll t6, t3, 3
    addu t5, t5, t6
    addu t5, t5, t2
    addiu t5, t5, 12          # our pixels
    lbu t6, 0(t2)             # y
    lbu t7, 1(t2)             # rows
    sll t3, t6, 5
    addu t3, t3, a1           # the strip's row
ST_ROW:
    lw t0, 0(t5)
    move t1, t9
    move t6, t3
ST_PIX:
    andi t8, t1, 3
    beq t8, zero, ST_SK
    andi t8, t0, 3            # 0 black, 1 grey, 3 white
    beq t8, zero, ST_W
    move t4, zero
    addiu t8, t8, -1
    beq t8, zero, ST_W
    addiu t4, zero, 0x3DEF
    addiu t4, zero, 0x7BDE
ST_W:
    sh t4, 0(t6)
ST_SK:
    srl t0, t0, 2
    srl t1, t1, 2
    bne t1, zero, ST_PIX
    addiu t6, t6, 2
    addiu t5, t5, 4
    addiu t7, t7, -1
    bne t7, zero, ST_ROW
    addiu t3, t3, 32
ST_GO:
    j 0x80023B88              # LoadImage
    nop
    .align 2
"""


def font():
    """-> (95 x 17 u32: 2 bits a pixel, 0 black 1 grey 3 white; 95 widths)"""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(FONT, SIZE)
    g, adv = b'', []
    for c in range(32, 127):
        im = Image.new('L', (17, 17), 0)
        d = ImageDraw.Draw(im)
        lb = max(0, -f.getbbox(chr(c))[0])
        d.text((lb, -3), chr(c), font=f, fill=255)
        px = im.load()
        assert not any(px[16, y] > 70 for y in range(17)), chr(c)
        for y in range(17):
            g += struct.pack('<I', sum((3 if px[x, y] > 160 else 1 if px[x, y] > 70 else 0) << 2 * x for x in range(16)))
        adv.append(round(f.getlength(chr(c))) + lb)
    return g, adv


def record(text, adv):
    lines = text.split('|')
    assert 1 <= len(lines) <= 2 and all(32 <= ord(c) < 127 for t in lines for c in t), text
    ws = [sum(adv[ord(c) - 32] for c in t) for t in lines]
    assert max(ws) <= W - 12, ('too wide', max(ws), text)
    x0, x1 = (W - max(ws)) // 2 - 5, (W + max(ws)) // 2 + 5
    s0, s1 = x0 // 16, (x1 - 1) // 16
    h = LINE * len(lines) + 4
    o = struct.pack('<4B', BOTTOM - h, h, s0, s1 - s0 + 1)
    o += struct.pack('<II', 0xFFFFFFFF << 2 * (x0 & 15) & 0xFFFFFFFF, 0xFFFFFFFF >> 2 * (15 - (x1 - 1 & 15)))
    for t, w in zip(lines, ws):
        o += struct.pack('<H', (W - w) // 2 - s0 * 16) + t.encode() + b'\0'
    o += b'\0\xff'
    return o + bytes(-len(o) % 4)


def names(d):
    o = []
    for i in range(NMOVIES):
        a = struct.unpack_from('<I', d, TABLE - OVL + 36 * i)[0] - OVL
        o.append(d[a:a + 20].split(b'.')[0].decode()[-3:])
    return o


def load():
    return json.load(open(SUBS, encoding='utf8'))


def build(d, subs=None):
    """d = MOVIE.BIN -> patched"""
    subs = load() if subs is None else subs
    d = bytearray(d)
    g, adv = font()
    maskw = 3 + H * 19
    text, lists = b'', b''
    texts, at = {}, {}
    for m, l in subs.items():
        at[m] = len(lists)
        last = 0
        for s, e, t in l:
            a, b = round(s * FPS) + 1, round(e * FPS) + 1            # the first picture has number 1
            assert last <= a < b, (m, s, e, t)
            last = b
            if t not in texts:
                texts[t] = len(text)
                text += record(t, adv)
            lists += struct.pack('<HHI', a, b, texts[t])
        lists += struct.pack('<HHI', 0xFFFF, 0xFFFF, 0)
    empty = len(lists)
    lists += struct.pack('<HHI', 0xFFFF, 0xFFFF, 0)
    nm = names(d)
    assert set(subs) - set(nm) <= {'G10'}, set(subs) - set(nm)      # G10 is on the disc, but the table never plays it
    sym = dict(MASKW=maskw)
    code = assemble(ASM, BLOB, dict(sym, LISTS=BLOB, VARS=BLOB, MASK0=BLOB, MASK1=BLOB, FONT=BLOB, ADV=BLOB))[0]
    p = BLOB + len(code)
    order = [('VARS', bytes(12)), ('MASK0', bytes(4 * maskw)), ('MASK1', bytes(4 * maskw)), ('FONT', g),
             ('ADV', bytes(adv) + b'\0'), ('LISTS', bytes(4 * NMOVIES)), ('L', lists), ('T', text)]
    for n, b in order:
        sym[n] = p
        p += len(b)
    assert p <= BLOB_END, hex(p)
    lists = bytearray(lists)
    for o in range(0, len(lists), 8):
        s, e, t = struct.unpack_from('<HHI', lists, o)
        if s != 0xFFFF:
            struct.pack_into('<I', lists, o + 4, sym['T'] + t)
    tab = b''.join(struct.pack('<I', sym['L'] + at.get(n, empty)) for n in nm)
    code2, lab = assemble(ASM, BLOB, {k: v for k, v in sym.items() if k not in 'LT'})[:2]
    assert len(code2) == len(code), 'address size changed'
    out = code2 + b''.join({'LISTS': tab, 'L': bytes(lists)}.get(n, b) for n, b in order)
    o = BLOB - OVL
    assert not any(d[o:BLOB_END - OVL])
    d[o:o + len(out)] = out
    for a, old, new in ((0x8007F3CC, 0x8001EDBC, 'NEXT'), (0x8007F2F4, 0x80023B88, 'STRIP')):
        assert struct.unpack_from('<I', d, a - OVL)[0] == 0x0C000000 | (old & 0xFFFFFFF) >> 2
        struct.pack_into('<I', d, a - OVL, 0x0C000000 | (lab[new] & 0xFFFFFFF) >> 2)
    return bytes(d), len(out)


if __name__ == '__main__':
    d = open(os.path.join(paths.ROOT, 'work', 'disc', 'PRG', 'MOVIE.BIN'), 'rb').read()
    o, n = build(d)
    print('ok', n, 'of', BLOB_END - BLOB, 'bytes,', sum(map(len, load().values())), 'subtitles in', len(load()), 'movies')
