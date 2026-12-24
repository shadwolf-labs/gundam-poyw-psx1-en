"""Save screen: PRG/SAVE.BIN (message drawing) and SAVE/SAVEFONT.BIN (messages).
Messages stay lists of 16 bit values ended by 0, one per 16 pixels of width (the display code counts them); each now holds two ASCII bytes
(bytes under 32: move that many pixels - 8), and our loop at 0x8007F990 draws them with the letters of ENG.BIN, twice as wide (the screen is 640 wide)."""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'script')]
from save import S, STAGES, PSTAGES, PNUM, FORCES, NODATA
OVL, LOOP, LOOP_END, TAB = 0x8007E7C4, 0x8007F97C, 0x80080228, 0x800971B4
CODE_END = 0x8007FB60
CODE = """
        addiu sp, sp, -168         # 24: rectangle, 40: picture of one cell (64 x 16 x 4 bits)
        move s3, zero
    msg: addiu t0, zero, 72        # 72-74 are the file names
        bne s3, t0, m1
        nop
        addiu s3, zero, 75
    m1: la s5, 0x8019F000
        sll t0, s3, 1
        addu t0, t0, s5
        lhu t0, 0(t0)
        nop
        srl t0, t0, 1
        sll t0, t0, 1
        addu s5, s5, t0            # text
        move s2, zero              # cell
    cell: sll t0, s2, 1
        addu t0, t0, s5
        lhu t0, 0(t0)
        sll t7, s2, 4              # first pixel of the cell
        beq t0, zero, next
        addiu t2, sp, 40
        addiu t1, sp, 168
    clr: addiu t2, t2, 4
        bne t2, t1, clr
        sw zero, -4(t2)
        move t9, s5
        move t8, zero
    char: lbu t0, 0(t9)
        addiu t9, t9, 1
        beq t0, zero, put
        addiu t0, t0, -32
        bltz t0, move1
        nop
        la t1, ADV
        addu t1, t1, t0
        lbu a0, 0(t1)
        sll t1, t0, 4
        sll t0, t0, 3
        addu t1, t1, t0
        la t0, BITS
        addu t5, t0, t1
        addiu t2, sp, 56          # row 2
        addiu t3, zero, 12
    row: lhu t6, 0(t5)
        subu t0, t8, t7
    pix: andi t1, t6, 0x8000
        beq t1, zero, skip
        sltiu at, t0, 16
        beq at, zero, skip
        srl t1, t0, 1
        addu t1, t1, t2
        addiu t4, zero, 0x66       # two pixels of colour 6
        sb t4, 0(t1)
    skip: sll t6, t6, 1
        andi t6, t6, 0xFFFF
        bne t6, zero, pix
        addiu t0, t0, 2
        addiu t5, t5, 2
        addiu t3, t3, -1
        bne t3, zero, row
        addiu t2, t2, 8
        b char1
        nop
    move1: addiu a0, t0, 24     # 8 = stay
    char1: sll a0, a0, 1
        b char
        addu t8, t8, a0
    put: sll t0, s3, 3
        sll t1, s3, 1
        addu t0, t0, t1
        la t1, TAB
        addu t0, t0, t1
        lhu t1, 4(t0)              # texture page, u, v
        lhu t2, 6(t0)
        lhu t3, 8(t0)
        sll t1, t1, 6
        addiu t1, t1, -0x400
        srl t2, t2, 2
        addu t1, t1, t2
        andi t2, s2, 15
        sll t2, t2, 2
        addu t1, t1, t2
        sh t1, 0x18(sp)
        srl t2, s2, 4
        sll t2, t2, 4
        addu t3, t3, t2
        addiu t3, t3, 0x100
        sh t3, 0x1A(sp)
        addiu t0, zero, 4
        sh t0, 0x1C(sp)
        addiu t0, zero, 16
        sh t0, 0x1E(sp)
        addiu a0, sp, 0x18
        jal 0x80023B88
        addiu a1, sp, 40
        jal 0x800238C4
        move a0, zero
        b cell
        addiu s2, s2, 1
    next: addiu s3, s3, 1
        sltiu t0, s3, 89
        bne t0, zero, msg
        nop
        j DONE
        addiu sp, sp, 168
"""

