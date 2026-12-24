"""English narrations (script/parallel.py) for PRG/PARALLEL.BIN: patch(d, a_bits, a_adv) changes the file in place.
The game types a text letter by letter into video memory (0x80080F38; returns how many bytes it used, two per Japanese letter). ASCII letters go to our
routine, put over the unused routine 0x80081294: two narrow letters per call. '^' = jump to the shared ending (14 empty lines, end mark)."""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'script')]
from mipsasm import assemble
from parallel import N
BASE, TABLE, FIRST, LAST = 0x8007E7C4, 0x7BDC, 4, 0x1BA7
ROOM = 0x80081294, 0x80081518
CODE = """
    let: lbu t0, 0(s3)
        addiu at, zero, 0x5E
        beq t0, at, tail
        addiu s1, zero, 2
    next: la t9, state
        la t1, 0x80088624
        lhu s0, 0(t1)            # x in words
        addiu at, zero, 0x140
        bne s0, at, draw
        addiu t2, zero, 2        # a new line starts 2 pixels in
        sw t2, 0(t9)
        sw zero, 4(t9)
        sw zero, 8(t9)
        sw zero, 12(t9)
        sw zero, 16(t9)
        sw zero, 20(t9)
        sw zero, 24(t9)
    draw: addiu t0, t0, -32
        la t1, ADV
        addu t1, t1, t0
        lbu t8, 0(t1)            # advance
        lw t7, 0(t9)             # first pixel inside the word (0-3)
        sll t1, t0, 4
        sll t0, t0, 3
        addu t1, t1, t0
        la t0, BITS
        addu t5, t0, t1
        addu s5, t7, t8
        andi v0, s5, 3
        sw v0, 0(t9)
        srl s5, s5, 2            # words to go on
        addiu t9, t9, 4
        addiu a1, sp, 0x10
        move a2, a1
        addiu a3, zero, 12
    row: lhu t6, 0(t5)
        lhu v0, 0(t9)
        sw zero, 4(a2)
        sw v0, 0(a2)             # what the letter before left in this word
        move t0, t7
    pix: andi t1, t6, 0x8000
        beq t1, zero, skip
        srl t2, t0, 2
        sll t2, t2, 1
        addu t2, t2, a2
        andi t3, t0, 3
        sll t3, t3, 2
        sllv t3, s4, t3
        lhu t4, 0(t2)
        nop
        or t4, t4, t3
        sh t4, 0(t2)
    skip: sll t6, t6, 1
        andi t6, t6, 0xFFFF
        bne t6, zero, pix
        addiu t0, t0, 1
        sll t1, s5, 1
        addu t1, t1, a2
        lhu t1, 0(t1)
        addiu t5, t5, 2
        sh t1, 0(t9)
        addiu t9, t9, 2
        addiu a3, a3, -1
        bne a3, zero, row
        addiu a2, a2, 8
        la t1, 0x80088626
        lbu t0, 0(t1)
        addiu t2, zero, 4
        addiu t0, t0, 2
        andi t0, t0, 0xFF        # the lines go round in 256 rows
        sh s0, 0x90(sp)
        sh t0, 0x92(sp)
        sh t2, 0x94(sp)
        addiu t3, zero, 256
        subu t3, t3, t0
        slti at, t3, 12
        bne at, zero, part
        sh t3, 0x96(sp)
        addiu t3, zero, 12
        sh t3, 0x96(sp)
    part: jal 0x80023B88
        addiu a0, sp, 0x90
        jal 0x800238C4
        move a0, zero
        lhu t3, 0x96(sp)
        addiu t0, zero, 12
        subu t0, t0, t3
        beq t0, zero, whole
        sll t3, t3, 3
        sh zero, 0x92(sp)
        sh t0, 0x96(sp)
        addiu a1, sp, 0x10
        addu a1, a1, t3
        jal 0x80023B88
        addiu a0, sp, 0x90
        jal 0x800238C4
        move a0, zero
    whole: la t1, 0x80088624
        addu s0, s0, s5
        sh s0, 0(t1)
        addiu s2, s2, 1
        addiu s1, s1, -1
        beq s1, zero, out
        addiu s3, s3, 1
        lbu t0, 0(s3)
        addiu at, zero, 0x5E
        beq t0, at, out
        sltiu at, t0, 0x20
        bne at, zero, out
        addiu at, zero, 0x25
        bne t0, at, next
        nop
    out: j 0x80081264
        nop
    tail: la v0, TAIL
        j 0x80081264
        subu s2, v0, s3
        nop
    state: .space 28
"""

