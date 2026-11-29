# Decisions taken without the user

Decisions made while working unattended, each with how to reverse it. Decisions the user made are in docs/PLAN.md.

| Date | Decision | Why | How to reverse |
|---|---|---|---|
| 2026-11-29 | Tools copied from Iscandar (not Saraba/Eiyuu) | this game uses the BIOS font like Iscandar; Saraba/Eiyuu have another engine | - |
| 2026-11-29 | Own git repo in this folder (branch main), user shadwolf-labs | like the Yamato projects | delete .git |
| 2026-11-29 | DuckStation (with its debugger) instead of PCSX-Redux for scripted runs | Redux stalls on this game's loading | tools/redux.py is still there |
| 2026-11-29 | English drawn with the game's own small ASCII font, no font hack | the text routine already draws ASCII with proportional widths and it reads well | - |
| 2026-11-29 | Story boxes wrapped at 224 px / 36 bytes, max 4 lines | 224 px = width of a Japanese line; 36 bytes measured | WRAP/MAXBYTES/LINES in tools/build.py |
| 2026-11-29 | Story text may continue in the memory-card text block | 51 bytes more than the story block; both always loaded | Block.put spill in tools/build.py |
| 2026-11-29 | Memory-card lines end with an invisible full-width space | keeps the Japanese 16-px line spacing of those screens | system_text() in tools/build.py |
| 2026-11-29 | Name plates: big line = KEN / JOE / JUN / JINPEI, small "KEN THE EAGLE" line kept | big and small lines would otherwise say the same | PLATES in tools/names.py |
| 2026-11-29 | Title: THE SHOOTING (white) / SCIENCE NINJA TEAM (small) / GATCHAMAN (red logo), credit above the copyright line | follows the Japanese layout top to bottom; credit at the bottom like Iscandar | tools/title.py |
| 2026-11-29 | ©タツノコプロ -> ©TATSUNOKO PRO; whole copyright line redrawn | translation of the notice; fits the line | tools/title.py |
| 2026-11-29 | Save title in full-width letters (Ｇａｔｃｈａｍａｎ　ＴＨＥ　ＳＨＯＯＴＩＮＧ) | the console's memory card screen shows only Shift-JIS; same 44 bytes as the Japanese | script/en/system.json "savetitle" |
| 2026-11-29 | Jinpei calls Ken "Big Brother", Jun "Sis" | アニキ / お姉ちゃん | script/en/story.json s11.04, s13.00 |
| 2026-11-29 | Scene jumps play two scenes (N, N+1) | user: at most two scenes per review | tools/jump.py |
