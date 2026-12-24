r"""Subtitles for the voice clips (map scenes, battles, chronicle ...). NOTES.md "Voice subtitles".

PRG/VSUB.BIN (new file: code, font, battle lines) is loaded once at boot, after ENG.BIN, to BASE = 0x8006A758. Those 51208
bytes are the buffer of libgpu's kanji print functions (0x80022010 ...), which nothing in the game calls; they were zero
in all 116 memory dumps (work/refscan2.py, NOTES). No video memory: the letters are GPU rectangles (tools/subrender.py).
Hooks in the program:
  PlayVoice 0x8001B200, PrepareVoice 0x8001B294   jal 0x8001B300 -> PLAY   finds the clip's texts; Play starts at once
  StartVoice 0x8001B4B8                           jal 0x8001BB0C -> START  a prepared clip starts
  StopVoice 0x8001B1BC                            jal 0x8001BD70 -> STOP
  GsDrawOt 0x80029040                             jal DrawOTag   -> DRAW   the game's list, then ours on top
Story lines: PRG/VS1.BIN ... (one group of voice files each) are read into GBUF by PLAY when a clip of another group starts;
the game itself looks up the voice file on the disc at that moment, so the drive is free.
Time = the vertical blank counter (0x8004C3B8), length = the game's own clip table (0x80048138, 1/100 s, + 0.8 s).
Text: script/voices/*.tsv   clip <TAB> start <TAB> end <TAB> japanese <TAB> english   ('-' = no subtitle; several rows =
cards one after another; only the start of the 2nd ... card is used, to 1/4 s).   python -X utf8 tools/voicesubs.py = check + sizes
"""
import glob
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
import subfont
import subrender
from mipsasm import assemble

BASE, END = 0x8006A758, 0x80076F60
SCREEN_W, LH = 320, 12
BOTTOM = 214                       # bottom of the box
PADX, PADT, PADB = 5, 2, 3
MAXW = 288                         # TV-safe
PKTSIZE = 0x1E00
RESIDENT = ['90%02d' % n for n in range(1, 27)]
NAMES, LENS = 0x80047FC4, 0x80048138
MAINB = 0x8000F800
TEST = os.environ.get('YM_SUBTEST')   # every clip without a text shows its number

