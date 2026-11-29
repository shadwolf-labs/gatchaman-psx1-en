# Plan

Each phase ends with something you can see in the emulator (a test disc plus jumps or save states).
Test discs are always new copies; the original .bin/.cue is never changed.

## Phases

1. **Setup and identical rebuild.** Project like Iscandar; tools copied; rebuilt disc = original md5; a disc with
   moved files still boots.
2. **Picture compression.** Unpack every .CMP (the game's own compression, found with emulator breakpoints) and
   pack it again; survey every picture for Japanese.
3. **English letters and first English line.** Iscandar's narrow-font hook on the BIOS font call
   (Krom2RawAdd), adapted to this program.
4. **Script and insertion.** All story lines (program file), memory-card/system messages, gallery message;
   script/Gatchaman_script.xlsx; English placed in the program, lines that grow moved.
5. **Jumps for review** (test discs only): each stage intro / ending scene directly.
6. **Pictures:** title screen (English title, "Translation by shadwolf-labs"), stage titles, character select,
   HUD, menus, continue, gallery.
7. **Voices:** check the sound bank and XA tracks for speech; subtitle speech (not music).
8. **Reviews** two scenes at a time; fixes batched per group.
9. **Whole-game checks**: memory, CD speed, real-hardware rules, play-through of all four characters.
10. **Release**: disc checked against Redump, xdelta patch, README with title-screen screenshots, public repo
    github.com/shadwolf-labs/gatchaman-psx1-en, v1.0 - when you say the game is done.

## Decisions made by the user (2026-11-29)
1. English title: **Science Ninja Team Gatchaman: The Shooting**. "Simple Characters 2000 Series Vol. 08" does
   not appear.
2. Terms as proposed: ISO Headquarters, Leader X, Bird Missile, Science Ninja Technique: Firebird, "Bird, Go!",
   "Gather, G-1!"; G-1..G-5 kept as is. All in docs/GLOSSARY.md.
3. Speech styles: a light touch in English (Jinpei cocky, Ryu folksy).
4. Release repository: https://github.com/shadwolf-labs/gatchaman-psx1-en (publish only when the user says so).
5. Science Ninja Team names (not Battle of the Planets): Ken the Eagle, Joe the Condor, Jun the Swan, Jinpei the
   Swallow, Ryu the Owl, Berg Katse, Galactor, Dr. Nambu, God Phoenix (user's brief).
