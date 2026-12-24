"""Build a test disc: a NEW copy of the original data track with some files changed. The originals are only read.

  python -X utf8 tools/build_disc.py NAME      everything we have so far -> test_NAME/ (.bin + .cue)

- a file that keeps its sector count is written in place (rest of its last sector = zeros);
- a file that grew, and new files, go into the 150 empty sectors after the last file; the directory record is changed /
  added (at its place in the alphabet).
Changed sectors get a correct header, subheader and EDC/ECC; all others are copied as they are. The .cue uses the
original audio track from the project folder.
"""
import os, re, shutil, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from cdsector import fix_form1
from disc import Disc
SECTOR = 2352


def msf(lba):
    a = lba + 150
    bcd = lambda v: (v // 10) << 4 | v % 10
    return bytes((bcd(a // 4500), bcd(a // 75 % 60), bcd(a % 75), 2))


def sector(lba, data, last):
    s = bytearray(SECTOR)
    s[0:12] = b'\0' + b'\xff' * 10 + b'\0'
    s[12:16] = msf(lba)
    s[16:24] = bytes((0, 0, 0x89 if last else 8, 0)) * 2
    s[24:24 + len(data)] = data
    fix_form1(s)
    return s


def records(sec):
    pos, out = 0, []
    while pos < 2048 and sec[pos]:
        out.append(bytes(sec[pos:pos + sec[pos]]))
        pos += sec[pos]
    return out


def place(r, lba, size):
    r = bytearray(r)
    struct.pack_into('<I', r, 2, lba)
    struct.pack_into('>I', r, 6, lba)
    struct.pack_into('<I', r, 10, size)
    struct.pack_into('>I', r, 14, size)
    return bytes(r)


def build(name, files, new, log=print):
    out_dir = os.path.join(paths.ROOT, 'test_' + name)
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, 'POYW_%s.bin' % name)
    shutil.copyfile(paths.BIN, out)
    os.chmod(out, 0o644)
    cue = open(paths.DISC, encoding='utf-8').read()
    # full paths with backslashes: DuckStation opens neither "../" nor "C:/" in a cue
    cue = re.sub(r'FILE "([^"]*)"', lambda m: 'FILE "%s"' % (os.path.basename(out) if 'Track 1)' in m[1]
                                                             else os.path.abspath(os.path.join(paths.ROOT, m[1]))), cue)
    open(out[:-4] + '.cue', 'w', encoding='utf-8').write(cue)
    d = Disc(paths.BIN)
    ents = list(d.walk())
    recs = {n.split(';')[0]: (lba, size) for n, lba, size, isdir, xa in ents}
    cur = max(lba + (size + 2047) // 2048 for lba, size in recs.values() if lba < d.sectors)
    f = open(out, 'r+b')

    def put(lba, s):
        f.seek(lba * SECTOR)
        f.write(s)

    def replace(lba, data):
        s = bytearray(d.raw(lba))
        s[24:24 + 2048] = data
        fix_form1(s)
        put(lba, s)

    def append(data):
        nonlocal cur
        a, cnt = cur, (len(data) + 2047) // 2048
        assert a + cnt <= d.sectors, 'no free sectors left'
        for k in range(cnt):
            assert not any(d.raw(a + k)[24:2072])
            put(a + k, sector(a + k, data[k * 2048:(k + 1) * 2048], k == cnt - 1))
        cur += cnt
        return a
    dirs = {}

    def dirsec(path):
        """-> (sector number, list of records) of the directory sector that has / may take the file"""
        folder, nm = path.rsplit('/', 1)
        lba, size = recs[folder + '/']
        for k in range(size // 2048):
            L = dirs.setdefault(lba + k, records(d.user(lba + k)[:2048]))
            if any(r[33:33 + r[32]].split(b';')[0] == nm.encode() for r in L):
                return lba + k, L
        return lba + size // 2048 - 1, dirs[lba + size // 2048 - 1]
    for path, data in files.items():
        lba, size = recs[path]
        if len(data) <= (size + 2047) // 2048 * 2048:
            n = 0
            for k in range((size + 2047) // 2048):
                a = bytes(data[k * 2048:(k + 1) * 2048]).ljust(2048, b'\0')
                if a != d.user(lba + k)[:2048]:
                    replace(lba + k, a)
                    n += 1
            log('%s: %d sectors changed' % (path, n))
        else:
            a = append(data)
            _, L = dirsec(path)
            i = [i for i, r in enumerate(L) if r[33:33 + r[32]].split(b';')[0] == path.rsplit('/', 1)[1].encode()][0]
            L[i] = place(L[i], a, len(data))
            log('%s: grew, moved to sector %d' % (path, a))
    for path, data in new.items():
        a = append(data)
        _, L = dirsec(path)
        nm = path.rsplit('/', 1)[1].encode() + b';1'
        model = L[-1]
        r = bytearray(model[:33]) + nm + (b'' if len(nm) % 2 else b'\0') + model[33 + model[32] + (1 - model[32] % 2):]
        r[0], r[32] = len(r), len(nm)
        L.append(place(r, a, len(data)))
        L[2 if L[0][32] == 1 and L[0][33] == 0 else 0:] = sorted(L[2 if L[0][32] == 1 and L[0][33] == 0 else 0:],
                                                                  key=lambda r: r[33:33 + r[32]])
        log('%s: new, sector %d, %d bytes' % (path, a, len(data)))
    for lba, L in dirs.items():
        s = b''.join(L)
        assert len(s) <= 2048, 'directory full'
        if s.ljust(2048, b'\0') != d.user(lba)[:2048]:
            replace(lba, s.ljust(2048, b'\0'))
    f.close()
    log('%d empty sectors left' % (d.sectors - cur))
    # check: read it back
    t = Disc(out)
    got = {n.split(';')[0]: (lba, size) for n, lba, size, isdir, xa in t.walk()}
    assert set(got) == set(recs) | set(new)
    for path, data in {**files, **new}.items():
        assert t.read(got[path][0], len(data)) == bytes(data), path
    for p in recs:
        assert p in files or got[p] == recs[p], p
    log('read back: ok')
    return out[:-4] + '.cue'


if __name__ == '__main__':
    import engtext
    import menupics
    ch, new = engtext.files()
    ch.update(menupics.files())
    import mapwords, titlepics, titlecards
    for f, n in (('PARALLEL/STGT.BIN', 98), ('BIN/SUBTIT.BIN', 30)):
        c = bytearray(open(os.path.join(paths.DISCDIR, *f.split('/')), 'rb').read())
        titlecards.patch(c, n)
        ch['/' + f] = bytes(c)
    t = bytearray(open(os.path.join(paths.DISCDIR, 'BIN', 'TITDATA.BIN'), 'rb').read())
    titlepics.patch(t)
    ch['/BIN/TITDATA.BIN'] = bytes(t)
    f, w, u, u0 = (bytearray(ch['/DATA/%s.BIN' % n]) for n in ('FONT', 'WINDOW', 'UN_DATA', 'UN_DATA0'))
    mapwords.patch(f, w); mapwords.strip(u); mapwords.strip(u0)
    ch.update({'/DATA/FONT.BIN': bytes(f), '/DATA/WINDOW.BIN': bytes(w), '/DATA/UN_DATA.BIN': bytes(u), '/DATA/UN_DATA0.BIN': bytes(u0)})
    import moviesubs
    ch['/PRG/MOVIE.BIN'] = moviesubs.build(open(os.path.join(paths.DISCDIR, 'PRG', 'MOVIE.BIN'), 'rb').read())[0]
    import staffroll, versus
    ch.update(versus.files())
    n = ('STAFF.BIN', 'STAFF2.BIN', 'STF30.TIM')
    for k, b in zip(n, staffroll.patch(*(open(os.path.join(paths.DISCDIR, 'BIN', k), 'rb').read() for k in n))):
        ch['/BIN/' + k] = b
    ch['/BIN/KATUSI.TIM'] = staffroll.codes(open(os.path.join(paths.DISCDIR, 'BIN', 'KATUSI.TIM'), 'rb').read())
    import voicesubs
    m = bytearray(ch['/SLPS_009.20'])
    n, st = voicesubs.patch(m)
    new.update(n)
    ch['/SLPS_009.20'] = bytes(m)
    print('voice subtitles', st)
    print(build(sys.argv[1], ch, new))
