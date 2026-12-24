"""English menu names: our resident file ENG.BIN at $801FC800 (right after the longest sound file; font, letter table, drawing), the enlarged FONT.BIN,
the patched programs. See NOTES.md "English names".   python -X utf8 tools/engtext.py = sizes + picture of the font

A name record keeps its place and length: u16 code (0x8000 | n unit, 0x9000 | n stage, 0xA000 | n pilot), u16 0 (the game's loop ends),
then ASCII, 0. SUB2D: its letter routine is given the code; ours draws the whole name, evenly spaced.
PRG2D: letters are sprites; the unit name loop reads the ASCII, codes 0x400 + c - 32 take the table in ENG.BIN and
letter pictures put over the small kana of WINDOW.BIN (see layout()).
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'script')]
import glyphs, paths
from mipsasm import assemble
from names import CONDS, LOSE, ROLES, MSGS, PILOTS, ROLES, SHORT, SMALLROOM, STAGES, UNITS, WEAPONS, WIN
import glyphs
ENG, END, OVL = 0x801FC800, 0x801FD800, 0x8007E7C4      # END: the assignment screen (SUB2D 0x800B25E0) has a 9664 byte stack frame down to 0x801FD8D8
STUB = 0x80022344                       # 976 bytes of libgpu that nothing calls
ROWS = 12
# SUB2D lists: (file offset, record size, English); list n has the markers 0x8000 | n << 12 | record
LISTS = [(0x588EC, 22, UNITS), (0x4D59C, 30, STAGES), (0x5808C, 16, PILOTS), (0x4DEC0, 24, WIN), (0x4DED8, 30, CONDS),
         (0x4DF70, 36, LOSE), (0x5B384, 16, ROLES)]
rd = lambda p: bytearray(open(os.path.join(paths.DISCDIR, p), 'rb').read())


def font():
    """-> [(advance, [12 row bit masks, bit 15 = left])] for ' '..'z' (the rest is not used: room)"""
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    S = 8
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', 'CabinCondensed-Bold.ttf'), 13 * S)
    cap, out = f.getbbox('H')[1], []
    for c in range(32, 123):
        im = Image.new('L', (16 * S, ROWS * S), 0)
        ImageDraw.Draw(im).text((0, -cap), chr(c), font=f, fill=255)
        m = np.asarray(im.resize((16, ROWS), Image.BOX), float) / 255 > .45
        cols = [x for x in range(16) if m[:, x].any()]
        x0, w = (cols[0], cols[-1] - cols[0] + 1) if cols else (0, 2)
        out.append((w + 1, [sum(1 << (15 - x) for x in range(w) if m[y, x + x0]) if cols else 0 for y in range(ROWS)]))
    return out


def layout():
    """place (u, v) of each letter that the names use, in video page 11: the small kana (codes 68-147: pilot names only, now English)
    of WINDOW.BIN's picture at (704,0): lines 232-243 full width, 244-255 left half"""
    used = sorted(set(''.join(UNITS + PILOTS)) | {' '})
    F = font()
    pos = [None] * len(F)
    x, y = 0, 232
    for c in used:
        adv = F[ord(c) - 32][0]
        if x + adv > (256 if y == 232 else 128):
            x, y = 0, y + ROWS
            assert y < 256, 'no room for the letters'
        pos[ord(c) - 32] = (x, y)
        x += adv
    return [p or pos[0] for p in pos]


# room for the picture of a name in the menu program: the rest of the old prompt letter routine (see prompts())
SUBBUF, SUBBUF_END = 0x8008AD5C, 0x8008B0D4


