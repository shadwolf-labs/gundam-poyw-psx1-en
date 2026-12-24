"""English unit and stage names (record order of the game). Room: 81 pixels for a unit (status box), 128 for a stage. Unit names max 17 letters, stage names max 25."""
UNITS = """Guncannon|Guncannon AC|Guncannon BC|Gundam|Gundam|Gundam|Gundam|Gundam AC|Gundam BC|Guntank|Guntank|Guntank A|Guntank AC
Guntank BC|Gunperry|Gunperry|Core Fighter|Core Booster|Salamis Pod|G-Armor|G-Armor Easy|G-Sky|G-Sky Easy|G-Fighter
G-Parts A|G-Bull|G-Bull Easy|GM|Core Fighter|SS Mirror|Public|Fan Fan|Ball|Medea|Type 61|Salamis|White Base|White Base
Magellan|Acguy|Gattle|Garma's Dopp|Gallop|Gyan|Old Zaku|Old Zaku|Gouf|Gouf|Gelgoog|Gelgoog S|Gogg|Komusai|Samson Top
Zaku|Zaku|Zaku S|Zaku S|Zakrello|Zeong|Zeong Head|Z'Gok|Z'Gok S|Zock|Dodai|Dopp|Dom|Magella Attack|Magella Top
Magella Base|Rick Dom|Luggun|Adzam|Elmeth|Grabro|Big Zam|Bigro|Braw Bro|Gundam|Guncannon|Guntank|Core Fighter
Braw Bro LC|Cargo|Gaw|Gwazine|Zanzibar|Zanzibar|Dobday|Chivvay|Papua|Musai|Musai S|Mega Cannon|Gun Turret|Gun Turret
Gun Turret|Gun Turret|Bit|Bit|Bit|Core Fighter|G-Fighter|G-Armor|Buggy|Gundam|G-Sky Easy|G-Sky Easy|G-Armor
G-Bull Easy|G-Sky|G-Bull Easy|Gundam|Sat. Missile|H-Bomb|Hide Bomb|ASW Missile|Large Missile
Large Missile|J-Type Missile|Large Missile|Large Missile|Guncannon|Gundam|Guntank|Great Degwin|Bit|Bit|Guncannon A
Guncannon B|Gundam A|Gundam B|Guntank B|G-Parts B|G-Sky|Zeong|Zeong|Zeong|Beam Rifle C
Beam Rifle G|Gundam Shield|G-Hammer|Hyper Hammer|G-Fighter|Magella Top""".replace('\n', '|').split('|')
STAGES = """Gundam Rising|Destroy Gundam!|Vote to Attack|Re-Entry to Earth|Garma Strikes|Winds of War|Fly, Gundam!|Garma's Fate
The Threat of Zeon|Sayla's Agony|Zeon's Secret Mine|Ramba Ral's Attack|Sorrow and Hatred|The Trap of M'Quve
Matilda's Rescue|Black Tri-Stars|The Battle of Odessa|Char Returns|Across the Atlantic|Tragedy in Jaburo
A Decoy in Space|Breakthrough|Farewell in Side Six|The Glory of Solomon|Big Zam's Last Stand|The Duel in Texas
Newtype: Challia Bull|Lalah's Dilemma|A Cosmic Glow|A Baoa Qu""".replace('\n', '|').split('|')
# parallel mode
STAGES += """Gundam Rising|The Waiting Enemy|Vote to Attack|Re-Entry to Earth|Surrounded|Winds of War|Meet the Supply Unit
To the Sea|Battle in Paradise|Desert of Death|Desert Struggle|Scorching Battle|Through the Highlands|Enemy Mining Zone
Protect the Medeas|Prelude to Odessa|Island Battlefield|Jungle Nightmare|Jungle Fortress|Racing Wind|To the Horizon
Burning Sands|Enemy Shore Landing|Battle in the Ruins|Enemy Mine Found|Strait of Intrigue|Beyond the Cordon
Hit the Main Fortress|Mountain Supply Line|The Battle of Odessa|Port Town at War|Across the Sea|Tragedy in Jaburo|Into Space
Destroy the Patrol|Battle at a Neutral Side|Break the Defense Line|The Glory of Solomon|All-Out War|The Duel in Texas
Battlefield in the Void|Sea of Stars|Battle in Space|A Baoa Qu|Chase the Fleeing Ships|Moon Landing Operation
Showdown at Granada|The Last Battle""".replace('\n', '|').split('|')
# victory / defeat conditions, SUB2D 0x4DEC0 (24 bytes), 0x4DED8 (5 x 30), 0x4DF70 (10 x 36)
WIN = ['Earn enough points']
CONDS = ['Survive until final turn', 'Enemy force wiped out', 'Any Medea escapes', 'Our force wiped out', 'Enemy force wiped out']
LOSE = ['Gundam destroyed', 'Final turn passed', 'White Base destroyed', 'Salamis Pod destroyed', 'A Medea destroyed',
        "Matilda's Medea destroyed", 'All Mirrors destroyed', 'All units lost', 'All NPCs lost', 'Final turn passed']
