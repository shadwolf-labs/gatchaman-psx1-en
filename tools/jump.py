"""Scene jumps for TEST discs only (never in a release build): after choosing a character on the stage-select
screen, the game plays two story scenes of our choice, then carries on with the chosen character as usual.

  python -X utf8 -I tools/build.py NAME --jump N      N = first scene 0..12 (plays N and N+1; 12 plays alone)
  Any emulator cheat can change it too: Gameshark 800EF800 00XX with XX = N + 1 (0 = off).

Scenes (docs/scenes.md): 0-2 Ken (briefing, mid-mission call, debrief), 3-5 Joe, 6-8 Jun, 9-11 Jinpei,
12-14 final mission (12 briefing, 13 before Firebird, 14 ending).

How: the program is made 2 KB longer at the front (load address $800F0000 -> $800EF800; that memory is never
used by the game: checked in every memory dump so far). The scene player $80107790(part) plays scene
character x 3 + part, the character being the word at $801506AC. The call after stage select ($8010FA4C, part 0)
goes to JUMPHOOK, which sets the character for each wanted scene, makes sure that character's event archive is
loaded, calls the scene player, and puts the chosen character back.
Scenes 13 and 14 are drawn over the running last stage (pictures from stage5.arc, screen set up by the stage):
played alone they show a black screen (test_j13, 2026-11-29), so they are not offered here. The stage5.arc
loading below is kept for a later attempt and is not reached while the limit is 13.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mipsasm import assemble

EXTRA = 0x800
NEW_BASE = 0x800EF800
JUMPVAR = NEW_BASE                      # u16: first scene + 1 (0 = off)
CALL = 0x8010FA4C                       # jal SCENE after stage select (delay slot: move a0, zero)
SCENE = 0x80107790
CHAR = 0x801506AC
ARCPTR = 0x801506D0                     # loaded event archive
LOADARC = 0x801122F4                    # (dir, name, buffer) -> archive
GFXDIR, ST5NAME = 0x800F23EC, 0x800F0954  # "data\graphics\\", "stage5.arc"

SRC = """
JUMPVAR:
    .half 0
    .half 0
    .word 0, 0, 0
JUMPHOOK:
    lui t0, %hi(JUMPVAR)
    lhu t0, %lo(JUMPVAR)(t0)
    nop
    beq t0, zero, NORMAL
    nop
    addiu sp, sp, -40
    sw ra, 16(sp)
    sw s0, 20(sp)
    sw s1, 24(sp)
    sw s2, 28(sp)
    sw s3, 32(sp)
    lui t1, %hi(CHAR)
    lw s0, %lo(CHAR)(t1)
    addiu s1, t0, -1
    addiu s2, zero, 2
LOOP:
    move s3, s1
    move t3, zero
DIV:
    slti t4, s3, 3
    bne t4, zero, DIVDONE
    nop
    addiu s3, s3, -3
    b DIV
    addiu t3, t3, 1
DIVDONE:
    lui t1, %hi(CHAR)
    sw t3, %lo(CHAR)(t1)
    addiu t4, zero, 4
    bne t3, t4, PLAY
    nop
    beq s3, zero, PLAY
    nop
    lui a1, %hi(ST5NAME)
    addiu a1, a1, %lo(ST5NAME)
    lui a0, %hi(GFXDIR)
    addiu a0, a0, %lo(GFXDIR)
    jal LOADARC
    lui a2, 0x8001
    lui t1, %hi(ARCPTR)
    sw v0, %lo(ARCPTR)(t1)
PLAY:
    jal SCENE
    move a0, s3
    addiu s1, s1, 1
    slti t4, s1, 13
    beq t4, zero, DONE
    addiu s2, s2, -1
    bne s2, zero, LOOP
    nop
DONE:
    lui t1, %hi(CHAR)
    sw s0, %lo(CHAR)(t1)
    lw ra, 16(sp)
    lw s0, 20(sp)
    lw s1, 24(sp)
    lw s2, 28(sp)
    lw s3, 32(sp)
    jr ra
    addiu sp, sp, 40
NORMAL:
    j SCENE
    nop
"""


def patch(d, scene):
    """d: bytearray of the program file (changed in place: 2 KB longer). scene: first scene 0..14."""
    assert 0 <= scene <= 12, "scenes 13 and 14 play inside the last stage: not reachable by a jump (yet)"
    old_base, size = struct.unpack_from("<II", d, 0x18)
    assert old_base == NEW_BASE + EXTRA, "already patched?"
    code, sym = assemble(SRC, NEW_BASE, {"CHAR": CHAR, "SCENE": SCENE, "ARCPTR": ARCPTR, "LOADARC": LOADARC,
                                          "GFXDIR": GFXDIR, "ST5NAME": ST5NAME})
    assert len(code) <= EXTRA
    block = bytearray(code.ljust(EXTRA, b"\0"))
    struct.pack_into("<H", block, 0, scene + 1)
    d[0x800:0x800] = block                                   # insert in front of the old program
    struct.pack_into("<II", d, 0x18, NEW_BASE, size + EXTRA)
    o = CALL - NEW_BASE + 0x800
    assert struct.unpack_from("<I", d, o)[0] == 0x0C000000 | (SCENE >> 2 & 0x3FFFFFF)
    struct.pack_into("<I", d, o, 0x0C000000 | (sym["JUMPHOOK"] >> 2 & 0x3FFFFFF))
    return d