def eng():
    F = font()
    std = glyphs.table()[267]
    tab = b''.join(struct.pack('<HHHBBHH', std[0] - 1, a, 12, u, v, std[5], std[6]) for (a, _), (u, v) in zip(F, layout()))
    bits = b''.join(struct.pack('<12H', *r) for _, r in F)
    adv = bytes(a for a, _ in F) + b'\0'
    src = """
        j sub
        nop
        j map
        nop
    # PRG2D message line: a0 = x (words), a1 = y, a2 = ASCII text; called like a C function
        addiu sp, sp, -0x4A0       # 0x18: picture, 1152 bytes
        sw ra, 0x498(sp)
        move t3, a2
        addiu a2, a1, 2
        move a1, a0
        bal have
        addiu v1, sp, 0x18
        lw ra, 0x498(sp)
        nop
        jr ra
        addiu sp, sp, 0x4A0
    # SUB2D letter routine: a0 code, a1 x (in 16-bit words), a2 y
    sub: andi a0, a0, 0xFFFF
        andi t0, a0, 0x8000
        bne t0, zero, name
        sltiu t0, a0, 681
        beq t0, zero, out    # not a letter code (ASCII of a name record): draw nothing
        nop
        addiu sp, sp, -0x30
        j 0x8008B964
        sw ra, 0x28(sp)
    name: srl t0, a0, 9
        andi t0, t0, 0x38
        la t1, lists
        addu t1, t1, t0
        lw t3, 0(t1)
        lw t1, 4(t1)
        andi t0, a0, 0xFFF
        multu t0, t1
        mflo t2
        addu t3, t3, t2
        la v1, SUBBUF        # inside SUB2D: this program can have very little stack left
    have: addiu sp, sp, -0x18  # t3 text, a1 x, a2 y, v1 room for the picture
        sw ra, 0x10(sp)
        la t9, rect
        sh a1, 0(t9)
        sh a2, 2(t9)
        li t0, 12
        sh t0, 6(t9)
        move t0, t3
        move t1, zero
        la t2, adv
    wid: lbu t4, 0(t0)
        addiu t0, t0, 1
        beq t4, zero, wend
        addu t5, t4, t2
        lbu t5, -32(t5)
        nop
        b wid
        addu t1, t1, t5
    wend: addiu t1, t1, 3
        srl t1, t1, 2
        sh t1, 4(t9)
        sll t8, t1, 1        # bytes per row
        beq t8, zero, fin    # empty name
        move a1, v1
        sll t0, t8, 3
        sll t4, t8, 2
        addu t0, t0, t4
        addu t0, t0, a1      # end: 12 rows
        move t1, a1
    clr: sw zero, 0(t1)
        addiu t1, t1, 4
        bne t1, t0, clr
        nop
        move t7, zero        # x
    let: lbu t4, 0(t3)
        addiu t3, t3, 1
        beq t4, zero, done
        addiu t4, t4, -32
        addu t5, t4, t2
        lbu a3, 0(t5)        # advance
        sll t5, t4, 4
        sll t4, t4, 3
        addu t5, t5, t4
        la t6, bits
        addu t5, t5, t6
        move v1, a1          # row start
        li a2, 12
    row: lhu t6, 0(t5)
        addiu t5, t5, 2
        move v0, t7
    pix: andi t4, t6, 0x8000
        beq t4, zero, skip
        srl t0, v0, 1
        addu t0, t0, v1
        andi t4, v0, 1
        sll t4, t4, 2
        li t1, 1
        sllv t1, t1, t4
        lbu t4, 0(t0)
        nop
        or t4, t4, t1
        sb t4, 0(t0)
    skip: sll t6, t6, 1
        andi t6, t6, 0xFFFF
        bne t6, zero, pix
        addiu v0, v0, 1
        addiu a2, a2, -1
        bne a2, zero, row
        addu v1, v1, t8
        b let
        addu t7, t7, a3
    done: jal 0x80023B88      # LoadImage(rect, buf)
        move a0, t9
        jal 0x800238C4       # DrawSync(0)
        move a0, zero
    fin: lw ra, 0x10(sp)
        nop
        jr ra
        addiu sp, sp, 0x18
    out: jr ra
        nop
    # PRG2D letter sprite: v0 = code -> v1 = offset from the game's table
    map: slti at, v0, 0x400
        bne at, zero, old
        nop
        addiu v0, v0, -0x400
        sll v1, v0, 1
        addu v1, v1, v0
        sll v1, v1, 2
        la v0, tab-0x80045FD8
        j 0x800A4C90
        addu v1, v1, v0
    old: sll v1, v0, 1
        addu v1, v1, v0
        j 0x800A4C90
        sll v1, v1, 2
    lists: .word %s
    rect: .space 8
    """.replace('tab-0x80045FD8', 'TABREL') % ', '.join('%d, %d' % (OVL + off + 4, step) for off, step, _ in LISTS)
    n = len(assemble(src, ENG, dict(adv=0, bits=0, TABREL=0, SUBBUF=SUBBUF))[0])
    a_tab = ENG + (n + 3 & ~3)
    a_bits = a_tab + len(tab)
    a_adv = a_bits + len(bits)
    code, _ = assemble(src, ENG, dict(adv=a_adv, bits=a_bits, SUBBUF=SUBBUF, TABREL=(a_tab - 0x80045FD8) & 0xFFFFFFFF))
    out = bytes(code).ljust(a_tab - ENG, b'\0') + tab + bits + adv
    assert ENG + len(out) <= END, hex(ENG + len(out))
    return out, a_adv


