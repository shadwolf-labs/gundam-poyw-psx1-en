"""Words of the letter picture (704,0) (FONT.BIN / WINDOW.BIN and copies): letter codes 0-55 are whole words, one cell each.
code: (Japanese, English). The game's own table gives place and width of a cell."""
WORDS = {
    0: ('順番', 'Order'), 1: ('攻撃', 'Attack'), 2: ('転回', 'Turn'), 3: ('降車', 'Exit'), 4: ('移動', 'Move'), 5: ('射出', 'Launch'), 6: ('回収', 'Pickup'),
    7: ('交換', 'Swap'), 8: ('高低', 'Height'), 9: ('ユニット', 'Unit'), 10: ('継続', 'Cont.'), 11: ('座標', 'Coords'), 12: ('地形', 'Terrain'), 13: ('索敵', 'Search'),
    14: ('反転', 'Flip'), 15: ('射線', 'Line'), 16: ('設定', 'Setup'), 17: ('武器', 'Arms'), 18: ('追加', 'Add'), 19: ('システム', 'System'), 20: ('武装', 'Equip'),
    21: ('放棄', 'Drop'), 22: ('搭載', 'Load'), 23: ('搭乗', 'Board'), 24: ('換装', 'Refit'), 25: ('分離', 'Split'), 26: ('発進', 'Sortie'), 27: ('配置', 'Deploy'),
    28: ('切替', 'Switch'), 29: ('やり直す', 'Redo'), 30: ('自動', 'Auto'), 31: ('変更', 'Change'), 32: ('実行', 'Go'), 33: ('情報', 'Info'), 34: ('性能', 'Stats'),
    35: ('開く', 'Open'), 36: ('艦載', 'Dock'), 37: ('接続', 'Link'), 38: ('前', 'Prv'), 39: ('次', 'Nxt'), 40: ('閉じる', 'Close'), 41: ('スクロール', 'Scroll'), 42: ('中止', 'Cancel'), 43: ('終了', 'End'),
    44: ('進入', 'Enter'), 45: ('プレイヤー', 'Player'), 46: ('サイコミュ', 'Psycommu'), 47: ('マップ', 'Map'), 48: ('操作', 'Control'), 49: ('決定', 'OK'),
    50: ('ビット', 'Bit'), 51: ('最短', 'Short'), 52: ('入力', 'Input'), 53: ('セーブ・ロード', 'Save/Load'), 54: ('反撃', 'C-Atk'), 55: ('方向', 'Facing'),
}

# map window picture (640,0): x, y, width, height, English, letter colour, colours to wipe, background
WINDOWS = [(24, 108 + 14 * i, 24, 14, t, 9, (9, 3), 10) for i, t in enumerate(('Boost', 'Fly', 'Walk', 'Track', 'Wheel', 'Hover', 'Dive', 'Alt.'))] + [
    (51, 196, 30, 12, 'Range', 9, (9, 3, 7, 2, 4), 10), (203, 51, 27, 11, 'Broken', 1, (1,), 9), (203, 67, 27, 11, 'Barrier', 1, (1,), 9),
    (168, 128, 48, 12, 'Upper unit', 1, (1,), 0), (168, 140, 48, 12, 'Lower unit', 1, (1,), 0)]

# UN_DATA.BIN 0x1b50c, loose words under the window: cells of 16 x 12, rows 92 and 104
STRIP = ['Land', 'Spc', 'Sea', 'Bst', 'Fly', 'Walk', 'Trk', 'Whl', 'Hvr', 'Dive', 'Lnch', 'Exit']
