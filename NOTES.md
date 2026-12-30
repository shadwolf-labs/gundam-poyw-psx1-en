# Technical notes - Mobile Suit Gundam: Perfect One Year War (PS1, SLPS-00920)

First survey 2026-12-22 (from the Claude app, scripts in tools/survey/).

## Disc
- Track 1 MODE2/2352 data, volume GUNDAM, 318,259 sectors; Track 2 CD audio (3.3 MB). **Redump-verified 2026-12-22** (data track:
  SHA-1 06C7B9F9A2DF375329F1AE011F298F9DF4E82207, CRC E5C02966, libretro mirror of the DAT, SLPS-00920). Track 2 (audio) is
  not in that list: SHA-1 E3088B16C535EB22841A15C35DFC6E8E0B95A00C, for the record.
- Folders (files / size): PRG 12 (2.7 MB, the programs as .BIN overlays), DATA 25 (7.2 MB: FONT.BIN, UN_DATA.BIN /
  UN_DATA0.BIN (units), UNITUP, COMBAT, CHANGE, COMPLETE, OPTION, SMAP1-6/STAGEMAP, WINDOW, SUNRISE.BIN 4 MB ...),
  BIN 29 (66 MB: PIC.BIN 14 MB, VRAM.BIN 28 MB, ENDPIC, MAPLOC/MAPREV, STAFF/STAFF2, **SUBTIT.BIN** 317 KB,
  TITDATA, SOUND/SNDATA/SSE/VB banks ...), OPTION 8, SAVE 19 (SAVEFONT.BIN, character TIMs), PARALLEL 3,
  3DDEMO/3DMAP1-4/3DUNIT1-3/PLYDATA*/M2DAT1-4/WEAPON (3D battle data), STR1 18 + STR2 19 movies (340 MB),
  VOICE1-3 84 voice STRs (170 MB, e.g. 3002.STR).
- 121 STR files in all (510 MB) - movies + voice clips.

## Text (binscan.py)
- Plain Shift-JIS in the programs: PRG\PARALLEL.BIN (~1,800 chars: story narration "地球の周りには、巨大なスペース
  コロニーが浮かび..."), PRG2D.BIN (system messages ending in ＠: "その兵器は使用できません＠"), SUB2D.BIN (unit part
  names "ガンタンクＢパーツ"), SAVE.BIN (memory card), OPTION\PARALLEL.BIN. About 3,500 characters found as plain
  text so far.
- The rest (unit names/data, events, map names) is probably in DATA\*.BIN in the game's own font codes
  (FONT.BIN) - to find. Expect a medium-size strategy-game script (menus + unit data + events) plus movies.
- BIN\SUBTIT.BIN: name suggests the movies already show Japanese subtitles (pictures?). If so, our English
  replaces them in place.

## Voices / movies
- STR1/STR2: ~37 movies (340 MB, ~18 min estimate); VOICE1-3: 84 voiced clips (170 MB). Subtitles for speech
  without on-screen text.

## Related English work
- None found for this game.

## Findings 2026-12-22 (Claude Code) - correct the survey where they differ
- **BIN\SUBTIT.BIN is NOT movie subtitles**: it holds stage title cards. 31 TIM pictures, one every 0x2800 bytes: the first
  is "STAGE 0123456789", the other 30 are 4-bit 256x64 titles (ガンダム大地に立つ!!, 大気圏突入 ... 宇宙要塞ア・バオア・クー; all 30 looked at).
  A long title wraps to the next line of the picture. PARALLEL\STGT.BIN (99 TIMs) holds more of the same (敵防御線を突破せよ, 海へ ...),
  presumably the titles of the "parallel" (what-if) stages; one of its 7 contact sheets looked at.
- **Many menus are pictures**: DATA\UN_DATA.BIN = 26 TIMs, green unit/crew/weapon windows with the Japanese labels drawn in.
- DATA\FONT.BIN = 3 TIMs (after a 16-byte header): window parts + labels, icons + small letters, and a letter sheet
  (kana, A-Z, digits, a few hundred kanji). OPTION\FONT.BIN has the same size but different bytes. How text picks its
  letters from the sheet is not known yet. BIN\CPTIM.BIN = crew faces, no text.
