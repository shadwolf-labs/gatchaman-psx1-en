# Science Ninja Team Gatchaman: The Shooting (PlayStation) — English Translation

An English fan translation of *Kagaku Ninja-Tai Gatchaman: The Shooting* (科学忍者隊ガッチャマン THEシューティング,
Bandai / D3 Publisher / Warashi, 2002, SLPS-03444) for the Sony PlayStation, by **shadwolf-labs**.

**Also known as:** Kagaku Ninja-Tai Gatchaman, Battle of the Planets. **Platform:** PlayStation (PS1 / PSX).

**Version 1.0** - download the patch from the [Releases](https://github.com/shadwolf-labs/gatchaman-psx1-en/releases) page.

## Screenshots

![Title screen](screenshots/title.png)
![Stage select](screenshots/stage_select.png)
![Story scene](screenshots/story.png)

## Translated

- All story scenes for Ken, Joe, Jun and Jinpei and the final mission
- Memory-card messages and the save title shown on the console's memory card screen
- Title screen ("Science Ninja Team Gatchaman: The Shooting", with "Translation by shadwolf-labs")
- Stage-select name plates and the boss title cards
- Menus, options, HUD and ranking were already in English

The game has no spoken dialogue (music and sound effects only), so there are no subtitles.

Names follow the original Science Ninja Team series (Ken the Eagle, Joe the Condor, Jun the Swan, Jinpei the
Swallow, Ryu the Owl, Berg Katse, Galactor, Dr. Nambu, God Phoenix), not *Battle of the Planets* / *G-Force*.

## Patching

Apply the patch to the Redump dump of the game with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher)
or another xdelta patcher, and keep your `.cue` next to the patched `.bin`. The patch refuses a file that is not
the right dump.

1. Make a copy of your `.bin` (the patcher may overwrite the file it patches).
2. In Delta Patcher: "Original file" = your `.bin`, "XDelta patch" = the `.xdelta`, then "Apply patch".
3. Load the `.cue` in your emulator, or burn the `.bin`/`.cue`.

| Your copy | Size | CRC32 | MD5 |
|---|---|---|---|
| `Simple Character 2000 Series Vol. 08 - Kagaku Ninja-tai Gatchaman - The Shooting (Japan).bin` ([Redump](http://redump.org/disc/3420/)) | 176,863,344 | 8E2BD779 | c2c660722609393075a6c0273803c610 |
| After patching (English 1.0) | 176,863,344 | 8DBE2BCC | aef32c56f9c0fd96d1315aa070c2d6f0 |

The patch was tested with Delta Patcher. The patched game was tested in DuckStation and is meant to run on a real
PlayStation. (PCSX-Redux freezes on this game after the PlayStation logo, with or without the patch.)

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game (Python 3, Pillow, numpy).
No game data is included in this repository. Put the `.bin`/`.cue` in the project folder, extract the disc files
with `python -X utf8 -I tools/disc.py extract "<game>.bin" work/disc`, then `python -X utf8 tools/build.py NAME`
writes `test_NAME/`, and `python -X utf8 tools/release.py VERSION` makes the patch. [`NOTES.md`](NOTES.md)
describes the game's formats and the techniques used.

## Credits

Translation and hacking: shadwolf-labs.
Fonts: DejaVu (see `tools/fonts/LICENSE_DEJAVU`).
*Kagaku Ninja-Tai Gatchaman* © Tatsunoko Production; the game © Bandai / D3 Publisher / Warashi 2002. This is an
unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- 1.0 - First release.
