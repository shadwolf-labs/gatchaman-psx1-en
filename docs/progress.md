# Progress

## 2026-11-29 - Setup, whole game translated in a first version (overnight, unattended)

**Finished**
- Project set up like Iscandar (CLAUDE.md, NOTES.md, docs/, REVIEW_LOG.md, tools/ copied and adapted, own git
  repo as shadwolf-labs). Disc rebuild byte-identical; moved files still load (DuckStation).
- Compression of all pictures cracked (decoder in the program found with a watchpoint): every one of the 908
  pictures unpacks and packs back identically (tools/cmp.py).
- Text: all of it is in the program (145 texts). The game already draws ASCII with its own proportional font,
  so English needs no font change. Whole script translated (script/en/story.json, system.json), word-wrapped to
  the measured box limits, inserted (tools/build.py). Checked on screen: Ken's scenes 0, Jun's 6-7, the finale
  preview (12-14 text), memory-card "no save file / Try again? Yes No" screen.
- Pictures: survey of all 756 pictures; only 9 had Japanese. Title screen in English (THE SHOOTING / SCIENCE
  NINJA TEAM / GATCHAMAN, banner removed, ©TATSUNOKO PRO, "Translation by shadwolf-labs"), checked in the game;
  4 stage-select name plates (KEN / JOE / JUN / JINPEI), checked in the game; 4 boss title cards (built).
- Review discs: tools/jump.py plays two chosen scenes after STAGE SELECT (docs/scenes.md); scenes 13-14 through a
  "finale preview".
- Sound: no speech anywhere. The sound-effect bank (80 clips): Whisper finds nothing. XA.XA = 8 music tracks:
  Whisper gives only its usual hallucinations on music ("please subscribe", "see you in the next video",
  counting days), no lyrics. So there is nothing to subtitle.
- GALLERY ("NO PICTURES") and OPTION screens checked: already English.
- Release tool adapted: trial patch 0.7 MB, checked by applying it (tools/release.py).
- Redump check (later, over http as the user advised): your .bin matches Redump disc 3420 exactly (size, CRC32,
  MD5, SHA-1), so the patch will fit the standard dump.

**Learned**
- PCSX-Redux stalls on this game; DuckStation works. Window key presses do not reach DuckStation here, so
  tools/ds_gdb.py presses buttons through the game's own pad buffer (via DuckStation's debugger).
- The shared DuckStation settings make R2 read as held down when no controller is plugged in.
- Story boxes break lines after 36 bytes; English lines are 10 px apart (16 px when a line has a Japanese
  character).

**Didn't work / not yet checked**
- Scenes 13-14 cannot be reached by a plain jump (they run over the last stage): shown in a preview instead.
- Boss title cards: built and packed, not yet seen in the game (they appear when the stage-B boss arrives).
- "Added to the gallery." message: not yet seen (appears after clearing a character's stages).

**Needs the user**
1. Review group 1 (docs/scenes.md; disc test_r1, see below) and the title screen.

**Next step**: user review (group 1), then boss cards and gallery message checked in play.

## 2026-11-29 - User answers
- User approved the boss names (Iron Beast, Turtle King, Sniper Squad, Heavy Cobra, Snake 828, Magne Check) and
  Jinpei's "Big Brother" / "Sis": marked "user" in docs/GLOSSARY.md. No change to the game needed.

**Next step**: user review of group 1 (test_r1: title screen, scenes 0-1).