- Plain Shift-JIS (tools/textscan.py -> work/textscan.tsv): PRG\PARALLEL.BIN 49 strings (story narration, | = new line,
  %%% line then ! at the end), OPTION\PARALLEL.BIN 1, PRG\PRG2D.BIN 88 (messages), PRG\SUB2D.BIN 217 (names, prompts),
  PRG\SAVE.BIN a few. Raw scan counts: some hits are noise (all of SUNRISE.BIN, most of SAVE.BIN).

## Tools copied 2026-12-22
- From ..\Mobile Suit Gundam 2.0 and ..\Mobile Suit Gundam (disc, redux + plans, DuckStation, asr, movies, voices, cards,
  release ...) and D:\Claude\Cosmowarrior Zero (sjisscan, textscan, vrammatch, ramfree, font8). Only paths.py is adapted;
  moviesubs, stagevoice, cardmsg, credits, titlecredit, build_disc, release still hold the OTHER games' addresses - adapt
  before use, never run as they are.
- Where to borrow more: Shift-JIS text rewrite + English font hook: Cosmowarrior Zero (exepatch, battletext, unlocktext);
  labels drawn in 4-bit pictures: Yamato PSX (uitext); two letters per character slot: Yamato PSX\Game 3 (menutext,
  pairfont, chartable); many voice clips: Macross VFX2 (voicesubs, memcheck).

## Program layout, text, voices (Claude Code, 2026-12-22, second look)
- Main program SLPS_009.20 at $80010000 (Sony GsLib/libgpu/libcd). Overlays PRG\*.BIN all load at **$8007E7C4** (word 0 = overlay number).
  tools/disov.py disassembles by address and finds users of an address. Order seen: TITLE -> PICT (stage card, story still + voices)
  -> SUB2D (stage menu) -> PRG2D (map) / PRG3D (battle) ... MOVIE.
- **Game text = u16 letter codes, 0 ends.** Table at $80045FD8, 681 entries of 12 bytes {u16 page + palette bits, u16 w, u16 h, u8 u,
  u8 v, u16 clut x, u16 clut y}; the 8x12 letters are cells of the sheet FONT.BIN+0x10210 (VRAM 768,0, 32 x 15). Letters are copied
  one by one with MoveImage ($80023C50) into window pictures, each 8 pixels wide: SUB2D $8008B95C(code, x, y). tools/glyphs.py decodes
  (character list read by eye) and writes work/strings.tsv: SUB2D 376, PRG2D 252, OPERATE 30, PARALLEL 31 raw hits, some of them noise.
  Capitals A-Z and digits exist, small letters do not. Not all calls checked: PRG2D/OPERATE have their own copies of the routine (guess).
- Records: stage names SUB2D 0x4D59C, 30 bytes each (14 letters + 0; 31 story + 60 or so parallel); unit names 0x5889x, 22 bytes each
  (10 letters + 0), same list in PRG2D 0x7B2xx; win/lose conditions 0x4DECA...; crew roles 0x5B394, 16 bytes each.
- Plain Shift-JIS prompts in SUB2D (0x1094...) are drawn with the BIOS kanji font ($8008ABD4). SUB2D 0x3C0-0xE74 is a second name list
  without voicing marks (カンタム＆＆); use not known yet.
- **Voices**: 84 files x up to 32 XA channels (18.9 kHz mono) = **2,629 clips, ~7,300 s of sound** (tools/voicescan.py ->
  work/audio/voice, voices.tsv), not 84. $8001B1D8(file, channel) plays now, $8001B26C(file, channel) prepares and $8001B4A4 starts;
  file name table $80047FC4, length table $80048138 (32 words per file, 1/100 s). Countdown in vertical blanks at gp+0x80. Files are
  looked up by name each time. Callers: PICT, PRG2D (8+), PRG3D, PARALLEL, DEMO2D. The first story scene has faces and voices but no
  text on screen, so voices need subtitles.
