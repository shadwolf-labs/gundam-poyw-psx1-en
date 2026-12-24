"""The ending's staff roll pictures (BIN/STAFF.BIN, STAFF2.BIN). NOTES.md "Staff roll".
Blocks of 16000 bytes: u32 unpacked size, then flag bytes (lowest bit first, 1 = one byte as is, 0 = u16: distance << 5 |
length - 3; before the start counts as zeros). Unpacker in the game: ENDING.BIN 0x80084968. Unpacked = a TIM, 640 x 256, 16 colours."""
import struct


def unpack(b):
    n, p, out, f = struct.unpack_from('<I', b)[0], 4, bytearray(), 0
    while len(out) < n:
        if not f & 0x100:
            f = b[p] | 0xFF00
            p += 1
        if f & 1:
            out.append(b[p]); p += 1
        else:
            v = b[p] | b[p + 1] << 8
            p += 2
            d = v >> 5
            for _ in range((v & 31) + 3):
                out.append(out[-d] if d <= len(out) and d else 0)
        f >>= 1
    return bytes(out[:n]), p


def pack(d):
    """greedy with one step of looking ahead"""
    pos, items, i = {}, [], 0

    def find(i):
        best = (0, 0)
        for j in reversed(pos.get(d[i:i + 3], ())):
            if i - j > 2047:
                break
            l = 3
            while l < 34 and i + l < len(d) and d[j + l] == d[i + l]:
                l += 1
            if l > best[0]:
                best = (l, i - j)
                if l == 34:
                    break
        return best

    def add(i):
        l = pos.setdefault(d[i:i + 3], [])
        l.append(i)
        if len(l) > 400:
            del l[:200]
    while i < len(d):
        l, dist = find(i)
        if l >= 3:
            add(i)
            if l < 34 and find(i + 1)[0] > l:
                items.append(d[i:i + 1]); i += 1
                continue
            items.append(struct.pack('<H', dist << 5 | l - 3))
            for k in range(i + 1, i + l):
                add(k)
            i += l
        else:
            items.append(d[i:i + 1]); add(i); i += 1
    o = bytearray(struct.pack('<I', len(d)))
    for k in range(0, len(items), 8):
        g = items[k:k + 8]
        o.append(sum((len(x) == 1) << n for n, x in enumerate(g)))
        for x in g:
            o += x
    return bytes(o)


if __name__ == '__main__':
    import sys
    from PIL import Image
    for f in ('STAFF', 'STAFF2'):
        b = open('work/disc/BIN/%s.BIN' % f, 'rb').read()
        for i in range(1 if f == 'STAFF' else 0, len(b) // 16000):
            blk = b[16000 * i:16000 * i + 16000]
            u, e = unpack(blk)
            k = i if f == 'STAFF' else 19 + i
            cn = struct.unpack_from('<I', u, 8)[0]
            x, y, w, h = struct.unpack_from('<4H', u, 8 + cn + 4)
            cl = struct.unpack_from('<16H', u, 20)
            px = u[8 + cn + 12:]
            n = [v for c in px for v in (c & 15, c >> 4)]
            im = Image.new('RGB', (w * 4, h))
            im.putdata([((cl[v] & 31) << 3, (cl[v] >> 5 & 31) << 3, (cl[v] >> 10 & 31) << 3) for v in n[:w * 4 * h]])
            im.save('captures/staff_%02d.png' % k)
            if '-t' in sys.argv:
                q = pack(u)
                assert unpack(q)[0] == u
                print(k, w * 4, h, 'used', e, 'ours', len(q), end='; ')
