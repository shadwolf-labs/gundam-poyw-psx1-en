"""English labels painted into the menu pictures: file, picture offset, [(x, y, room, English)].
room = pixels from x that are wiped and that the English must fit in. '' = just wipe."""
# '~' in front of a word: our very narrow letters (tools/tinyfont.py), where a value stands close behind it
STAT = [(12, 90, 30, '~Action'), (12, 106, 30, '~Defense'), (12, 122, 30, '~Hit'), (12, 138, 30, '~Evade'), (12, 154, 30, '~Move'),
        (9, 170, 24, '~Search'), (33, 170, 42, '~ Radar'), (32, 186, 40, '~Heat'), (32, 202, 40, '~Visual'),
        (200, 59, 19, '~Crew'), (200, 75, 19, '~Cargo'), (200, 91, 19, '~Dock'), (200, 107, 19, '~Refit'), (200, 123, 19, '~Split'),
        (200, 139, 30, '~Arms'), (200, 155, 19, '~Spec.'), (220, 155, 27, '~Barrier'),
        (8, 236, 36, 'Next'), (44, 236, 36, 'Prev'), (80, 236, 24, 'Sort'), (136, 240, 32, 'Points')]
PILOT = [(23, 50, 38, 'Instinct'), (23, 66, 40, 'Judging'), (23, 82, 36, 'Morale'), (23, 98, 36, 'Skill'),
         (109, 66, 46, 'Scan +'), (109, 82, 36, 'Health'),
         (24, 114, 36, 'MS'), (104, 114, 40, 'MA'), (24, 130, 36, 'Plane'), (104, 130, 40, 'Guns'), (24, 146, 39, 'Vehicle'),
         (104, 146, 40, 'Helm'), (24, 162, 36, 'Mech'), (104, 162, 46, 'Orders'), (24, 178, 36, 'Radio')]
LABELS = {
 'DATA/UN_DATA.BIN': {
  0x6c: STAT, 0x80ac: PILOT,
  0xcd0c: [(32, 10, 56, 'All Crew'), (32, 26, 56, 'Captain'), (32, 42, 56, 'Officer'), (32, 58, 56, 'Operator'),
           (32, 74, 56, 'Helmsman'), (32, 90, 56, 'Gunner'), (32, 106, 56, 'Comms'), (32, 122, 56, 'Mechanic'),
           (32, 138, 56, 'Medic'), (32, 154, 56, 'Pilot')],
  0x1414c: [(26, 146, 16, 'All'), (81, 146, 10, ''), (131, 146, 38, 'Next'), (175, 146, 38, 'Prev'),
            (23, 172, 18, 'Int'), (47, 172, 18, 'Jdg'), (143, 172, 20, 'Gun'), (167, 172, 20, 'Veh'), (191, 172, 20, 'Hlm'),
            (214, 172, 20, 'Mc'), (238, 172, 17, 'Cm')],
  0x1b50c: [(24, 10, 90, 'Usable Terrain'), (24, 26, 60, 'Movement'), (24, 42, 60, 'Launch')],
  0x1d98c: [(22, 10, 70, 'Start Action'), (22, 26, 70, 'Action Cost'), (23, 42, 44, 'Attack'), (23, 58, 44, 'Move'), (23, 74, 44, 'Arms'),
            (23, 90, 44, 'Refit'), (23, 106, 44, 'Split'), (23, 122, 44, 'End')],
  0x1fd74: [(17, 146, 16, 'All'), (72, 146, 10, ''), (99, 146, 24, 'Sort'), (6, 163, 38, 'Next'), (48, 163, 38, 'Prev')],
  0x22ab4: [(23, 10, 60, 'On Board')], 0x23a18: [(23, 10, 60, 'Carrying')], 0x2497c: [(24, 10, 60, 'Can Join')],
  0x25da0: [(22, 10, 40, 'Name'), (22, 26, 40, 'Type')], 0x26640: [(23, 10, 60, 'Can Refit')],
  0x2f874: [(9, 66, 16, 'All'), (64, 66, 10, '')], 0x32158: [(7, 146, 21, 'Max'), (33, 146, 10, '')],
  0x34028: [(21, 10, 40, 'Move'), (21, 26, 40, 'Clear')],
  0x348c8: [(22, 10, 38, 'Load'), (22, 26, 38, 'Unload'), (22, 42, 38, 'Refit'), (22, 58, 38, 'Split')],
  0x35588: [(12, 58, 30, '~Defense'), (12, 74, 30, '~Hit'), (12, 90, 30, '~Evade'), (136, 240, 32, 'Points')],
  0x3d5c8: [(23, 10, 60, 'In Hangar')],
  0x3e52c: [(104, 224, 24, 'Fed.'), (128, 224, 48, 'Zeon'), (176, 224, 24, 'Pick'), (200, 224, 40, 'Cancel'),
            (16, 240, 40, 'Status'), (56, 240, 24, 'OK')],
  0x4658c: [(40, 224, 24, 'Data'), (64, 224, 24, 'Map'), (88, 224, 24, 'Sort')],
  0x4e5ec: [(24, 10, 30, 'Name'), (24, 42, 30, 'Order'), (24, 58, 30, 'Type'), (24, 74, 30, 'Level')],
  0x4f414: [(24, 10, 30, 'Up'), (24, 26, 30, 'Down')]},
 'DATA/COMBAT.BIN': {
  0x48: STAT, 0x8088: PILOT,
  0xcce8: [(8, 18, 16, 'No.'), (40, 18, 14, ''), (127, 42, 40, 'Turns:'), (80, 224, 32, 'Units'), (112, 224, 32, 'Goals'),
           (144, 224, 24, 'Add'), (192, 224, 40, 'Quit')],
  0x14d48: [(20, 10, 57, 'Federation'), (20, 26, 57, 'Zeon')], 0x15a00: [(24, 10, 44, 'Quit'), (24, 26, 44, 'Cancel')],
  0x17020: [(8, 10, 172, "You can't change players here.")],
  0x18724: [(24, 10, 38, 'Win'), (24, 34, 38, 'Lose'), (80, 88, 16, 'All'), (8, 98, 30, 'Goal'), (8, 114, 30, 'Now')],
  0x1c67c: [(24, 10, 36, 'Kills'), (24, 26, 36, 'Escape')],
  0x1d0bc: [(0, 163, 36, 'Next'), (36, 163, 36, 'Prev')],
  0x207cc: [(0, 163, 32, 'Points'), (32, 163, 36, 'Next'), (68, 163, 36, 'Prev')],
  0x257d8: [(0, 99, 16, 'All')],
  0x2645c: [(24, 10, 52, 'New Units'), (24, 26, 52, 'New Crew')],
  0x29500: [(0, 163, 40, 'Next'), (40, 163, 40, 'Prev')],
  0x2c120: [(24, 10, 52, 'Unit List'), (24, 26, 52, 'Pick Unit')]}}