- Free memory: zero in the story scene AND the stage menu: $8006634C-$80076F60 (68 KB), $801C9510-$801E9000 (129 KB), others. Map and
  battle not checked yet - do not use before that.
- Movies: 37, 1,162 s. G00 = opening narration (checked with large-v2).

## Emulator driving
- captures/m3/e.sstate = stage 1 menu, captures/m1/e.sstate = first story scene. The menus use a pointer (1 pixel per frame):
  plan mouse.lua, YM_DO="FRAME:BUTTON:HOLD,...", YM_BP="FRAME:ADDR:MAX:BYTES" (needs YM_REDUX_ARGS="-interpreter -debugger").
- YM_REDUX_ARGS="-dynarec" also works for plain runs (stage menu checked only).
- Whisper on this PC's card (RTX 5070): int8 formats crash (cuBLAS NOT_SUPPORTED); float16 works size-wise; two float32 large models
  do not fit in 12 GB and crawl. work/asr1.sh waits for room.

## English names (Claude Code, 2026-12-22 night; tools/engtext.py, script/names.py, tools/build_disc.py)
- Name records keep place and size: {u16 marker, u16 0, ASCII, 0}. Marker 0x8000|n unit, 0x9000|n stage, 0xA000|n pilot. A marker
  below 0x8000 can be mistaken for two ASCII letters. Records: units SUB2D 0x588EC / PRG2D 0x7B238 (144 x 22 bytes), stages
  SUB2D 0x4D59C (30 x 30; 0x4D920... = the parallel mode's, still Japanese; OPERATE 0x2314 has a copy, not done), pilots SUB2D 0x5808C /
  PRG2D 0x7A984 (115 x 16, 8x8 letters: codes 67... in Japanese alphabet order, tools/glyphs.py SMALL).
- New file PRG/ENG.BIN, loaded once at boot to **$801FC800** by a stub in unused libgpu code ($80022344, 976 bytes nobody calls;
  called from $80012528). Contents: letter table, letter bits, widths, SUB2D drawing (composes the whole name in memory, LoadImage).
  $801FC000-$801FC7FF is NOT free: the largest sound file (23 sectors to $801F1000) ends exactly at $801FC800 and wiped the first version.
  Stack low point seen $801FF930. $8004B338-$8004C364 is the interrupt stack, not free.
- PRG2D draws each letter as a sprite: three loops patched ($8009F804 unit, $8009F9A4 + $800A2F64 pilot); codes 0x400+ use our letter table.
  Letters for them: 40 lines added to the sheet in FONT.BIN (VRAM 768,184: empty on all screens seen). FONT.BIN grew by 3 sectors, so it
  moved to the empty sectors at the end of the track (150 there, 101 left).
- Room: unit name 81 pixels (status box), stage name about 128.
- Quick tests: work/run.sh puts work/ENG.BIN into an older state (mouse.lua YM_FILE=FILE:ADDR); boot from power-on = plan tomenu.lua
  (menu at about frame 11000). FONT.BIN is loaded by SUB2D only; states made before the menu load are fine, later ones lack the letters.
- Lists 3-5 for the SUB2D routine: win text SUB2D 0x4DEC0 (1 x 24 bytes), survive/escape conditions 0x4DED8 (5 x 30), defeat 0x4DF70
  (10 x 36). In Japanese, codes 1-6 there are inline pictures 満 さ が も 自 ％ (VRAM 544,88...).
- Stage list: 78 records (30 original + 48 parallel).
- Menu pictures: tools/labels.py finds the game's letters inside the pictures (position, colour); script/menulabels.py = English per
  picture with the room it has; tools/menupics.py wipes and draws. Done: COMBAT, UN_DATA, CHANGE. The loose words in the bottom rows of a picture are
  button labels, copied by fixed rectangles: they must stay inside their old place.
- Not done: UN_DATA 0x1B50C bottom rows (重力宇宙水中B移B飛歩行軌道..., 16 px each); WINDOW.BIN 0xFBDC (words of the map's command menu,
  cut out piece by piece by PRG2D) and 0x7B1C; WINDOW.BIN 0x17D1C is PRG2D's own copy of the letter sheet (184 lines: does not touch our
  strip at line 184); COMPLETE, OPTION, UNITUP, SAVE, title menu; SJIS messages of SUB2D/PRG2D.
