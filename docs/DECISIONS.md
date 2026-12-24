# Decisions

User decisions are in docs/PLAN.md ("Decisions made by the user"). Decisions taken while working
unattended go here, each with how to reverse it.

## 2026-12-22 night (Claude Code, unattended)
- Stage names = the English titles of the matching TV episodes (list: Wikipedia, which does not name its source; they match what I know of
  Bandai's release). Shortened: "Across the Atlantic Ocean" -> "Across the Atlantic". "Black Tri-Star" -> "Black Tri-Stars" (glossary).
  Reverse: script/names.py STAGES.
- Unit names shortened to fit 81 pixels: A/B parts = "Guncannon A", "Gundam B", "Guntank B" (the game itself writes ガンタンクA);
  Satellite Missile -> "Sat. Missile", Salamis Capsule -> "Salamis Pod", H-Bomb Missile -> "H-Bomb", Gundam Hammer -> "G-Hammer".
  Reverse: script/names.py UNITS.
- Minor pilots' spellings were drafts (checked online 2026-12-23, see the end); 士官 = Ensign, 軍務官 = Officer.
- Menu letters: Cabin Condensed Bold, the subtitle font of the earlier projects, instead of the game's wide thin letters: more text fits.
  Reverse: font() in tools/engtext.py.
- Menu words are short because their places are fixed (script/menulabels.py): 補充 = Add, 配属変更 = Move, 配属解除 = Clear, 指揮能力 = Orders,
  OP能力 = Radio, 指揮官 = Officer, 勝利条件 = Win / Goals, 敗北条件 = Lose, 詳細 = All, 行動力 = Action. Reverse: edit that file.
- Transcription runs on the processor (6 threads, low priority) because another project's job fills the graphics card.
- Weapon names in 9 capitals (script/names.py WEAPONS, SHORT): BM = beam, SABR = saber, MISSL / MSL = missile, SCAT = scatter, L- / H- = light / heavy,
  格闘 = MELEE, 機関砲 = AUTOGUN, 主砲 = MAIN GUN. Reverse: edit that file, build again.
- Map messages: my own wording, two lines at most (MSGS in script/names.py). 降車 = disembark, 艦載 = dock, 搭載 = load, 換装 = refit, 分離 = split, 放棄 = drop.
- Story narrations (43 texts): same number of lines as the original so the scroll keeps its time. Text 1 of the original showed a programmer's
  leftover ("//char *word31 =") as blank line: left empty. Reverse / edit: script/parallel.py.
- Map command words of 24 pixels: C-Atk = counterattack, Arms = weapons, Line = line of fire, Prv / Nxt = previous / next, Alt. = altitude.

## 2026-12-23 (Claude Code, unattended)
- Short names on the save screen and on the COMPLETE pages, because the fields are small (script/save.py, script/names.py). Reverse: edit, build again.
- Movie subtitles stand in the lower part of the picture, in a black outline without a box: there is no text of the game below them.
  Wording: script/movies.json. Movies that are only music (G01, G12) have none. Unclear lines under loud music are listed in docs/progress.md.
- "Uragan" (M'Quve's adjutant), not "Uragang". Reverse: script/names.py, script/movies.json.
- Staff roll: usual readings of the names; for the game staff, who use joke names, the readings are guesses (Tokisada Genzai, Gyorai Junjo ...).
  Long job titles shortened: "Asst. Animation Dir.", "Dir. of Photography", "Key Anim.", "Gundam & Zaku Cockpits". Reverse: script/staff.py.
- Whisper runs on the graphics card in float16, one model of ours at a time, and waits while two jobs run on the PC.
- Voice lines: short, natural wording; pure shouts and laughter have no subtitle. Ranks: 少佐 Char = Commander, 大佐 = Captain, 大尉 / 中尉 = Lieutenant (Ral, Challia Bull,
  Woody, Matilda, Sleggar), 少尉 = Ensign. The enemy is "Trojan Horse" for White Base (木馬). Reverse / edit: script/voices_src/*.txt, then work/mkvoices.py.
- Versus end menu: "Save / New Rematch / Same Rematch / Quit" ("Save" = save the units; 48 pixels of room). Reverse: tools/versus.py.
- User, 2026-12-23: watch the disk space, clean up old files regularly. Memory snapshots and raw frames of old tests deleted; screenshots and logs kept.

## 2026-12-23, morning (unattended)
- Second listening of 337 clips, one by one, with large-v2, anime and kotoba: a line got a subtitle when at least two agree (or one is clear and the scene fits). Pure screams, laughs, breaths: none.
  Reverse: put '-' for that clip in script/voices_src/*.txt, run work/mkvoices.py.
- Dozle's "yarase wa sen zo": "Never! Not to the likes of you! Never!" / "The glory of Zeon! My own pride! I'll never let you take them!" "Tongari boushi" (Elmeth) = "the Pointed Hat". "N Field" = "Field N".
- Narrations: "Rum sen'eki" = Loum; Ral/Ryu "aiuchi" = "Ral fell to Ryu, who was gravely wounded too" (Ryu dies later).
- Completion lines on the last page: letter size 14 instead of 17, so the "p" isn't cut (tools/staffroll.py rates()).

## 2026-12-23, evening
- User: GitHub project name = gundam-poyw-psx1-en.
- 24 minor pilots respelled after the cast lists of the 2001 English version (user's naming rule; sources in docs/GLOSSARY.md):
  Illusin, Gabala, Camilla, Callahan, Kal, Ghien, Giyal, Craft, Clink, Guevil, Cowal, Sunmalo, Shin, Dellamin, Buttsham, Hamble, Beebe, Habe,
  Marshy, Meyer, Madison, Mulligan, Lasa, La Coque. Callahan (カラハ) and Ghien (ギーン) are matched by sound. The user's own list wins where the
  cast list differs (Bright Noa, Fraw Bow, Kycilia, Sleggar). Reverse: script/names.py, script/voices_src/c.txt + d.txt.
- Staff joke names: the credits page raido.moe/staff/ps1/ps1_mobile_suit_gundam_perfect.html has the same characters as ours but no readings; ours stay.