ASM = r"""
BASE:
    .word 0x42535356
PLAY:                         # (2, file, clip, 0 = play / 1 = prepare) as 0x8001B300
    addiu sp, sp, -0x30
    sw ra, 0x28(sp)
    sw a3, 0x24(sp)
    sw a0, 0x18(sp)
    sw a1, 0x1C(sp)
    sw a2, 0x20(sp)
    lui t9, %hi(BASE)
    addiu t9, t9, %lo(BASE)
    sw zero, ACT-BASE(t9)
    addu t0, t9, a1           # this voice file's group of texts: 0 = always in memory, else file PRG/VSn.BIN
    lbu t1, GRP-BASE(t0)
    lw t2, CURG-BASE(t9)
    beq t1, zero, PL_0
    nop
    beq t1, t2, PL_0
    nop
    sw t1, CURG-BASE(t9)
    sw zero, SHOWN-BASE(t9)
    addiu t1, t1, 0x30
    sb t1, GDIGIT-BASE(t9)
    addiu a0, t9, GNAME-BASE
    lui a1, %hi(GBUF)
    jal 0x80014D60            # the game's own loader (name, address), waits until read
    addiu a1, a1, %lo(GBUF)
    lui t9, %hi(BASE)
    addiu t9, t9, %lo(BASE)
    lw a0, 0x18(sp)
    lw a1, 0x1C(sp)
    lw a2, 0x20(sp)
    lw a3, 0x24(sp)           # play / prepare: the loader changes it (without this the first clip of a group stayed silent)
PL_0:
    sll t0, a1, 1
    addu t0, t0, t9
    lhu t0, FILES-BASE(t0)    # this file's texts: clip | cards-1 << 5 [, cards-1], text 0 [, time, text 0 ...] ... 0xFF
    li t8, 0xFF
    addu t0, t0, t9
PL_1:
    lbu t1, 0(t0)
    addiu t0, t0, 1
    beq t1, t8, PL_NONE
    andi t2, t1, 31
    srl t1, t1, 5
    addiu t3, t1, -7
    bne t3, zero, PL_3        # 7 = the number of cards - 1 is in the next byte
    nop
    lbu t1, 0(t0)
    addiu t0, t0, 1
PL_3:
    beq t2, a2, PL_HIT
    addiu t3, t1, 1           # texts to skip
PL_2:
    lbu t2, 0(t0)
    addiu t0, t0, 1
    bne t2, zero, PL_2
    nop
    addiu t3, t3, -1
    bne t3, zero, PL_2
    addiu t0, t0, 1           # over the next text's time
    b PL_1
    addiu t0, t0, -1          # there was none after the last
PL_NONE:
    b PL_GO
    move t0, zero
PL_HIT:
    sw t1, NMORE-BASE(t9)
    sll t2, a1, 7
    sll t3, a2, 2
    addu t2, t2, t3
    lui t3, %hi(LENS)
    addu t2, t2, t3
    lh t2, %lo(LENS)(t2)      # 1/100 s
    nop
    addiu t2, t2, 80
    sll t3, t2, 4
    subu t3, t3, t2
    sll t3, t3, 2             # * 60
    li t2, 100
    divu t3, t2
    mflo t3
    sw t3, DUR-BASE(t9)
PL_GO:
    sw t0, TEXT-BASE(t9)
    jal 0x8001B300
    nop
    lw a3, 0x24(sp)
    nop
    bne a3, zero, PL_RET
    nop
    jal ACTIVE
    nop
PL_RET:
    lw ra, 0x28(sp)
    nop
    jr ra
    addiu sp, sp, 0x30

ACTIVE:
    lui t9, %hi(BASE)
    addiu t9, t9, %lo(BASE)
    lui t1, %hi(0x8004C3B8)
    lw t1, %lo(0x8004C3B8)(t1)
    lw t0, TEXT-BASE(t9)
    sw t1, T0-BASE(t9)
    jr ra
    sw t0, ACT-BASE(t9)       # text in use, 0 = none

START:                        # as 0x8001BB0C(6, ...)
    addiu sp, sp, -0x18
    sw ra, 0x10(sp)
    jal 0x8001BB0C
    nop
    jal ACTIVE
    nop
    lw ra, 0x10(sp)
    nop
    jr ra
    addiu sp, sp, 0x18

STOP:
    lui t9, %hi(ACT)
    j 0x8001BD70
    sw zero, %lo(ACT)(t9)

DRAW:                         # a0 = the game's list
    addiu sp, sp, -0x40
    sw ra, 0x38(sp)
    sw s7, 0x34(sp)
    jal 0x80023EC4            # DrawOTag
    nop
    lui s7, %hi(BASE)
    addiu s7, s7, %lo(BASE)
    lw t0, ACT-BASE(s7)       # text, or 0
    lui t1, %hi(0x8004C3B8)
    beq t0, zero, DR_RET
    nop
    lw t1, %lo(0x8004C3B8)(t1)
    lw t2, T0-BASE(s7)
    lw t3, DUR-BASE(s7)
    subu t1, t1, t2           # blanks since the start
    sltu t2, t1, t3
    beq t2, zero, DR_OFF
    nop
    lw t4, NMORE-BASE(s7)
    nop
DR_1:                         # the card for this moment
    beq t4, zero, DR_3
    move t5, t0
DR_2:
    lbu t6, 0(t5)
    addiu t5, t5, 1
    bne t6, zero, DR_2
    nop
    lbu t6, 0(t5)             # start of the next card, 1/4 s
    addiu t5, t5, 1
    sll t7, t6, 4
    subu t6, t7, t6
    sltu t6, t1, t6
    bne t6, zero, DR_3
    addiu t4, t4, -1
    b DR_1
    move t0, t5
DR_3:
    lbu t1, 0(t0)
    nop
    beq t1, zero, DR_RET      # an empty card
    nop
    lw t1, SHOWN-BASE(s7)
    nop
    beq t0, t1, DR_GO
    nop
    sw t0, SHOWN-BASE(s7)
    sw s0, 0x10(sp)
    sw s1, 0x14(sp)
    sw s2, 0x18(sp)
    sw s3, 0x1C(sp)
    sw s4, 0x20(sp)
    sw s5, 0x24(sp)
    sw s6, 0x28(sp)
    jal 0x800238C4            # DrawSync(0): the last frame's list may still be read
    move a0, zero
    lw a0, SHOWN-BASE(s7)
    jal RENDER
    nop
    lw s0, 0x10(sp)
    lw s1, 0x14(sp)
    lw s2, 0x18(sp)
    lw s3, 0x1C(sp)
    lw s4, 0x20(sp)
    lw s5, 0x24(sp)
    lw s6, 0x28(sp)
DR_GO:                        # whole picture of the buffer being drawn: area + origin from libgpu's copy of the DRAWENV
    lw t9, FLIP-BASE(s7)
    lui t1, 0x8005
    xori t9, t9, 16
    sw t9, FLIP-BASE(s7)
    addu a0, s7, t9
    addiu a0, a0, ENVP-BASE
    lhu t2, -0x2E88(t1)       # 0x8004D178: x, y, w, h
    lhu t3, -0x2E86(t1)
    lhu t4, -0x2E84(t1)
    lhu t5, -0x2E82(t1)
    sll t6, t3, 10
    or t6, t6, t2
    lui t7, 0xE300
    or t6, t6, t7
    sw t6, 4(a0)
    addu t4, t4, t2
    addiu t4, t4, -1
    addu t5, t5, t3
    addiu t5, t5, -1
    sll t5, t5, 10
    or t5, t5, t4
    lui t7, 0xE400
    or t5, t5, t7
    sw t5, 8(a0)
    sll t3, t3, 11
    or t3, t3, t2
    lui t7, 0xE500
    or t3, t3, t7
    sw t3, 12(a0)
    lui t6, %hi(PKTTAG)
    addiu t6, t6, %lo(PKTTAG)
    jal 0x80023EC4
    sw t6, 0(a0)
    b DR_RET
    nop
DR_OFF:
    sw zero, ACT-BASE(s7)
DR_RET:
    lw ra, 0x38(sp)
    lw s7, 0x34(sp)
    jr ra
    addiu sp, sp, 0x40
"""