- Pointer positions: from captures/n1-like stage menu state, "Goals" = 10:RIGHT:125,140:UP:12,190:CIRCLE:8; EXIT to the map =
  10:RIGHT:135,150:UP:86,250:CIRCLE:8.
- Whisper on the processor: ASR_DEVICE=cpu, 6 threads, about real time for large-v2 (work/asr1.sh). G03: large-v2 loops -> needs others.
- Map letters (PRG2D) moved: they now stand over the small kana of WINDOW.BIN's letter picture 0xFBDC (VRAM 704,232...), not in a strip added to
  FONT.BIN. Every text that used the small kana had to become English for that: pilots, weapons, short unit names.
- Weapon and short unit names: single-byte codes, 9 letters at most, 10-byte field, 8x8 capitals of the game. Three tables, same in both programs:
  weapons 130 x 42 bytes (PRG2D 0x72EA6, SUB2D 0x505AE), weapons 145 x 18 (0x7440E / 0x51B16), units 144 x 162 (0x74E64 / 0x5256C).
  Codes: 0-9 = 56-65, '-' = 67, A-Z = 148-173, '.' = 179; our space = 147 (cell 120,248 emptied in FONT.BIN and WINDOW.BIN).
- Battle screen (PRG3D 0x8009EA60): copies letter cells out of the sheet; it knew only A-P, S, digits and kana. Patched at 0x8009EAA8 for Q-Z and '.'.
- Map messages (PRG2D): table 0x800ECEF8, 6 bytes each = box width in 16 pixels, lines, first line; lines 0x800EC450, 31 bytes each (Shift-JIS in
  the original, now ASCII); drawn line by line by 0x80087A2C, replaced by our ENG+16. The message number is the word 0x80141538 (-1 = none): set it
  in a map save state to see any message (YM_FILE with a 4-byte file).
- Copies of the letter pictures also in OPTION/FONT.BIN and 3DMAP4/3DTES.BIN; UN_DATA0.BIN is a copy of UN_DATA's first picture (not patched yet).
- Unit data page (Units > pick one > Data) has Japanese labels (行動 防御 命中 回避 移動 索敵 レーダー 熱源探知 目視 / 搭乗 搭載 艦載 換装 分離 武器 特殊):
  not found as letter codes in SUB2D yet.
- captures/ folder names get reused: always use a new name, or an old e.sstate is picked up without a warning.
- Letter codes 0-55 are whole words, one cell each in the letter picture (704,0): tools/mapwords.py + script/mapwords_list.py repaint them with
  our 3 pixel wide letters (tools/tinyfont.py), in FONT.BIN and WINDOW.BIN; also the map window picture (FONT.BIN 0x10 = WINDOW.BIN 0x7B1C).
- Same picture in several files: UN_DATA0.BIN is what the unit data page loads (not UN_DATA.BIN). tools/menupics.py copies labels to all twins.
- PARALLEL.BIN (part 11 of the game): world map + scrolling narration + branch choice. tools/narration.py: text (script/parallel.py) typed by
  0x80080F38, one call per letter; ASCII goes to our routine at 0x80081294 (two letters per call = same speed as one Japanese letter);
  '%' = scroll on, '!' = end, '^' = ours: jump to the shared ending. Place names: 16 pixel slices of phrases by our routine at 0x8008151C.
- Parts of the game: main program 0x80012E34(part number); table 0x80045748 (8 bytes: file name, start). 4 title, 9 movies, 11 PARALLEL.
  The next part is chosen at 0x80012684 (lw a0, 0x88(gp)). To see any part: in a stage menu state put `ori a0, zero, N` (34 04 00 NN) there and
  leave with EXIT. PARALLEL modes: halfword 0x80088608 (0 = narration, 1 / 0xFFFF = map ...), step 0x80088630, stage 0x80063C48.