assert len(UNITS) == 144 and len(STAGES) == 78, (len(UNITS), len(STAGES))
assert max(map(len, UNITS)) <= 17 and max(map(len, STAGES)) <= 25
# pilots and crew, SUB2D 0x5808c / PRG2D 0x7A984, 16-byte records; minor ones spelled as in the cast lists of the 2001 English version (docs/GLOSSARY.md)
PILOTS = """Akahana|Acous|Amuro|Illusin|Woody|Uragan|Oscar|Ortega|Gaia|Kai|Katz|Gadem|Gabala|Camilla|Cameron|Kayahawa|Callahan|Kal
Garma|Ghien|Kycilia|Kikka|Giyal|Gihren|Hamon|Crown|Craft|Clamp|Clink|Officer|Guevil|Cozun|Gopp|Com|Cowal|Conscon|Sunmalo|Gene|J.Q.
Simus|Char|Challia|Job John|Shin|Stetch|Sleggar|Slender|Sayla|Seki|Tachi|Tamura|Tianem|Degwin|Denim|Dimitri|Dellamin|Tokwan|Dozle
Torgan|Dren|Bison|Paolo|Buttsham|Bamro|Hayato|Haro|Barom|Howard|Hamble|Vammas|Beebe|Humrau|Bright|Fraw|Boone|Habe|Boraskyniv
Marker|Marshy|March|Meyer|Maximilian|M'Quve|Masaki|Madison|Matilda|Mash|Matthew|Mulligan|Misaki|Miharu|Mirai|Lasa|La Coque|Lalah
Ramba Ral|Reed|Ryu|Letz|Revil|Wakkein|Twanning|Doan|Ensign|Soldier|J.Ridden|S.Matsunaga|Adamski|Gato|Karius|Gary|Delaz|Bob
Asakura|Omur""".replace('\n', '|').split('|')
assert len(PILOTS) == 115 and max(map(len, PILOTS)) <= 11, len(PILOTS)

# --- small capitals (8x8 letters, 9 at most): weapon names and short unit names. '_' = nothing; a space uses the emptied code 147.
SMALLROOM = 9
WEAPONS = {
    'ビームサーベル': 'BM SABER', 'ビームライフル': 'BM RIFLE', 'ガンダムバズーカ': 'BAZOOKA', 'バズーカ': 'BAZOOKA', 'ハンマー': 'G-HAMMER',
    'ガンダムハンマー': 'G-HAMMER', 'ハイパーハンマー': 'H-HAMMER', 'ガンダムシールド': 'SHIELD', 'バルカン': 'VULCAN', 'バルカンホウ': 'VULCAN',
    'カクトウ': 'MELEE', 'キャノンホウ': 'CANNON', 'ミサイル': 'MISSILE', 'ビームキャノン': 'BM CANNON', 'タイセンミサイル': 'ASW MISSL',
    'ビームスプレーガン': 'BM SPRAY', 'ビームホウ': 'BEAM GUN', '120ミリホウ': '120MM GUN', '150ミリホウ': '150MM GUN', 'シュホウ': 'MAIN GUN',
    'オオガタミサイル': 'L MISSILE', 'キカンホウ': 'AUTOGUN', 'マゼラホウ': 'MAG. GUN', 'ザクマシンガン': 'Z-MG', 'ザクバズーカ': 'Z-BAZOOKA',
    'Gバズーカ': 'G-BAZOOKA', 'ヒートホーク': 'HEAT HAWK', 'クラッカー': 'CRACKER', 'ミサイルランチャー': 'MISSL POD', 'ヒートロッド': 'HEAT ROD',
    'ヒートサーベル': 'HEAT SABR', 'グフシールド': 'SHIELD', 'ドムシールド': 'SHIELD', 'ゲルググシールド': 'SHIELD', 'ギャンシールド': 'SHIELD',
    'カクサンビームホウ': 'SCAT BEAM', 'カクサンビーム': 'SCAT BEAM', 'ビームナギナタ': 'BM NAGNTA', 'メガリュウシホウ': 'MEGA GUN',
    'Lメガリュウシホウ': 'L-MEGA', 'LMリュウシホウ': 'L-MEGA', 'Hメガリュウシホウ': 'H-MEGA', 'Fメーザーホウ': 'F-MASER', 'ツメミサイル': 'CLAW MSL',
    'Jタイプミサイル': 'J MISSILE', 'リュウダンホウ': 'HOWITZER', 'グレネード': 'GRENADE', 'ギョライ': 'TORPEDO', 'タイクウミサイル': 'AA MISSL',
    'バクダン': 'BOMB', 'トウコウキ': 'SPOTLIGHT', 'エイセイミサイル': 'SAT MISSL', 'スイバクミサイル': 'H-BOMB', 'ハイドボンブ': 'HIDE BOMB',
    'ビームジャベリン': 'BM JAVELN', 'ロケットランチャー': 'ROCKETS', 'キジュウ': 'MACH. GUN', 'ハリミサイル': 'NEEDLES', 'ロケットダン': 'ROCKET',
    'リーダー': 'LEADER', 'キシュミサイル': 'NOSE MSL',
}
# short names of UNITS that do not fit as they are (key = the name in UNITS)
SHORT = {
    'Guncannon AC': 'GUNCAN AC', 'Guncannon BC': 'GUNCAN BC', 'Guncannon A': 'GUNCAN A', 'Guncannon B': 'GUNCAN B', 'Guntank AC': 'GNTANK AC',
    'Guntank BC': 'GNTANK BC', 'Core Fighter': 'CORE FTR', 'Core Booster': 'CORE BST', 'Salamis Pod': 'SALAM POD', 'G-Armor Easy': 'G-ARMOR E',
    'G-Sky Easy': 'G-SKY E', 'G-Parts A': 'G-PARTS A', 'G-Bull Easy': 'G-BULL E', 'White Base': 'WHITEBASE', "Garma's Dopp": 'GARMADOPP',
    'Samson Top': 'SAMSON T', 'Zeong Head': 'ZEONG HD', "Z'Gok": 'Z-GOK', "Z'Gok S": 'Z-GOK S', 'Magella Attack': 'MAG. ATK', 'Magella Top': 'MAG. TOP',
    'Magella Base': 'MAG. BASE', 'Braw Bro LC': 'BRAWBROLC', 'Mega Cannon': 'H-MEGA', 'Gun Turret': 'TURRET', 'Sat. Missile': 'SAT MISSL',
    'ASW Missile': 'ASW MISSL', 'Large Missile': 'L MISSILE', 'J-Type Missile': 'J MISSILE', 'Great Degwin': 'G. DEGWIN', 'Beam Rifle C': 'BM RIFLE',
    'Beam Rifle G': 'BM RIFLE', 'Gundam Shield': 'SHIELD', 'Hyper Hammer': 'H-HAMMER',
}