VARS = r"""
    .align 2
ACT:
    .word 0
TEXT:
    .word 0
NMORE:
    .word 0
T0:
    .word 0
DUR:
    .word 0
SHOWN:
    .word 0
FLIP:
    .word 0
BOTV:
    .word BOTPB
ENVP:
    .space 32
CURG:
    .word 0
GNAME:
    .word 0x5C475250          # PRG\\VS0.BIN
    .half 0x5356
GDIGIT:
    .byte 0x30
    .byte 0x2E
    .word 0x004E4942
"""


def main_exe():
    return open(os.path.join(paths.ROOT, 'work', 'disc', 'SLPS_009.20'), 'rb').read()


def clips(m=None):
    """-> {'0101_c00': (file number, clip, seconds)} for every clip the program knows"""
    m = m or main_exe()
    out = {}
    for f, p in enumerate(struct.unpack_from('<93I', m, NAMES - MAINB)):
        if not MAINB <= p < MAINB + len(m):
            continue
        n = m[p - MAINB:p - MAINB + 20].split(b'\0')[0].decode('ascii', 'replace')
        g = re.search(r'(\w+)\.STR', n)
        for c in range(32) if g else ():
            out['%s_c%02d' % (g[1], c)] = (f, c, struct.unpack_from('<h', m, LENS - MAINB + 128 * f + 4 * c)[0] / 100)
    return out