- A save state keeps the old resident block (PRG/ENG.BIN at 0x801FC800): after changing it, start from a state made with the new one.

## Movies, voices, staff roll, tests (Claude Code, 2026-12-23)
- Parts of the game (table 0x80045748): 0 PRG2D (map), 1 PRG3D (battle), 2 SUB2D (stage menu), 3 SAVE, 4 TITLE, 5 SUB2D at 0x800A6D20, 6 unit page,
  7 weapon page, 8 PICT (story stills), 9 MOVIE, 10 TITLE, 11 PARALLEL, 12 team select, 13 ENDING, 14 assignment screen, 15 OMAKE.
  The OPTION folder, OPERATE and DEMO2D are never loaded: not translated.
- The menu program's list 0x5B384 (roles) goes through the same letter routine 0x8008C234 as the names.
- Free memory: SUB2D 0x800B25E0 uses 9,664 bytes of stack, down to 0x801FD8C0: ENG.BIN (0x801FC800, 3,988 bytes) must end before that.
  0x801C8000-0x801DFFFF is work space of PRG2D / PRG3D, 0x801E0000 and up = music of the save screen and ending.
- **Movie subtitles** (tools/moviesubs.py, script/movies.json): everything sits inside PRG/MOVIE.BIN at 0x8009FC68-0x800B5468, the end of a
  picture buffer that even the largest picture (0xEE00 bytes) leaves unused. Hooks: 0x8007F3CC (StGetNext -> picture number) and 0x8007F2F4
  (LoadImage of a strip -> letters painted into the strip in memory first). Pictures are 16-bit, 288 x 176 at (16,32), 16 pixel strips, 15 per second. The time comes
  from the picture number in the stream, so a slow drive cannot shift the subtitles. ASCII, 2 lines, 276 pixels at most.
  Movie number: 0x80063D54; table 0x8007F678 (36 bytes each). G10 is never played by the game. No Japanese is burned into any of the 37 movies
  (all looked at as frame sheets). G01 and G12: music only. tools/moviesubs_g2.py = the older copy, not used.
