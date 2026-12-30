# Mobile Suit Gundam: Perfect One Year War (PlayStation) — English Translation

An English fan translation of *Kidou Senshi Gundam: Perfect One Year War* (機動戦士ガンダム PERFECT ONE YEAR WAR, Bandai,
1997, SLPS-00920) for the Sony PlayStation, by **shadwolf-labs**: a strategy game that covers the whole One Year War.

**Also known as:** Kidou Senshi Gundam: Perfect One Year War. **Platform:** PlayStation (PS1 / PSX).

**Current version: 1.0.1** (29 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![The title screen](screenshots/title.png)
![The opening movie](screenshots/movie.png)

![A story scene](screenshots/story_scene.png)
![A voice on the battle map](screenshots/map_voice.png)

![The unit list](screenshots/unit_list.png)
![A 3D battle](screenshots/battle.png)

## Translated

- English subtitles for the speech in the movies; songs are not subtitled
- English subtitles for the voices in the story scenes, on the map and in battle (about 2,700 lines)
- Menus, map commands and messages, unit, weapon, pilot and stage names, win and lose conditions
- The story narrations and the stage title cards
- The memory card screens and messages
- The versus mode's screens
- The staff roll and the page after it
- The title screen (with a credit line)

Names follow the official English names of *Mobile Suit Gundam* (Amuro Ray, Char Aznable, Bright Noa, Sayla Mass ...).

## Patching

Only Track 1 changes; Track 2 stays as it is. Your copy must be the Redump image:
`Mobile Suit Gundam - Perfect One Year War (Japan) (Track 1).bin`.

1. Download `Mobile.Suit.Gundam.Perfect.One.Year.War.English.1.0.1.xdelta` from [Releases](../../releases/latest).
2. Apply it to Track 1 with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta patcher.
3. Give the patched file the original Track 1's name (or edit the `.cue` to match) and start the game from the `.cue`.

The patch refuses a file that is not the right dump.

| Track 1 | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Original (Redump) | 745,195,920 | E5C02966 | d3aafa84c379ac5032c47e0fc3dae866 | 06c7b9f9a2df375329f1ae011f298f9df4e82207 |
| English 1.0.1 | 745,195,920 | 56509127 | 57e43af2895511e29b636856b960dec3 | 822dc6f03981ce84792b4b584e021b339c705a8a |

The patched game is meant to run on a real PlayStation; the emulators used in making it were PCSX-Redux and DuckStation.

## Notes

- Some menu words, weapon and unit names are short forms, because the game's fields are small (BM RIFLE = beam rifle).
- The game does not give the reading of some staff names in the staff roll; those use the most likely one.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, NumPy). No game data
is included in this repository. Put the Redump files in the project folder, extract the disc's files to `work/disc`
(`tools/disc.py`); then `python -X utf8 tools/release.py 1.0` makes the patch. [`NOTES.md`](NOTES.md) describes the game's
formats and the techniques used.

## Version history

- **1.0.1** (2026-12-29): fixes voice subtitles in the story scenes, on the map and in battle that could show only a black
  box with missing text on an original PlayStation. Apply this patch to the original Japanese disc, not to a disc
  already patched with 1.0.
- **1.0** (2026-12-23): first release.

## Credits

Translation and tools by shadwolf-labs. Fonts: Cabin (SIL Open Font Licence) and DejaVu (Bitstream Vera licence), see [`tools/fonts`](tools/fonts).

*Mobile Suit Gundam* © SOTSU AGENCY / SUNRISE, game © BANDAI 1997. This is an unofficial fan translation; it contains no game data.