U = LABELS['DATA/UN_DATA.BIN']
LABELS['DATA/CHANGE.BIN'] = {
  0x48: [(32, 10 + 16 * i, 56, t) for i, t in enumerate(['Captain', 'Officer', 'Operator', 'Helmsman', 'Gunner', 'Comms', 'Mechanic', 'Medic'])],
  0x2948: U[0x1414c], 0x9d08: U[0x1fd74], 0x118d8: U[0x2f874], 0x141bc: U[0x32158], 0x1608c: U[0x34028], 0x1692c: U[0x348c8],
  0x175ec: [(22, 10, 54, 'Unit List'), (22, 26, 54, 'Crew List')],
  0x18284: [(104, 224, 24, 'Fed.'), (128, 224, 32, 'Zeon'), (160, 224, 24, 'Info'), (56, 240, 24, 'OK')],
  0x202e4: [(8, 236, 36, 'Next'), (44, 236, 36, 'Prev'), (80, 236, 24, 'Sort'), (136, 240, 32, 'Points')],
  0x28324: U[0x25da0], 0x28bc4: [(32, 10, 56, 'Pilot')], 0x2b4c4: [(32, 10, 56, 'Pilot'), (32, 74, 56, 'Gunner')],
  0x2ddc4: [(32, 10, 41, 'Pilot '), (32, 26, 41, 'Pilot ')],
  0x306c4: [(32, 10, 41, 'Pilot '), (32, 26, 41, 'Pilot '), (32, 42, 41, 'Pilot ')]}
# DATA/COMPLETE.BIN: picture -> [(x, y, width, height of the old word, text colour, centred?, English)]
COMPLETE = {
 0x1c: [(98, 225, 44, 14, 1, 1, 'Saved'), (178, 225, 42, 14, 1, 1, 'Preset')],
 0x2019c: [(15, 41, 62, 15, 7, 0, 'Points Now'), (15, 57, 85, 15, 7, 0, 'Unit Points'), (78, 200, 20, 15, 7, 0, '~Units'), (143, 225, 48, 15, 7, 0, 'Unit List')],
 0x807c: [(128, 16 * i, 128, 16, 1, 0, t) for i, t in enumerate(
     ['13th Independent Unit', 'Main Federation Force', 'Strategic: Char Unit', 'Mobile: Naval Intel.', 'Assault: Char Unit', 'Earth Occupation HQ',
      'Strategic: Ral Unit', 'Strategic: Conscon Unit', "Mobile 7th: M'Quve Unit", 'Mobile Space HQ', 'Strategic Space HQ', 'Zeon Supreme HQ',
      'Special Mixed Unit'])]
   + [(0, 128, 55, 16, 1, 0, 'Save Data'), (56, 128, 16, 16, 1, 0, '~Unit'), (1, 145, 78, 14, 1, 1, 'Pilot List'), (81, 177, 45, 14, 1, 1, 'Cancel'),
      (225, 209, 29, 14, 1, 1, 'Back')],
}