- **Voice subtitles** (tools/voicesubs.py, script/voices/*.tsv): new file PRG/VSUB.BIN, loaded once at boot to 0x8006A758-0x80076F60 (51,208 bytes).
  That is the buffer of the library's kanji print functions, which nothing in the game calls; it was zero in every memory dump taken after start-up.
  Hooks in the main program: 0x8001B200 / 0x8001B294 (play), 0x8001B4B8 (sound really starts), 0x8001B1BC (stop), 0x80029040 (draw, after the picture list).
  Cards change on the game's frame counter (0x8004C3B8), counted from the real start of the sound. Texts are packed in pairs of letters.
  YM_SUBTEST=1 = every clip shows its own number (for tests only).
- **Staff roll** (tools/stafflz.py, tools/staffroll.py, script/staff.py): STAFF.BIN + STAFF2.BIN = blocks of 16,000 bytes, packed pictures 640 x 256
  (pixels half as wide as high), block 0 of STAFF.BIN = the completion rates of the last page. Page 31 is taken from STF30.TIM. Unpacker: ENDING 0x80084968.
  The 40 pages are one long strip; the English lines stand on the places of the Japanese ones. ENDPIC.BIN and PIC.BIN have no text (looked at all).
- Test scripts: work/pwr.sh DISC (power-on to stage menu), part.sh DISC OUT PART STATE [END] ["KEYS"] [EVERY] (open part N; YM_T = seconds allowed), mov.sh (movie N),
  map.sh (map), ds.sh / dsm.sh (DuckStation). mouse.lua: YM_FILE, YM_FILE2, YM_FILE3 = file:address put into memory at the start.
- Whisper: RTX 50 cards cannot do int8 (use float16). anime-whisper is poor under music and on long lines, good on shouts.
  work/asrj.py joins 200 clips into one file with exact clip times and works in batches (method of the user's Z Gundam PS2 project).
- **Voice text groups**: battle lines (files 9001-9026) are always in PRG/VSUB.BIN; story lines are in PRG/VS1.BIN, VS2.BIN ... (32 KB each at most), read by the
  play hook with the game's own loader 0x80014D60 when a clip of another group starts. Checked with the voice check menu: group 1 -> 2 -> 1 works.
- Source of the voice texts: script/voices_src/*.txt ("#0101" = file, "05 text" = clip, "-" = no subtitle, "@3.4 text" = next card at 3.4 s, "~" = check again);
  work/mkvoices.py makes script/voices/*.tsv from it and checks width, reading speed and missing clips.
- **Voice check menu** in the game itself: part 15 (OMAKE), English already: MOVIE / NARRATION / 3DDEMO / VOICE CHECK. The voice number counts all clips in file order
  (0-2846). Open it with work/part.sh DISC OUT 15 STATE; best way to look at any subtitle.
- PICT table 0x800802A8: story picture -> clip. 6001 / 6002 = spoken narrations, 9901-9903 = spoken stage titles.
- KATUSI.TIM (button-code page after the ending), completion lines (STAFF block 0), versus pictures (USTIM / ZNTIM / SWIN_E): tools/staffroll.py, tools/versus.py.
- tools/script_xlsx.py writes script/POYW_script.xlsx. work/clean.sh deletes old memory snapshots of our own tests.
- Battle voices: the map part puts the voice number (file * 32 + clip, 0xFFFF = none) at 0x80079736; PRG3D prepares it at 0x8009D660 and starts it at 0x8008AE94,
  which happens in the launch scenes, not in ordinary shots. Subtitle over the 3D picture checked by forcing a voice there (captures/by1.png).
- work/voice.sh DISC OUT CLIP plays any voice in the voice check menu (needs captures/omk; number at 0x80063CD6 / 0x8007F9EE).
- Narration n on screen: from a PARALLEL state put mode 0 at 0x80088608, step 0 at 0x80088630 and fill the table 0x800863A0 with entry n (map.sh: YM_F1, YM_FILE2, YM_FILE3).
- Whisper on many short clips joined together (work/asrj.py): after a scream large-v2 loops ("aaaa...") and SKIPS the real lines that follow; the anime and kotoba models put
  part of a sentence on the neighbouring clip. Cure: every clip without a subtitle or in doubt again as its own file (0.6 s silence around it), work/asr4.sh, table work/relisten.py -> work/re.txt.
  It found about 105 missed lines. Screams: ASR_EXTRA="--no_repeat_ngram_size 4 --max_new_tokens 80 --temperature_increment_on_fallback None" (3 s instead of 18 s per clip).
- Never name one of our scripts like a Python module (work/re.py broke every other tool in work/).
- 6001_c31 (60 s) has no words (steady sound); 6001_c26 15-21 s is a sound effect.
- Test disc: work/pwr.sh DISC, then work/part.sh DISC omkNN 15 captures/pw_DISC/e.sstate 800 "...,700:LEFT:5" and YM_OMK=omkNN work/voice.sh. Make the state again for each new disc
  (it holds the disc's own text).
- **Sound check** (2026-12-23): work/snd.sh OUT CUE [LATE] records a DuckStation run into the first story scene; work/wavlev.py shows the loudness. Compare with the original disc after
  every change to the voice hook: pictures of subtitles do not show that a voice is silent. Our disc needs about 2.5 s more to start than the original (LATE).
- Bug fixed in t37v: after loading a text group (VS1/VS2.BIN) the play hook did not restore a3 (0 = play, 1 = prepare), so the first clip after each group load was silent.
  The first clip after a group load starts about 1.4 s later than in the original (time to read the group).

## GPU packet size (1.0.1, 2026-12-29)
- A display-list packet may hold at most 16 words, the GPU's command buffer. While the GPU is busy (our black box) a real
  console loses the words beyond it; PCSX-Redux and DuckStation forgive this. 1.0 packed up to 252 words (84 rectangles)
  into one packet, so on an original PlayStation much of the text could be missing. EMIT now closes a packet after 15 words
  (5 rectangles). That needs one more word per 5 rectangles; EMIT silently drops letters when the packet space is full, so
  check the busiest text after any change.
