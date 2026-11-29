# Kagaku Ninja-Tai Gatchaman: The Shooting (PS1, Japan, SLPS-03444) - technical notes

Translation only (not a port), done the same way as the Iscandar translation (..\..\Yamato PSX).
Original disc: `Simple Character 2000 Series Vol. 08 - Kagaku Ninja-tai Gatchaman - The Shooting (Japan).bin/.cue`,
one MODE2/2352 track, 176,863,344 bytes (75,197 sectors), md5 c2c660722609393075a6c0273803c610,
CRC32 8E2BD779, SHA-1 74b22d79a2e572bbf8ecf5da684123683477909a: matches Redump disc 3420 (http://redump.org/disc/3420/, checked 2026-11-29; the site works over http only). (c) Tatsunoko / Bandai / D3 Publisher / Warashi 2002.

## Disc (checked 2026-11-29)
- SYSTEM.CNF boots SLPS_034.44 (PS-X EXE, loads at $800F0000, 0x60800 bytes, entry $80125E48, stack $801FFF00).
- The program opens every file BY NAME (directory + name strings: `data\event\` + `ev1.arc` ...), so a rebuilt disc
  may move files. ZZZ64MB.BIN = 64 MB of padding at the end: room for grown files (tools/build_disc.py).
- Files: DATA/APPEAR (*.APR enemy appearance tables), DATA/DEMO (*.PAD attract-demo inputs), DATA/EVENT/EV1-5.ARC
  (story scene pictures per character; 5 = final), DATA/GALLERY/GALLERY0-7.ARC (art, no text), DATA/GRAPHICS
  (stage, background, title, select, system, font archives), DATA/SOUND/SE.ARC (sound effects), XA.XA (music),
  DATA/ICON.TIM (memory card icon). The program names an unused HANSEN2.XA.
- Rebuild: every file rewritten from work/disc gives a byte-identical disc (same md5); a disc with the program,
  EV1, TITLE and FONT moved into the padding boots and plays (DuckStation).

## Archives and compression (tools/cmp.py)
- .ARC = entries one after another: u32 packed size, u8 padding count, 15-byte name, data (padded to 4 bytes).
- .CMP = the game's own byte-oriented compression, decoder at $800FECD8 (found with a write watchpoint on the
  unpacked title picture): bytes < $80 are literal; $8n extended commands (fills, 2-byte patterns, repeated
  patterns, back-references, literal runs, $8F end); $9n one byte n*17; $An/$Bn back-reference (8/16-bit offset);
  $Cn fill; $Dn/$En fill with n*17; $Fn n literals. Full table in tools/cmp.py. Output limit $800DFFFF.
- tools/cmp.py test: all 908 pictures of all archives unpack, pack with our compressor and unpack identically;
  our packed sizes are within 0.2% of the originals. SE_VB.CMP (sound) is NOT compressed despite its name.
- Every .CMP picture is a standard TIM (4/8/16-bit). tools/tim.py survey -> contact sheets.

## Pictures with Japanese (survey 2026-11-29, captures/survey*, 756 pictures)
- TITLE.ARC BG_TITLE.CMP (16-bit 320x480, shown interlaced at 4:3): banner, THE シューティング, 科学忍者隊 +
  red ガッチャマン logo, ©タツノコプロ. tools/title.py redraws it (Japanese removed by diffusion fill, English drawn
  with DejaVu, letters twice as tall as wide). The packed archive grows 97,188 -> 100,224 bytes: loads fine.
- SELECT.ARC n_NAME.CMP (4-bit 216x48): 大鷲の健 / コンドルのジョー / 白鳥のジュン / 燕の甚平 (big), with the English
  "KEN THE EAGLE" etc. already under it. tools/names.py: big line -> KEN / JOE / JUN / JINPEI.
- STAGE1B-4B.ARC nB_A_EV.CMP (4-bit 256x96, transparent background): boss title cards 鉄獣タートル・キング,
  狙撃集団ヘビーコブラ, 鉄獣スネーク828, 鉄獣マグネチェック. tools/names.py (names to be confirmed, docs/GLOSSARY.md).
- Everything else is already English (menus, options, HUD, STAGE nX READY, CLEARED, continue, ranking) or art.

## Text (all of it is in the program)
- Story: 15 scenes (tools/script.py): scene table $80146374 -> lists of 8-byte entries {u32 attributes, u32 text};
  "*" ($8014FCC0) ends a scene, "" ($8014FCBC) = step without text. Scene number = character x 3 + part
  (character = word $801506AC: 0 Ken 1 Joe 2 Jun 3 Jinpei 4 final; part 0 briefing, 1 mid-mission, 2 debrief).
  Scene player $80107790(part); main loop $8010F858; final stage flow $800F4B10.
- Memory-card messages: 23-entry pointer table $80150298. "Added to the gallery": $800F217C (address built in code).
  Save title (Shift-JIS, shown by the console's memory card screen): $800F2DEC, rewritten in place (full-width).
- Size: 145 texts (131 different), 3,168 Japanese characters.
- Text routine $80120600 (printf-like, 38 callers): bytes $81-$9F/$E0-$FC = Shift-JIS (BIOS Kanji font through
  Sony's Krom2RawAdd wrapper $8012A3D4, 16x16 cells); \t = next 16-px column ((x + 17) & ~15); \n = new line;
  % = formats; ANY OTHER BYTE = one letter of the game's own proportional ASCII font (FONT.ARC ARAKAWA.CMP, table
  of 12-byte entries built at $801EDC48: u, v, width, height, advance, y offset). So English needs no font hack.
- New line: +16 px after a line that drew a Shift-JIS character, +10 px after an ASCII-only line.
- Story boxes: the game breaks a line after 36 bytes (ruler test test_t3: 36 fits, the 37th starts a new line) and
  shows up to 5 lines; tools/build.py wraps at 224 px / 36 bytes, at most 4 lines (the longest English box has 3).
- Memory-card screens are laid out for 16-px lines: build.py ends each line with a full-width space (invisible) so
  the spacing stays 16 px; Yes/No and "Press × to exit" are placed with tabs at x 176/240 like はい/いいえ.

## Where the English goes (tools/build.py)
- Story text block $800F0CB4-$800F2147 (5,268 bytes, reached only through the scene table) and memory-card block
  $800F2690-$800F2BFB (1,388 bytes): strings laid out again, identical strings stored once, pointers changed;
  story text that does not fit continues in the memory-card block. Now: 5,244 + 1,215 of 6,656 bytes used.
- If more room is ever needed: the program can be loaded lower (as Iscandar did): $800E0700-$800EFFFF was never
  written in any memory dump so far ($800E0000-$800E06FF holds the sound-effect sequence "pQES").

## Test tools
- PCSX-Redux (Iscandar's scripted runs) stalls on this game while loading after the Sony logo (interpreter and
  dynarec): use DuckStation.
- tools/ds_gdb.py: DuckStation with its GDB server (breakpoints, watchpoints, memory read/write, screenshots).
  The shared settings.ini gets [Debug] EnableGDBServer and keyboard bindings for the run only (exact file restored).
- Window key presses do not reach the game here; ds_gdb presses buttons by writing port 1's libpad buffer
  ($801E8F78, filled by PadInitDirect; the game decodes it at $80117474 into a button word at $801E93C0) when the
  game is stopped at $801174E0: `pad:start`, `pad:circle` ... Circle = confirm, Cross = cancel, Start on the title.
- The shared DuckStation settings bind R2 to a controller trigger that reads as held when no controller is
  plugged in (buffer shows R2 pressed); ds_gdb's keyboard bindings release it for its runs.
- Typical start: wait 40 s, Start x6 (1 s apart) -> title menu, Circle -> stage select -> Circle -> scene 0 of Ken.

## Scene jumps (test discs only): tools/jump.py
- Program made 2 KB longer at the front (load $800EF800); the call of the scene player after stage select
  ($8010FA4C) goes to JUMPHOOK: plays scenes N and N+1 (variable $800EF800 = N + 1; Gameshark 800EF800 00XX),
  then the game goes on with the chosen character. Checked: jump 6 plays Jun's scenes 6 and 7 after choosing Ken.
- Scenes 13 and 14 are drawn over the running final stage: played alone they show a black screen (waiting in a
  loop); not reachable by a jump yet.

## Sound
- SE.ARC: SE_VB.CMP = 80 sound-effect clips (raw SPU-ADPCM, ~30 s at 22 kHz; tools/vag.py), SE_VH (header),
  SE0-2_SEP (sequences). Whisper (large-v2, Japanese) finds no speech in them.
- XA.XA: 8 stereo 37.8 kHz channels of 2-4 minutes each = background music (tools/xa.py -> work/audio/xa).
