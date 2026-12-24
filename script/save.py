"""Save / load screen messages (SAVE/SAVEFONT.BIN), number: English. '<' = 2 pixels, '>' = back 1 pixel, texts beginning with '=' are centred in the old width."""
S = {0: 'Save', 1: 'L>oad', 2: 'C>op>y', 3: 'Del.', 4: 'Free Blk.', 5: 'Area<1', 6: 'EXIT', 7: 'Title', 8: '=Hira', 9: '=Kata', 10: '=ABC', 11: 'KJ', 12: 'OK',
     13: 'EXIT', 14: 'Checking the memory card...', 15: 'There is no memory card in slot 1.', 16: 'There is no memory card in slot 2.',
     17: 'The card in slot 1 is damaged.', 18: 'The card in slot 2 is damaged.',
     19: 'Too few free blocks on the card in slot 1.', 20: 'Use another card, or delete data you', 21: 'no longer need from it.',
     22: 'Too few free blocks on the card in slot 2.', 23: 'Choose a save area.', 24: ': save here?', 25: ': overwrite it?', 26: 'Working...',
     27: 'Until done, do not reset, switch off the power', 28: 'or pull the card.', 29: 'Save complete.', 30: 'Could not save.', 31: 'Choose a file to load.',
     32: ': load it?', 33: 'If you reset', 34: 'Load complete.', 35: 'Could not load.', 36: 'Choose the area to copy.', 37: 'Cancel?',
     38: 'Choose where to copy it.', 39: ': copy here?', 40: 'Choose a file to delete.', 41: ': delete it?', 42: 'Name the file yourself?',
     43: 'Could not format it.', 44: 'Copy complete.', 45: 'Could not copy.', 46: 'There is no file.', 47: 'File deleted.', 48: 'Delete failed.',
     49: 'this save', 50: 'will be lost.', 51: '<<<<Yes', 52: '<<<<No', 53: 'Area<2', 54: 'Area<3', 55: 'Quick save complete.', 56: 'or turn off the power,',
     57: 'This card is not formatted. Format it?', 58: 'File 1', 59: 'File 2', 60: 'File 3', 61: ' ',
     **{62 + i: str(i) for i in range(10)},
     76: 'Choose a card slot to use.', 77: 'No free blocks on the card in slot 1.', 78: 'No free blocks on the card in slot 2.',
     79: 'Quick Load', 80: 'Quick Save', 81: 'Quick load complete.', 82: 'Quick save now?', 83: 'Quick load now?', 84: '1P', 85: '2P', 86: 'COM',
     87: ": save this side's units?", 88: ": loads this side's units."}

# save names (also on the console's memory card screen): full width letters, stage list 16 at most with the number, forces 15 at most
STAGES = ['Gundam Rising', 'Destr. Gundam', 'Vote: Attack', 'Re-Entry', 'Garma Strikes', 'Winds of War', 'Fly, Gundam!', "Garma's Fate", "Zeon's Threat",
          "Sayla's Agony", 'Secret Mine', "Ral's Attack", 'Sorrow&Hatred', "M'Quve's Trap", 'Save Matilda', 'The Tri-Stars', 'Odessa Battle', 'Char Returns',
          'The Atlantic', 'Jaburo', 'Space Decoy', 'Breakthrough', 'Side Six', 'Solomon', 'Big Zam', 'Texas Duel', 'Challia Bull', 'Lalah', 'A Cosmic Glow', 'A Baoa Qu']
PSTAGES = ['Gundam Rises', 'Enemy Waits', 'Vote: Attack', 'Re-Entry', 'Surrounded', 'Winds of War', 'Supply Unit', 'To the Sea', 'Paradise', 'Death Desert',
           'Desert Fight', 'Hot Battle', 'Highlands', 'Mining Zone', 'Save Medeas', 'Odessa Eve', 'Island', 'Nightmare', 'Jungle Fort', 'Racing Wind',
           'The Horizon', 'Burning Sand', 'Shore Attack']
PNUM = list(range(1, 17)) + list(range(10, 17))
FORCES = ['13th Unit A', '13th Unit B', '13th Unit C', '13th Unit D', 'Main EF Force', "Char's Unit", 'Sea Intel. Unit', 'Char Assault', 'Earth HQ', "Ral's Unit",
          "Conscon's Unit", "M'Quve's Unit", 'Mobile HQ Unit', 'Strategic HQ', 'Zeon Supreme HQ', 'Special Unit']
NODATA = 'No data'
