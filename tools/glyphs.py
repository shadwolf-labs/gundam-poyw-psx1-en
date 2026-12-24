"""Game letter codes (NOTES.md "Text"): table at $80045FD8 in the main program, 12 bytes per code
{u16 page | palette bits, u16 w, u16 h, u8 u, u8 v, u16 clut x, u16 clut y}. Strings = u16 codes, 0 ends.
SHEET = my reading of the 32 x 15 sheet DATA/FONT.BIN+0x10210 (8x12 cells).
  python -X utf8 -I tools/glyphs.py       -> list of every string found in the programs (work/strings.tsv)
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
SHEET = [
 'アイウエオハヒフヘホガギグゲゴァィゥェォ故障熱源探知目視直感力突',
 'カキクケコマミムメモザジズゼゾャュョッ向判断手士気熟練度車両当空',
 'サシスセソヤユヨ原越ダヂヅデド平め染追母初期行動き索敵修正値火水',
 'タチツテトラリルレロバビブベボ01234健康状態操作た舵能弧発い',
 'ナニヌネノワヲンせ±パピプペポ56789艦長指揮官操通信衛生兵高',
 'ABCDEFGHIJKLMN恐怖要塞略態前機関拠散粒子大小型搭海',
 'OPQRSTUVWXYZにつ項えな脅威灼中載名接続可順種類換装上',
 '立破壊令の補給を叩け流宿ま後振人数汎用頭武器配属変更降分離解除下',
 '負戦は荒野翔る攻激闘入圏撃すⅡれ包囲網救防御命回避移砲全護り現在',
 '電投光爆雷台強星浮遊憎しみ深く針有線弾爪乗最首盾対潜低反主局表示',
 '使場所方法重宇宙射出体特殊磁旧艇次復活西洋血て峡谷一こうち地山標',
 '待受部隊合脈残党狩掃討陥落央陸祭死砂孤島漠制圧と密林亜夢帯決鉱豊',
 '東焦抜駆風湿輸送謀安らぎ明研究再び験道よ窪確保警線個港町和基廃墟',
 '痕伏楽園が飛問過点っ渡策謀奪面脱路絶新軌滅見訓陽暗礁恐ゆ沖橋軍阻',
 '戒古月・勝利奪還条件充終了詳細連邦公国得員覧他でん選択式!性定ー']
# 8x8 letters (sheet FONT.BIN+0x80d0), codes 67...: worked out from the pilot names
SMALL = 'ーアイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンァィゥェォッャュョガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ'
B = 0x80010000
T = 0x80045FD8
_d = None


def table():
    global _d
    if _d is None:
        _d = open(os.path.join(paths.DISCDIR, 'SLPS_009.20'), 'rb').read()[0x800:]
    return [struct.unpack_from('<HHHBBHH', _d, T - B + 12 * i) for i in range(681)]


def charmap():
    m = {}
    for i, (p, w, h, u, v, cx, cy) in enumerate(table()):
        if i < 5:
            continue
        if p == 12 and w == 8 and h == 12:
            m[i] = SHEET[v // 12][u // 8]
        else:
            m[i] = '<%d>' % i
    m.update({67 + i: c for i, c in enumerate(SMALL)})
    m.update({1: '満', 2: 'さ', 3: 'が', 4: 'も', 5: '自', 6: '％'})   # inline pictures of the victory window (SUB2D)
    m[179] = m[191] = m[679] = '・'
    return m


def strings(d, m, lo=2):
    """yield (offset, codes) for runs of codes ended by 0 at even offsets"""
    n = len(d) // 2
    W = struct.unpack('<%dH' % n, d[:n * 2])
    i = 0
    while i < n:
        j = i
        while j < n and W[j] in m:
            j += 1
        if j < n and j - i >= lo and W[j] == 0:
            good = sum(1 for c in W[i:j] if len(m[c]) == 1)
            if good * 2 >= j - i and len(set(W[i:j])) > 1:
                yield i * 2, W[i:j]
        i = j + 1


if __name__ == '__main__':
    assert all(len(r) == 32 for r in SHEET), [(k, len(r)) for k, r in enumerate(SHEET) if len(r) != 32]
    m = charmap()
    with open(os.path.join(paths.ROOT, 'work', 'strings.tsv'), 'w', encoding='utf8') as o:
        for f in ['SLPS_009.20'] + ['PRG/' + x for x in sorted(os.listdir(os.path.join(paths.DISCDIR, 'PRG')))]:
            d = open(os.path.join(paths.DISCDIR, f), 'rb').read()
            S = list(strings(d, m))
            for a, c in S:
                o.write('%s\t%06X\t%d\t%s\n' % (f, a, len(c), ''.join(m[x] for x in c)))
            print(f, len(S), 'strings', sum(len(c) for a, c in S), 'letters', len({c for a, c in S}), 'different')