# Place names and titles: drawn from two-byte letters, 16 pixels each, all through 0x8008151C (letter, buffer, letter colour, background).
# Now a "letter" is: phrase number, slice number + 1; the routine draws that 16 pixel slice of an English phrase.
SLICES = 0x8008151C, 0x800816EC
SLICE = """
        lbu t0, 0(a0)            # phrase, 1...
        lbu t7, 1(a0)            # slice + 1
        sll t0, t0, 4
        la t1, PHRASE
        addu t9, t1, t0          # x of the first letter, then the text
        addiu t7, t7, -1
        sll t7, t7, 4            # first pixel of the slice
        sll t0, a3, 4
        or t0, t0, a3
        sll t1, t0, 8
        or t0, t0, t1
        sll t1, t0, 16
        or t0, t0, t1            # background colour in all 8 pixels
        addiu t1, a1, 128
        move t2, a1
        sw zero, 0(t2)
        sw zero, 4(t2)
    fill: addiu t2, t2, 8
        beq t2, t1, text
        nop
        sw t0, 0(t2)
        b fill
        sw t0, 4(t2)
    text: lbu t8, 0(t9)
        xor a3, a2, a3           # turns the background into the letter colour
    char: lbu t0, 1(t9)
        addiu t9, t9, 1
        beq t0, zero, done
        addiu t0, t0, -32
        la t1, ADV
        addu t1, t1, t0
        lbu a0, 0(t1)
        sll t1, t0, 4
        sll t0, t0, 3
        addu t1, t1, t0
        la t0, BITS
        addu t5, t0, t1
        addiu t2, a1, 16         # row 2
        addiu t3, zero, 12
    row: lhu t6, 0(t5)
        subu t0, t8, t7
    pix: andi t1, t6, 0x8000
        beq t1, zero, skip
        sltiu at, t0, 16
        beq at, zero, skip
        srl t1, t0, 1
        addu t1, t1, t2
        andi t4, t0, 1
        sll t4, t4, 2
        sllv t4, a3, t4
        lbu v0, 0(t1)
        nop
        xor v0, v0, t4
        sb v0, 0(t1)
    skip: sll t6, t6, 1
        andi t6, t6, 0xFFFF
        bne t6, zero, pix
        addiu t0, t0, 1
        addiu t5, t5, 2
        addiu t3, t3, -1
        bne t3, zero, row
        addiu t2, t2, 8
        b char
        addu t8, t8, a0
    done: jr ra
        move v0, a1
"""
# file offset, record size, cells before, cells of the phrase, cells after, first pixel (None = middle), English (14 letters at most)
PLACES = [(0x7D0C, 30, 6, 3, 6, None, 'Earth'), (0x7D2A, 30, 6, 3, 6, None, 'Space'), (0x7D48, 30, 0, 8, 7, 2, 'Please choose.'),
          (0x7FF0, 20, 0, 6, 0, 2, 'East Asia'), (0x8004, 20, 0, 7, 0, 2, 'Southeast Asia'), (0x8018, 20, 0, 5, 0, 2, 'India'),
          (0x802C, 19, 0, 9, 0, 2, 'Australia'), (0x8040, 20, 0, 8, 0, 2, 'A Baoa Qu'), (0x8054, 20, 0, 4, 0, 2, 'Granada')]


def places(d, at, room, width):
    """phrases at file offset `at` (16 bytes each), records, drawing routine"""
    assert 16 * len(PLACES) <= room, (16 * len(PLACES), room)
    for i, (off, size, a, n, b, x, t) in enumerate(PLACES):
        w = width(t)
        x = (n * 16 - w) // 2 if x is None else x
        assert len(t) <= 14 and x + w <= n * 16, (t, w)
        d[at + 16 * i:at + 16 * i + 16] = (bytes([x]) + t.encode('ascii')).ljust(16, b'\0')
        r = b'-' * a + b''.join(bytes([i + 1, k + 1]) for k in range(n)) + b'-' * b + b'!'
        assert len(r) <= size, t
        d[off:off + size] = r.ljust(size, b'\0')


def patch(d, a_bits, a_adv, width):
    texts, pos, where = b'', FIRST, {}
    end = b'%' * 14 + b'\n!\0'
    for i, t in N.items():
        assert not set('!%^') & set(t), i
        where[i] = FIRST + len(texts)
        texts += b'\n' + t.encode('ascii') + (b'\n' if t else b'') + (b'%' * 14 if i == 0 else b'') + b'^'
    tail = FIRST + len(texts)
    texts += end
    assert tail + len(end) <= LAST, (len(texts), LAST - FIRST)
    old = list(struct.unpack_from('<49I', d, TABLE))
    new = [BASE + where.get(i, where[24]) for i in range(49)]
    assert all(old[i] == old[24] for i in range(49) if i not in N)
    d[FIRST:LAST] = texts.ljust(LAST - FIRST, b'\0')
    struct.pack_into('<49I', d, TABLE, *new)
    at = FIRST + len(texts) + 3 & ~3
    places(d, at, LAST - at, width)
    code, _ = assemble(SLICE, SLICES[0], dict(ADV=a_adv, BITS=a_bits, PHRASE=BASE + at - 16))
    assert len(code) <= SLICES[1] - SLICES[0], len(code)
    d[SLICES[0] - BASE:SLICES[0] - BASE + len(code)] = code
    code, _ = assemble(CODE, ROOM[0], dict(ADV=a_adv, BITS=a_bits, TAIL=BASE + tail))
    assert len(code) <= ROOM[1] - ROOM[0], (len(code), ROOM[1] - ROOM[0])
    o = ROOM[0] - BASE
    d[o:o + len(code)] = code
    j, _ = assemble('j %d\nnop' % ROOM[0], 0x80081174, {})
    o = 0x80081174 - BASE
    assert d[o:o + 4] == bytes.fromhex('0980033c'), d[o:o + 4].hex()      # lui v1, 0x8009
    d[o:o + 8] = j
    return len(texts), len(code)