def load():
    out = {}
    for p in sorted(glob.glob(os.path.join(paths.ROOT, 'script', 'voices', '*.tsv'))):
        for n, ln in enumerate(open(p, encoding='utf-8-sig')):
            f = ln.rstrip('\r\n').split('\t')
            if ln.startswith('#') or not ln.strip() or f[0] == 'clip':
                continue
            assert len(f) == 5, (p, n + 1, ln)
            out.setdefault(f[0], []).append((float(f[1] or 0), float(f[2] or 0), f[4].strip()))
    return out


def wrap(text):
    best = [text]
    if '|' in text:
        best = [t.strip() for t in text.split('|')]
    elif subfont.width(text, False) > MAXW:
        ws = text.split()
        c = [(max(subfont.width(' '.join(ws[:i]), False), subfont.width(' '.join(ws[i:]), False)), i) for i in range(1, len(ws))]
        w, i = min(c)
        best = [' '.join(ws[:i]), ' '.join(ws[i:])]
    assert len(best) <= 2 and all(subfont.width(t, False) <= MAXW for t in best), ('too long for two lines', text)
    assert all(32 <= ord(c) < 127 for t in best for c in t), ('letter not in the font', text)
    return best


def pack(texts):
    """byte-pair packing: codes 128-255 = two codes -> (table, packed texts)"""
    seqs, table = [bytes(t) for t in texts], []
    from collections import Counter
    for code in range(128, 256):
        cnt = Counter()
        for s in seqs:
            cnt.update(zip(s, s[1:]))
        if not cnt:
            break
        (a, b), n = cnt.most_common(1)[0]
        if n < 3:
            break
        table.append((a, b))
        seqs = [s.replace(bytes((a, b)), bytes((code,))) for s in seqs]
    t = bytearray(256)
    for k, (a, b) in enumerate(table):
        t[2 * k], t[2 * k + 1] = a, b
    return bytes(t), seqs