def wide(t):
    """full width Shift-JIS values"""
    return [struct.unpack('>H', (chr(0x3000) if c == ' ' else chr(0x2019) if c == "'" else chr(ord(c) + 0xFEE0)).encode('cp932'))[0] for c in t]


def titles(prg):
    def rec(off, size, t, end):
        w = wide(t)
        assert len(w) <= (16 if size == 34 else 15), t
        old = struct.unpack_from('<%dH' % (size // 2), prg, off)
        assert 0xFFFF in old and all(v == 0xFFFF or v >= 0x8140 for v in old), hex(off)
        struct.pack_into('<%dH' % (size // 2), prg, off, *(w + [0xFFFF] * (size // 2 - len(w))))
    for i, t in enumerate(FORCES): rec(0x17CA8 + 32 * i, 32, t, 0)
    for i, t in enumerate(['%02d ' % (i + 1) + t for i, t in enumerate(STAGES)] + ['P%02d ' % n + t for n, t in zip(PNUM, PSTAGES)]):
        rec(0x17EA8 + 34 * i, 34, t, 0)
    w = wide(NODATA)                       # high byte first here
    assert prg[0x58:0x5A] == 'デ'.encode('cp932')
    struct.pack_into('>16H', prg, 0x58, *(w + [0x8140] * (16 - len(w))))


def cells(table):
    """free cells per message: up to the next message in the same texture row (never less than the old one)"""
    pos = {i: struct.unpack_from('<3H', table, 10 * i + 4) for i in range(89)}
    return pos


def patch(prg, txt, width, assemble, bits, adv):
    titles(prg)
    old = struct.unpack_from('<89H', txt)
    end = {p: min([q for q in old if q > p] + [len(txt)]) for p in old}
    n_old = [(end[p] - p) // 2 - 1 for p in old]
    pos = cells(prg[TAB - OVL:TAB - OVL + 890])
    out, ptr, seen = bytearray(178), [], {}
    for i in range(89):
        n = n_old[i]
        if i not in S:
            data = bytes(txt[old[i]:end[old[i]]])
        else:
            page, u, v = pos[i]
            room = n
            if n < 16:      # one row: free until the next message in the row
                room = max(n, min([(pos[k][1] - u) // 16 for k in pos if k != i and pos[k][0] == page and pos[k][2] == v and pos[k][1] > u] + [16 - u // 16]))
            t = S[i]
            mid = t.startswith('=')
            t = t.lstrip('=')
            w = sum(2 if c == '<' else -1 if c == '>' else width(c) for c in t) - 1    # the last letter's gap may fall off
            need = max(n if i in (4, 5, 6, 53, 54, 51, 52, 58, 59, 60) or n < 5 else 1, -(-w // 8))
            assert need <= room, 'save text %d %r: %d of %d cells' % (i, t, need, room)
            b = t.replace('<', '\x0a').replace('>', '\x07').encode('ascii')
            if mid and (need * 8 - w) // 2: b = bytes([8 + (need * 8 - w) // 2]) + b
            assert len(b) <= 2 * need, (i, t, len(b), need)
            data = b.ljust(2 * need, b'\x08') + b'\0\0'
        if data not in seen:
            seen[data] = len(out)
            out += data
        ptr.append(seen[data])
    assert len(out) <= len(txt), ('SAVEFONT', len(out), len(txt))
    struct.pack_into('<89H', out, 0, *ptr)
    txt[:] = out.ljust(len(txt), b'\0')
    base = dict(ADV=adv, BITS=bits, TAB=TAB, DONE=LOOP_END)
    code, _ = assemble(CODE, LOOP, base)
    assert len(code) <= CODE_END - LOOP, (len(code), CODE_END - LOOP)
    prg[LOOP - OVL:LOOP - OVL + len(code)] = code
    return len(out)