# --- messages on the battle map (PRG2D), number -> lines (30 letters at most, 188 pixels)
_OCC = 'Another unit is already there.'
MSGS = {
    1: ["That weapon can't be used."], 2: ['After moving, weapons with a', "range of 2 or more can't fire."], 3: [_OCC, "Can't disembark there."],
    4: ["Can't disembark there."], 5: ["Can't enter that terrain."], 6: [_OCC, "Can't move there."],
    7: ["That unit can't dock", 'with a ship.'], 8: ["That unit can't board."], 9: ['There is no weapon to pick up.'], 10: ["Can't pick up that weapon."],
    11: ["Can't drop it on that terrain."], 12: [_OCC, "Can't drop it there."], 13: ['No unit can be launched.'], 14: ["Can't launch towards", 'an obstacle.'],
    15: [_OCC, "Can't launch there."], 16: ["That unit can't set out by", 'disembarking.'], 17: ["That unit can't set out by", 'launching.'],
    18: ["Can't split there."], 19: [_OCC, "Can't split there."], 20: ["That unit can't be loaded."], 21: ['There is no unit to load.'],
    22: ["Can't load on this terrain."], 23: ['The weapon is out of range.'], 24: ["Weapons with a range of 2 or", "more can't fire this close."],
    25: ["That unit can't be attacked."], 26: ["Can't attack that terrain."], 27: ["That weapon can't be used", 'on this terrain.'], 28: ['No crew is assigned', 'to that weapon.'],
    29: ['Units of another team', "can't be loaded."], 30: ["Can't load any more."], 31: ['That unit has no crew.'], 32: ['There is no weapon.'], 33: ['No unit is deployed.'],
    34: [_OCC, "Can't deploy there."], 35: ["Can't deploy on that terrain."], 36: ["Can't choose a place outside", 'the deployment area.'], 37: ["Can't dock with a unit of", 'another team.'],
    38: ["That weapon can't be", 'dropped now.'], 39: ["Can't split now."], 40: ["Can't refit now."], 41: ["Can't refit with that unit."],
    42: ['No unit to refit with.'], 43: ["Can't refit here."], 44: ['No weapon is equipped.'], 45: ['There is no psycommu weapon.'], 46: ['Already acted.'],
    47: ["That unit can't dock now."], 48: ["That unit can't board now."], 49: ['There is no unit to', 'disembark.'], 50: ["Can't disembark now."], 51: ["Can't disembark here."],
    52: ['Choose the start point.'], 53: ['Choose the end point.'], 54: ['Finish deployment?'], 55: ['COM is thinking...'],
}
# crew roles in the unit list (11 letters at most): captain, commander, operator, helm, gunner, comms, mechanic, medic, pilot, pilot
ROLES = ['Captain', 'Commander', 'Operator', 'Helmsman', 'Gunner', 'Comms', 'Mechanic', 'Medic', 'Pilot', 'Pilot']