def block(text=None):
    """-> (VSUB.BIN, labels, statistics)"""
    text = load() if text is None else text
    info = clips()
    if TEST:
        for k, (f, c, s) in info.items():
            if s > 0:
                text.setdefault(k, [(0, 0, k)])
    assert not set(text) - set(info), sorted(set(text) - set(info))[:9]
    items, texts = {}, []
    for k, rows in text.items():
        f, c, sec = info[k]
        rows = [(s, '' if e == '-' else e) for s, _, e in rows]
        if not any(e for _, e in rows):
            continue
        if rows[0][0] > 0.4:                                    # nothing before the first words
            rows.insert(0, (0, ''))
        assert len(rows) <= 64, ('too many cards', k)
        l = []
        for n, (s, e) in enumerate(rows):
            assert not n or s > rows[n - 1][0], ('order', k)
            assert s < 63, ('time', k)
            l.append((max(1, round(s * 4)), len(texts)))
            texts.append('\n'.join(wrap(e)).encode() if e else b'')
        items.setdefault(f, []).append((c, l))
    pairs, seqs = pack(texts)
    nf = max([f for f, _, _ in info.values()]) + 1
    name = {f: k[:4] for k, (f, c, _) in info.items()}
    chunk = {}
    for f in items:
        body = bytearray()
        for c, l in items[f]:
            body += bytes([c | min(7, len(l) - 1) << 5]) + (bytes([len(l) - 1]) if len(l) > 7 else b'')
            for n, (t, i) in enumerate(l):
                body += (bytes([t]) if n else b'') + seqs[i] + b'\0'
        chunk[f] = bytes(body) + b'\xff'
    font = subfont.blob(False)
    ext = dict(SCREEN_W=SCREEN_W, BOTPB=BOTTOM - PADB, MPADX=-PADX, PADX2=2 * PADX, MPADT=-PADT, PADTB=PADT + PADB, LH=LH, LENS=LENS)
    names = ['FILES', 'GRP', 'PAIRS', 'FONT', 'TXT', 'DSTK', 'LWID', 'PKT', 'PKTEND', 'BODY', 'PKTTAG', 'GBUF']
    src = ASM + subrender.RENDER_ASM + VARS
    code = assemble(src, BASE, dict(ext, **{n: BASE + 0x4000 for n in names}))[0]
    lab, a = {}, BASE + len(code) + 3 & ~3
    keep = [f for f in sorted(chunk) if name[f] in RESIDENT]           # battle lines: always in memory
    body = bytearray(b'\xff')
    tab, grp = [0] * nf, [0] * nf
    for f in keep:
        tab[f] = len(body)
        body += chunk[f]
    parts = [('FILES', 2 * nf + 2), ('GRP', nf + 3), ('PAIRS', 256), ('FONT', len(font) + 3), ('TXT', 256), ('DSTK', 128), ('LWID', 32), ('PKT', PKTSIZE), ('BODY', len(body) + 3)]
    for n, l in parts:
        lab[n] = a
        a = a + l & ~3
    lab['GBUF'] = a
    room = (END - a) // 2048 * 2048
    assert room >= 0, 'does not fit: %d bytes too many' % (a - END)
    tab = [lab['BODY'] - BASE + t for t in tab]
    groups = []
    for f in sorted(set(chunk) - set(keep)):                            # story lines: groups in the order of the files
        assert len(chunk[f]) <= room, ('no room', name[f], len(chunk[f]), room)
        if not groups or len(groups[-1]) + len(chunk[f]) > room:
            groups.append(bytearray())
        tab[f], grp[f] = lab['GBUF'] - BASE + len(groups[-1]), len(groups)
        groups[-1] += chunk[f]
    assert len(groups) <= 9
    lab['PKTEND'] = lab['BODY'] - 16
    lab['PKTTAG'] = 0x03000000 | lab['PKT'] & 0xFFFFFF
    code2, sym = assemble(src, BASE, dict(ext, **lab))
    assert len(code2) == len(code)
    out = bytearray(a - BASE)
    out[:len(code2)] = code2
    for n, b in (('FILES', b''.join(struct.pack('<H', t) for t in tab)), ('GRP', bytes(grp)), ('PAIRS', pairs), ('FONT', font), ('BODY', body)):
        out[lab[n] - BASE:lab[n] - BASE + len(b)] = b
    assert lab['BODY'] - BASE < 0x8000 and END - BASE < 0x10000
    return bytes(out), sym, dict(clips=sum(map(len, items.values())), code=len(code2), resident=len(body), texts=sum(map(len, chunk.values())),
                                 room=room, groups=[len(g) for g in groups], files={n + 1: [name[f] for f in range(nf) if grp[f] == n + 1] for n in range(len(groups))}), [bytes(g) for g in groups]


HOOKS = [(0x8001B200, 0x8001B300, 'PLAY'), (0x8001B294, 0x8001B300, 'PLAY'), (0x8001B4B8, 0x8001BB0C, 'START'),
         (0x8001B1BC, 0x8001BD70, 'STOP'), (0x80029040, 0x80023EC4, 'DRAW')]


def patch(m):
    """m = the program (bytearray) -> new files; adds the hooks"""
    b, sym, st, groups = block()
    for a, old, new in HOOKS:
        assert struct.unpack_from('<I', m, a - MAINB)[0] == 0x0C000000 | (old & 0xFFFFFFF) >> 2, hex(a)
        struct.pack_into('<I', m, a - MAINB, 0x0C000000 | (sym[new] & 0xFFFFFFF) >> 2)
    new = {'/PRG/VSUB.BIN': b}
    new.update({'/PRG/VS%d.BIN' % (n + 1): g for n, g in enumerate(groups)})
    return new, st


if __name__ == '__main__':
    b, sym, st, groups = block()
    print(len(b), st)
