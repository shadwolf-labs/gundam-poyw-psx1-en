"""Release: build the disc, make the xdelta (VCDIFF) patch for its Track 01 against the Redump
image, check it by applying it to the original, and write everything to release_VERSION/.

  python -X utf8 tools/release.py VERSION      (needs Pillow: no -I)

The patch is made with tools/vcdiff.py (xdelta3-compatible: patchers refuse a wrong source file). Nothing on the disc moves,
so every window takes its source from the same place on the original."""
import glob
import hashlib
import os
import subprocess
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_disc
import paths
import vcdiff

WIN = 16 * 2352
REDUMP_SHA1 = '06c7b9f9a2df375329f1ae011f298f9df4e82207'
PATCH = 'Mobile.Suit.Gundam.Perfect.One.Year.War.English.%s.xdelta'


def sums(b):
    return 'size %d, CRC32 %08X, MD5 %s, SHA-1 %s' % (len(b), zlib.crc32(b), hashlib.md5(b).hexdigest(), hashlib.sha1(b).hexdigest())


def main():
    version = sys.argv[1]
    title = paths.NAME
    src = open(paths.BIN, 'rb').read()
    assert hashlib.sha1(src).hexdigest() == REDUMP_SHA1, 'not the Redump image'
    subprocess.run([sys.executable, '-X', 'utf8', os.path.join(paths.ROOT, 'tools', 'build_disc.py'), 'rel'], check=True, stdout=subprocess.DEVNULL)
    built = glob.glob(os.path.join(paths.ROOT, 'test_rel', '*.bin'))[0]
    tgt = open(built, 'rb').read()
    assert len(tgt) == len(src)
    patch = bytearray(b'\xd6\xc3\xc4\x00\x00')
    for i in range(0, len(tgt), WIN):
        patch += vcdiff.window(src[i:i + WIN], tgt[i:i + WIN], i)
    assert vcdiff.apply(src, bytes(patch)) == tgt, 'patch does not reproduce the disc'
    out = os.path.join(paths.ROOT, 'release_' + version)
    os.makedirs(out, exist_ok=True)
    pname = PATCH % version
    open(os.path.join(out, pname), 'wb').write(patch)
    disc = '%s (Track 1) [English %s]' % (title, version)
    cue = open(built[:-4] + '.cue', encoding='utf-8').read().replace(os.path.basename(built), disc + '.bin')
    open(os.path.join(out, '%s [English %s].cue' % (title, version)), 'w', encoding='utf-8').write(cue)
    os.replace(built, os.path.join(out, disc + '.bin'))
    os.remove(built[:-4] + '.cue')
    os.rmdir(os.path.dirname(built))
    text = '%s (Track 1).bin\n  original (Redump): %s\n  patched:           %s\n' % (title, sums(src), sums(tgt))
    open(os.path.join(out, 'checksums.txt'), 'w').write(text)
    print(pname, len(patch), 'bytes; applied to the original it gives the patched disc\n' + text)


main()