def patch(d, base, addr, src, size, ext=None):
    code, _ = assemble(src, addr, ext)
    assert len(code) <= size, (len(code), size)
    d[addr - base:addr - base + size] = bytes(code).ljust(size, b'\0')


def names(d, off, step, lst, kind):
    for i, t in enumerate(lst):
        r = struct.pack('<HH', kind | i, 0) + t.encode('ascii') + b'\0'
        assert len(r) <= step, t
        d[off + i * step:off + i * step + step] = r.ljust(step, b'\0')


BLANK = 147                             # small kana whose cell (120,248) is emptied: our space
SMALLS = [('PRG/PRG2D.BIN', 0x72EA6, 0x7440E, 0x74E64), ('PRG/SUB2D.BIN', 0x505AE, 0x51B16, 0x5256C)]


def small(t):
    """a text in the game's own 8x8 capitals -> codes"""
    assert len(t) <= SMALLROOM, t
    return bytes(BLANK if c == ' ' else 67 if c == '-' else 179 if c == '.' else 56 + int(c) if c.isdigit() else 148 + 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.index(c)
                 for c in t)


def smalls(d, weap, weap2, unit):
    """weapon names (two tables: 130 x 42 and 145 x 18 bytes) and short unit names (144 x 162 bytes): 10 byte field, ends with 0"""
    m = glyphs.charmap()
    for i in range(26): m[148 + i] = chr(65 + i)
    for i in range(10): m[56 + i] = str(i)
    def put(a, en):
        z = d.index(0, a)
        assert 0 < z - a <= 9 and not any(d[z:a + 10]), hex(a)
        d[a:a + 10] = small(en).ljust(10, b'\0')
    for off, step, n in ((weap, 42, 130), (weap2, 18, 145)):
        for i in range(n):
            a = off + step * i
            put(a, WEAPONS[''.join(m[c] for c in d[a:d.index(0, a)])])
    for i, u in enumerate(UNITS):
        put(unit + 162 * i, SHORT.get(u, u.upper()))


def bigblank(d):
    """the weapon page shows the same codes with the 8 x 12 letters (FONT.BIN + 0x10210): empty its PO (row 4, column 14) too"""
    a = 0x10210
    q = a + 8 + struct.unpack_from('<I', d, a + 8)[0]
    w = struct.unpack_from('<H', d, q + 8)[0] * 2
    assert glyphs.SHEET[4][14] == 'ポ'
    for y in range(48, 60):
        o = q + 12 + y * w + 14 * 4
        d[o:o + 4] = bytes(4)


def blankcell(d, a):
    """empty the cell of code BLANK in the letter picture (704,0) of the TIM at a"""
    q = a + 8 + struct.unpack_from('<I', d, a + 8)[0]
    assert struct.unpack_from('<4H', d, q + 4) == (704, 0, 64, 256)
    for y in range(248, 256):
        o = q + 12 + y * 128 + 60
        d[o:o + 4] = bytes(4)


# prompts of the menu program: two-byte letters ended by '.', drawn 16 pixels at a time by 0x8008ABD4 -> slices of English phrases (see narration.SLICE)
PROMPTS = [(0x1094, 12, 'Choose a team.'), (0x10B0, 17, 'Choose a team to view.'), (0x10D4, 13, 'Choose a unit.'), (0x10F0, 18, 'Choose a unit to view.'),
           (0x1118, 11, 'Limit reached.'), (0x26D8, 11, 'Assign to a ship.')]


