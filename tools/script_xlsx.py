"""Writes the whole script to script/POYW_script.xlsx (Japanese, English, where used).   python -X utf8 tools/script_xlsx.py
Not for git: it holds the game's text. The Japanese of the voices and movies is what Whisper heard."""
import json, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); os.chdir(ROOT)
sys.path[:0] = [HERE, 'script']
import openpyxl
from openpyxl.styles import Alignment, Font
import engtext, glyphs, menulabels, names, narration, parallel, save, staff, titles
from mapwords_list import WORDS
wb = openpyxl.Workbook(); wb.remove(wb.active)
def sheet(title, head, rows, widths):
    s = wb.create_sheet(title); s.append(head); s.freeze_panes = 'A2'
    for c in s[1]: c.font = Font(bold=True)
    for r in rows: s.append(['' if v is None else re.sub(r'[\x00-\x08\x0b-\x1f]', '', v) if isinstance(v, str) else v for v in r])
    for i, w in enumerate(widths): s.column_dimensions['ABCDEFGH'[i]].width = w
    for row in s.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical='top')
    print(title, s.max_row - 1)
def prog(n): return open(f'work/disc/PRG/{n}', 'rb').read()
cm = glyphs.charmap()
def coded(d, o, size):
    r = ''
    for i in range(0, size - 1, 2):
        c = struct.unpack_from('<H', d, o + i)[0]
        if not c: break
        r += cm.get(c, '?') if isinstance(cm, dict) else (cm[c] if c < len(cm) else '?')
    return r
rows = []
for f in sorted(os.listdir('work/voices_ja')):
    for l in open(f'work/voices_ja/{f}', encoding='utf8').read().split('\n')[1:]:
        c = l.split('\t')
        if len(c) >= 5: rows.append((c[0], c[1], c[2], c[3], c[4].replace('|', '\n')))
sheet('Voices', ['Clip', 'From (s)', 'To (s)', 'Japanese (heard)', 'English'], rows, (12, 9, 9, 60, 60))
def srt(p):
    if not os.path.exists(p): return []
    t = lambda x: sum(float(a) * b for a, b in zip(x.replace(',', '.').split(':'), (3600, 60, 1))); r = []
    for b in open(p, encoding='utf8').read().strip().split('\n\n'):
        l = b.split('\n')
        if len(l) > 2: a, b2 = l[1].split(' --> '); r.append((t(a), t(b2), ' '.join(l[2:])))
    return r
rows = []
for m, subs in json.load(open('script/movies.json', encoding='utf8')).items():
    ja = srt(f'work/asr/str_v2/{m}.srt'); own = {}
    for q in ja:
        if subs:
            k = max(range(len(subs)), key=lambda i: min(q[1], subs[i][1]) - max(q[0], subs[i][0])); own.setdefault(k, []).append(q[2])
    for i, s in enumerate(subs): rows.append((m, s[0], s[1], ' '.join(own.get(i, [])), s[2].replace('|', '\n')))
sheet('Movies', ['Movie', 'From (s)', 'To (s)', 'Japanese (heard)', 'English'], rows, (9, 9, 9, 60, 60))
d = prog('PARALLEL.BIN'); rows = []
for i in range(49):
    a = struct.unpack_from('<I', d, narration.TABLE + 4 * i)[0] - narration.BASE
    if not 0 <= a < len(d): continue
    e = d.index(b'\0', a); rows.append((i, d[a:e].decode('cp932', 'replace').replace('|', '\n').replace('\r', ''), parallel.N.get(i, '(same text as another number)' )))
sheet('Stage narrations', ['Number', 'Japanese', 'English'], rows, (9, 60, 60))
d = prog('SUB2D.BIN'); rows = []
for (o, size, eng), what in zip(engtext.LISTS, ('Unit', 'Stage', 'Pilot', 'Win condition', 'Win condition', 'Lose condition', 'Role', 'Role')):
    for i, n in enumerate(eng): rows.append((what, coded(d, o + i * size, size), n if isinstance(n, str) else ' '.join(n)))
for j, n in names.WEAPONS.items(): rows.append(('Weapon', j, n))
for k, n in names.MSGS.items(): rows.append((f'Map message {k}', '', '\n'.join(n)))
sheet('Names and messages', ['Where', 'Japanese', 'English'], rows, (18, 40, 45))
sheet('Title cards', ['Card', 'English'], [(i + 1, c) for i, c in enumerate(titles.CARDS)], (9, 45))
rows = [('Map menu word', a[0], a[1]) for a in WORDS.values()]
for k, v in save.S.items(): rows.append((f'Save screen {k}', '', re.sub('[<>=]', '', v)))
for n in dir(menulabels):
    v = getattr(menulabels, n)
    if n.isupper() and isinstance(v, list):
        for q in v:
            if isinstance(q, tuple) and len(q) == 4 and isinstance(q[3], str) and q[3]: rows.append((f'Menu picture ({n.lower()})', '', q[3].strip('~ ')))
sheet('Menus', ['Where', 'Japanese', 'English'], rows, (26, 25, 50))
sheet('Staff roll', ['Line', 'English'], [(i + 1, (l if isinstance(l, str) else '|'.join(l)).replace('|', '  -  ')) for i, l in enumerate(staff.LINES if isinstance(staff.LINES, list) else staff.LINES.split('\n')) if l], (9, 70))
wb.save('script/POYW_script.xlsx'); print('script/POYW_script.xlsx', os.path.getsize('script/POYW_script.xlsx'))
