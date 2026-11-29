"""Where the outside programs and the disc live (installs shared with Space Griffon, not copied)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLAUDE = os.path.abspath(os.path.join(ROOT, "..", ".."))           # ...\Downloads\claude
EXT = os.environ.get("YM_EXT", os.path.join(CLAUDE, "Space Griffon", "tools", "ext"))
REDUX = os.path.join(EXT, "pcsx-redux", "pcsx-redux.exe")
DUCKSTATION = os.path.join(EXT, "duckstation", "duckstation-qt-x64-ReleaseLTCG.exe")
BIOS_JP = os.path.join(EXT, "duckstation", "bios", "SCPH1000.BIN")   # Japanese BIOS v1.0
BIOS_US = os.path.join(EXT, "duckstation", "bios", "SCPH1001.BIN")
FFMPEG = os.path.join(EXT, "ffmpeg", "ffmpeg.exe")
FFPROBE = os.path.join(EXT, "ffmpeg", "ffprobe.exe")
GHIDRA = os.path.join(EXT, "ghidra_12.1.4_PUBLIC")
WHISPER = os.path.join(CLAUDE, "SubtitleEdit-Windows-x64")
ISCANDAR = os.path.join(CLAUDE, "Yamato PSX")                    # finished Iscandar project (read only)

NAME = "Simple Character 2000 Series Vol. 08 - Kagaku Ninja-tai Gatchaman - The Shooting (Japan)"
DISC = os.path.join(ROOT, NAME + ".cue")
BIN = DISC[:-4] + ".bin"
MD5 = "c2c660722609393075a6c0273803c610"                         # original .bin
DISCDIR = os.path.join(ROOT, "work", "disc")                     # every file extracted (tools/disc.py)
EXE = "SLPS_034.44"                                              # loads at $800F0000 (file offset $800)
EXE_BASE = 0x800F0000
PAD = "/ZZZ64MB.BIN"                                             # 64 MB of padding at the end: room for grown files
SHORT = "Gatchaman"                                              # test disc names: test_NAME/Gatchaman_NAME.cue