def prompts(d, adv):
    from narration import SLICE
    at, F = 0x8008ABD4, font()
    src = SLICE.replace('sll t0, t0, 4\n        la t1, PHRASE', 'sll t0, t0, 2\n        la t1, PHRASE')
    assert src != SLICE
    n = len(assemble(src, at, dict(ADV=adv, BITS=adv - len(F) * 24, PHRASE=0x80090000))[0])
    tab = at + n + 3 & ~3
    code, _ = assemble(src, at, dict(ADV=adv, BITS=adv - len(F) * 24, PHRASE=tab - 4))
    assert len(code) == n and tab % 4 == 0
    for t in [t for _, _, l in LISTS for t in l]:
        w = sum(F[ord(c) - 32][0] for c in t)
        assert (w + 3) // 4 * 2 * 12 <= SUBBUF_END - SUBBUF, (t, w)
    d[at - OVL:at - OVL + n] = code
    q = tab
    for off, cells, t in PROMPTS:
        w = 1 + sum(F[ord(c) - 32][0] for c in t)
        assert d[off + 2 * cells] == 0x2E and w <= 16 * cells and len(t) <= 30, (t, w, 16 * cells)
        b = b'\1' + t.encode('ascii') + b'\0'
        b += bytes(-len(b) % 4)
        assert q + len(b) <= SUBBUF, (hex(q), t)
        d[q - OVL:q - OVL + len(b)] = b
        first = (q - tab) // 4 + 1
        assert first != 0x2E
        q += len(b)
        m = -(-w // 16)
        d[off:off + 2 * cells + 1] = b''.join(bytes([first, k + 1]) for k in range(m)).ljust(2 * cells + 1, b'.')


def files():
    """-> {'/DIR/NAME': bytes} changed files, {'/PRG/ENG.BIN': bytes} new file"""
    E, adv = eng()
    m = rd('SLPS_009.20')
    patch(m, 0x8000F800, STUB, """
        addiu sp, sp, -0x18
        sw ra, 0x10(sp)
        jal 0x80018D90       # the call we replaced
        nop
        la a0, nm
        li a1, %d
        jal 0x80014D60       # the game's own file loader
        nop
        la a0, nv
        li a1, 0x8006A758
        jal 0x80014D60       # the voice subtitles (tools/voicesubs.py)
        nop
        lw ra, 0x10(sp)
        nop
        jr ra
        addiu sp, sp, 0x18
    nm: .word 0x5C475250, 0x2E474E45, 0x004E4942
    nv: .word 0x5C475250, 0x42555356, 0x4E49422E, 0x00000000
        """ % ENG, 144)                                  # "PRG\\ENG.BIN"
    assert struct.unpack_from('<I', m, 0x80012528 - 0x8000F800)[0] == 0x0C000000 | (0x80018D90 & 0xFFFFFFF) >> 2
    patch(m, 0x8000F800, 0x80012528, 'jal %d' % STUB, 4)
    s = rd('PRG/SUB2D.BIN')
    patch(s, OVL, 0x8008B95C, 'j %d\nnop' % ENG, 8)
    for n, (off, step, lst) in enumerate(LISTS):
        names(s, off, step, lst, 0x8000 | n << 12)
    p = rd('PRG/PRG2D.BIN')
    patch(p, OVL, 0x800A4C84, 'j %d\nnop' % (ENG + 8), 8)   # both replaced instructions are redone in map/old
    patch(p, OVL, 0x8009F804, """
        lbu a1, 4(s0)
        move a0, fp
        beq a1, zero, 0x8009F860
        addiu a1, a1, 0x3E0
        addiu fp, fp, 1
        lh a2, 0xB8(sp)
        lh a3, 0xC0(sp)
        sra v0, s1, 16
        sw v0, 0x10(sp)
        li v0, 8
        sw v0, 0x14(sp)
        jal 0x800A382C
        sw zero, 0x18(sp)
        lbu v0, 4(s0)
        la v1, ADV
        addu v1, v1, v0
        lbu v0, 0(v1)
        addiu s0, s0, 1
        sll v0, v0, 16
        b 0x8009F804
        addu s1, s1, v0
        """, 0x8009F860 - 0x8009F804, dict(ADV=adv - 32))
    patch(p, OVL, 0x8009F9A4, '''
        lbu a1, 4(s0)
        move a0, fp
        beq a1, zero, 0x8009FA08
        addiu a1, a1, 0x3E0
        addiu fp, fp, 1
        lh a2, 0xB8(sp)
        lh a3, 0xC0(sp)
        sra v0, s1, 16
        sw v0, 0x10(sp)
        li v0, 8
        sw v0, 0x14(sp)
        jal 0x800A382C
        sw zero, 0x18(sp)
        lbu v0, 4(s0)
        la v1, ADV
        addu v1, v1, v0
        lbu v0, 0(v1)
        addiu s0, s0, 1
        sll v0, v0, 16
        b 0x8009F9A4
        addu s1, s1, v0
        ''', 0x8009FA08 - 0x8009F9A4, dict(ADV=adv - 32))
    patch(p, OVL, 0x800A2F64, '''
        lbu a1, 4(s2)
        move a0, fp
        beq a1, zero, 0x800A2FD4
        addiu a1, a1, 0x3E0
        addiu fp, fp, 1
        sra a2, s3, 16
        sra a3, s0, 16
        sw s1, 0x10(sp)
        sw zero, 0x14(sp)
        jal 0x800A382C
        sw zero, 0x18(sp)
        lbu v0, 4(s2)
        la v1, ADV
        addu v1, v1, v0
        lbu v0, 0(v1)
        addiu s2, s2, 1
        b 0x800A2F64
        addu s1, s1, v0
        ''', 0x800A2FD4 - 0x800A2F64, dict(ADV=adv - 32))
    names(p, 0x7B238, 22, UNITS, 0x8000)
    names(p, 0x7A984, 16, PILOTS, 0xA000)
    F = font()
    w = lambda t: sum(F[ord(c) - 32][0] for c in t)
    for k, ls in MSGS.items():
        a = 0x800ECEF8 - OVL + 6 * k
        _, n, first = struct.unpack_from('<3H', p, a)
        assert len(ls) <= n and all(len(t) <= 30 and w(t) <= 188 for t in ls), ls
        struct.pack_into('<2H', p, a, (max(map(w, ls)) + 15) // 16, len(ls))
        for i, t in enumerate(ls):
            o = 0x800EC450 - OVL + 31 * (first + i)
            p[o:o + 31] = t.encode('ascii').ljust(31, b'\0')
    patch(p, OVL, 0x800877A8, 'jal %d' % (ENG + 16), 4)     # was the 16 pixel Japanese line drawer
    smalls(p, *SMALLS[0][1:])
    smalls(s, *SMALLS[1][1:])
    g = rd('DATA/FONT.BIN')
    blankcell(g, 0x80D0)
    bigblank(g)
    p3 = rd('PRG/PRG3D.BIN')
    # battle screen, short names: cell of a small letter. The game knew only A-P, S, digits and kana; now also Q-Z and '.'
    patch(p3, OVL, 0x8009EAA8, '''
        slti at, v1, 0x44
        beq at, zero, kana
        slti at, v1, 0xA4
        sll v0, v1, 1
        addiu v0, v0, -0x66
        j 0x8009EB20
        addiu v1, zero, 0x98
    kana: beq at, zero, caps
        addiu at, zero, 179
        addiu v1, v1, -0x44
        andi v0, v1, 31
        sll v0, v0, 1
        srl v1, v1, 5
        sll v1, v1, 3
        j 0x8009EB20
        addiu v1, v1, 0xE8
    caps: beq v1, at, dot
        addiu v0, v1, -0xA4
        sll v0, v0, 1
        addiu v0, v0, 10
        j 0x8009EB20
        addiu v1, zero, 0x90
    dot: addiu v0, zero, 42
        j 0x8009EB20
        addiu v1, zero, 0x98
        ''', 0x8009EB20 - 0x8009EAA8)
    f = rd('DATA/WINDOW.BIN')
    a = 0xFBDC
    blankcell(f, a)
    q = a + 8 + struct.unpack_from('<I', f, a + 8)[0]
    assert struct.unpack_from('<4H', f, q + 4) == (704, 0, 64, 256)
    q += 12
    f[q + 232 * 128:q + 248 * 128] = bytes(16 * 128)
    for y in range(248, 256):
        f[q + y * 128:q + y * 128 + 64] = bytes(64)
    F = font()
    for c in sorted(set(''.join(UNITS + PILOTS))):
        (u, v), (_, rows) = layout()[ord(c) - 32], F[ord(c) - 32]
        for y, b in enumerate(rows):
            for x in range(16):
                if b >> (15 - x) & 1:
                    f[q + (v + y) * 128 + (u + x) // 2] |= 1 << 4 * ((u + x) & 1)
    import narration
    q3 = rd('PRG/PARALLEL.BIN')
    narration.patch(q3, adv - len(font()) * 24, adv, lambda t: sum(font()[ord(c) - 32][0] for c in t))
    prompts(s, adv)
    import savetext
    sv, st = rd('PRG/SAVE.BIN'), rd('SAVE/SAVEFONT.BIN')
    savetext.patch(sv, st, lambda c: font()[ord(c) - 32][0], assemble, adv - len(font()) * 24, adv)
    ch = {'/PRG/SAVE.BIN': bytes(sv), '/SAVE/SAVEFONT.BIN': bytes(st), '/SLPS_009.20': bytes(m), '/PRG/PARALLEL.BIN': bytes(q3), '/PRG/SUB2D.BIN': bytes(s), '/PRG/PRG2D.BIN': bytes(p), '/PRG/PRG3D.BIN': bytes(p3),
            '/DATA/WINDOW.BIN': bytes(f), '/DATA/FONT.BIN': bytes(g)}
    for k, v in ch.items():                                 # we only change bytes in place: same size as the original
        assert len(v) == len(rd(k[1:])), (k, len(v))
    return ch, {'/PRG/ENG.BIN': E}


if __name__ == '__main__':
    ch, new = files()
    print({k: len(v) for k, v in {**ch, **new}.items()})
    F = font()
    w = lambda t: sum(F[ord(c) - 32][0] for c in t)
    print('widest unit', max((w(t), t) for t in UNITS), 'stage', max((w(t), t) for t in STAGES))
