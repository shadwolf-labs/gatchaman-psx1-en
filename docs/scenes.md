# Story scenes and review groups

Each review disc (test builds only) plays two scenes right after you choose a character on the STAGE SELECT
screen, then carries on with that character's first stage. Choose any character: the jump decides the scenes.

How to start: title screen -> Start -> GAME START (Circle) -> STAGE SELECT -> Circle. Circle moves the text on.

Note: a jump disc plays its two scenes *instead of* the chosen character's opening briefing, then the game goes on
normally, so later scenes repeat or come out of order (e.g. scene 1 shows again mid-stage). That is the test
feature, not the translation. To play the story in its real order use the no-jump disc test_play
(`python -X utf8 tools/build.py play`, same as a release build).

| Group | Disc option | Scenes | What happens |
|---|---|---|---|
| 1 | --jump 0 | 0 Ken briefing, 1 Ken mid-mission | Galactor's "headquarters" in the mountains; the insect mecha; the giant mecha heads for ISO Headquarters |
| 2 | --jump 2 | 2 Ken debrief, 3 Joe briefing | Ken reports; Joe finds a base and goes in alone |
| 3 | --jump 4 | 4 Joe mid-mission, 5 Joe debrief | the snake mecha; Dr. Nambu scolds Joe |
| 4 | --jump 6 | 6 Jun briefing, 7 Jun mid-mission | Jun's solo infiltration; she spots Berg Katse |
| 5 | --jump 8 | 8 Jun debrief, 9 Jinpei briefing | Katse got away; Jinpei's turn |
| 6 | --jump 10 | 10 Jinpei mid-mission, 11 Jinpei debrief | Jinpei chases Katse; "Do you think Sis will praise me too?" |
| 7 | --jump 12 | 12 final briefing | the headquarters is in another dimension; God Phoenix launches |
| 8 | --jump 13 | 13 before the Firebird, 14 ending | finale preview (see below) |

Group 8: scenes 13 and 14 normally play over the running last stage (13 during the boss fight, 14 after it).
The review disc shows their real text and portraits through the normal scene player instead; scene 13 is shown
on a black background, without the stage behind it.

Memory-card messages: title menu -> MEMORY CARD -> DATA LOAD / DATA SAVE (no save file on the card shows
"This memory card has no Gatchaman: The Shooting save file. Try again?").
