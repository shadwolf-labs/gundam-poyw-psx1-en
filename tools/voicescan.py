"""Split every VOICE1-3 file into its XA channels and the movies into their soundtrack; decode with ffmpeg.
  python -X utf8 -I tools/voicescan.py      -> work/audio/voice/FILE_cNN.wav, work/audio/str/NAME.wav, work/audio/voices.tsv
voices.tsv: clip, seconds, first loud second, last loud second, peak (16-bit). Channels whose sound data is all zero are skipped.
"""
import array, collections, glob, os, subprocess, sys, wave
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
W = os.path.join(paths.ROOT, 'work', 'audio')


def streams(p):
    d = open(p, 'rb').read()
    out = collections.defaultdict(bytearray)
    loud = collections.Counter()
    codings = collections.defaultdict(set)
    for i in range(0, len(d), 2352):
        s = bytearray(d[i:i + 2352])
        if len(s) < 2352 or not s[18] & 4:
            continue
        ch = s[17]
        codings[ch].add(s[19])
        s[18] &= 0x7E
        s[22] &= 0x7E
        out[ch] += s
        body = s[24:24 + 18 * 128]
        for g in range(0, len(body), 128):
            if any(body[g + 16:g + 128]):
                loud[ch] += 1
    return out, loud, codings


def main():
    jobs, stat = [], []
    for sub, dirs in (('voice', ('VOICE1', 'VOICE2', 'VOICE3')), ('str', ('STR1', 'STR2'))):
        os.makedirs(os.path.join(W, sub), exist_ok=True)
        for dn in dirs:
            for p in sorted(glob.glob(os.path.join(paths.DISCDIR, dn, '*.STR'))):
                b = os.path.splitext(os.path.basename(p))[0]
                out, loud, cod = streams(p)
                stat.append((dn, b, len(out), sum(1 for c in out if loud[c] > 8), sorted({x for c in cod.values() for x in c})))
                for ch, data in sorted(out.items()):
                    if loud[ch] <= 8:
                        continue
                    n = f'{b}_c{ch:02d}' if sub == 'voice' else (b if len(out) == 1 else f'{b}_c{ch:02d}')
                    jobs.append((sub, n, bytes(data)))

    def dec(j):
        sub, n, data = j
        x = os.path.join(W, sub, n + '.xa'); w = os.path.join(W, sub, n + '.wav')
        open(x, 'wb').write(data)
        r = subprocess.run([paths.FFMPEG, '-v', 'error', '-y', '-i', x, '-ac', '1', '-ar', '16000', w], capture_output=True, text=True)
        os.remove(x)
        if r.returncode or not os.path.exists(w):
            return (sub, n, 0, 0, 0, 0)
        f = wave.open(w); a = array.array('h', f.readframes(f.getnframes())); sr = f.getframerate()
        k = sr // 20
        L = [i for i in range(0, len(a), k) if max(map(abs, a[i:i + k])) > 500]
        return (sub, n, len(a) / sr, (L[0] / sr if L else -1), ((L[-1] + k) / sr if L else -1), max(map(abs, a), default=0))
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(dec, jobs))
    with open(os.path.join(W, 'voices.tsv'), 'w', encoding='utf8') as o:
        for r in res:
            o.write('%s\t%s\t%.2f\t%.2f\t%.2f\t%d\n' % r)
    for s in stat:
        print(*s)
    v = [r for r in res if r[0] == 'voice' and r[5] > 500]
    m = [r for r in res if r[0] == 'str']
    print('voice clips with sound:', len(v), 'total loud seconds: %.0f' % sum(r[4] - r[3] for r in v), 'failed', sum(1 for r in res if r[2] == 0))
    print('movies:', len(m), 'seconds %.0f' % sum(r[2] for r in m))


main()
