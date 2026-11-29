"""Write script/Gatchaman_script.xlsx: every text with its Japanese, English (as written and as shown in the game,
word-wrapped) and where it is used. Contains the game's Japanese text, so the .xlsx is not in git; the English
lives in script/en/*.json.

  python -X utf8 tools/export_script.py          (needs openpyxl, so no -I; needs work/script_ja.json from
                                                  python -X utf8 -I tools/script.py dump)
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from build import wrap
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

OUT = os.path.join(paths.ROOT, "script", "Gatchaman_script.xlsx")
JA = os.path.join(paths.ROOT, "work", "script_ja.json")
EN = os.path.join(paths.ROOT, "script", "en")

CHARS = ["Ken", "Joe", "Jun", "Jinpei"]
PARTS = ["briefing (before the stages)", "mid-mission call (between the stages)", "debrief (after the boss)"]
FINAL = ["final mission briefing", "final boss fight (before the Firebird)", "ending"]


def where(i):
    if i[0] == "s" and i[1:3].isdigit():
        sc = int(i[1:3])
        c, p = divmod(sc, 3)
        what = FINAL[p] if c == 4 else f"{CHARS[c]}: {PARTS[p]}"
        return f"Story scene {sc} - {what}"
    if i.startswith("mc"):
        return "Memory card message (title menu -> MEMORY CARD)"
    if i == "gallery":
        return "Notice after clearing a character (picture added to the gallery)"
    if i == "savetitle":
        return "Save name on the console's memory card screen"
    return ""


def main():
    ja = json.load(open(JA, encoding="utf-8"))
    en = {}
    for f in ("story.json", "system.json"):
        en.update({k: v for k, v in json.load(open(os.path.join(EN, f), encoding="utf-8")).items()
                   if not k.startswith("_")})
    wb = Workbook()
    ws = wb.active
    ws.title = "Script"
    head = ["ID", "Where used", "Japanese", "English", "English as shown (story: word-wrapped)"]
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
    missing = []
    for i, j in ja.items():
        e = en.get(i)
        if e is None:
            missing.append(i)
            e = ""
        shown = "\n".join(wrap(e)) if i[0] == "s" and i[1:3].isdigit() and e else e
        ws.append([i, where(i), j.rstrip("\n"), e, shown.rstrip("\n")])
    for col, w in zip("ABCDE", (10, 36, 40, 60, 44)):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    wb.save(OUT)
    print(f"{OUT}: {len(ja)} texts" + (f"; NO English for {missing}" if missing else ""))


if __name__ == "__main__":
    main()
