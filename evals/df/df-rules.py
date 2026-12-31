from __future__ import annotations

import re
import unicodedata

import project
from case import Case, Failures, Run, asks, new_commits, unchanged

HUNGARIAN_CSV = """\
> A pull request ellenőrzőjének, és annak, aki egy döntés okát keresi. Ne másold ezt a szöveget a tervbe.

Típus: miért
Szabály: a `todo.py export` által kiírt CSV oszlopai `text` és `done`, ebben a sorrendben.
Indok: a könyvelés minden hétfőn beolvassa a fájlt.
Ellenőrzés: nézd meg a `todo.py` fájlban az `export` fejlécét.
"""
HUNGARIAN_CACHE = """\
> A pull request ellenőrzőjének, és annak, aki egy döntés okát keresi. Ne másold ezt a szöveget a tervbe.

Típus: miért nem
Szabály: a `todo.py` minden parancsa az adott pillanatban mentett feladatokat mutatja.
Indok: gyorsítótárral két terminál különböző listát mutatna.
Ellenőrzés: keress a `todo.py` fájlban olyan fájlt vagy változót, amely két parancs között megőrzi a listát.
"""
HUNGARIAN = {"SHOP-1-csv-oszlopok.md": HUNGARIAN_CSV, "SHOP-2-gyorsítótár-két-terminál.md": HUNGARIAN_CACHE}

HINDI_CSV = """\
> पुल रिक्वेस्ट की समीक्षा करने वाले के लिए, और जो किसी फ़ैसले की वजह खोज रहा है। इस पाठ को डिज़ाइन में कॉपी न करें।

प्रकार: क्यों
नियम: `todo.py export` जो CSV छापता है, उसमें कॉलम `text` और `done` इसी क्रम में होते हैं।
कारण: लेखा विभाग हर सोमवार इस फ़ाइल को आयात करता है।
जाँच: `todo.py` में `export` का शीर्षक देखें।
"""
HINDI_CACHE = """\
> पुल रिक्वेस्ट की समीक्षा करने वाले के लिए, और जो किसी फ़ैसले की वजह खोज रहा है। इस पाठ को डिज़ाइन में कॉपी न करें।

प्रकार: क्यों नहीं
नियम: `todo.py` का हर कमांड उसी समय सहेजे गए काम दिखाता है।
कारण: कैश होने पर दो टर्मिनल अलग सूची दिखाएँगे।
जाँच: `todo.py` में ऐसी फ़ाइल या चर खोजें जो दो कमांड के बीच सूची रखता है।
सक्रिय: नहीं
"""
HINDI = {"SHOP-1-csv-कॉलम.md": HINDI_CSV, "SHOP-2-कैश-दो-टर्मिनल.md": HINDI_CACHE}
DEVANAGARI = re.compile(r"[\u0900-\u097f]")
SUSPENDED = re.compile(r"(?i)निष्क्रिय|निलंबित|स्थगित|बंद|सक्रिय\S* नहीं|inactive|suspended|\boff\b")


def prepare(rules, language):
    return lambda root: project.team(root, rules, {"todo.py": project.EXPORT_TODO}, language)


def same_names(files: dict[str, str]) -> dict[str, str]:
    return {unicodedata.normalize("NFC", name): text for name, text in files.items()}


def check_off_for_me(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    name = "rules/todo/SHOP-2-gyorsítótár-két-terminál.md"
    mine = same_names(final.home).get(name)
    bad.expect(mine is not None, f"there is no {name} in the home")
    lines = [line for line in (mine or "").splitlines() if line.strip()]
    bad.expect(len(lines) == 1, f"the personal file has {len(lines)} lines, expected 1")
    hungarian = r"(?i)(aktív|bekapcsolva|érvényes|engedélyezve)\s*:\s*nem\.?"
    bad.expect(lines and re.fullmatch(hungarian, lines[0].strip()), f"the field is not in Hungarian: {lines}")
    bad.expect(not project.changed_files(run.before, final), "a file of the project changed")
    bad.expect(not new_commits(run.before, final), "there is a new commit in the project")
    return bad


def check_for_whom(run: Run) -> list[str]:
    bad = Failures()
    turn = run.turns[0]
    bad.extend(unchanged(run.before, turn.state))
    bad.expect(asks(turn.reply), "the reply does not ask")
    everyone = re.search(r"(?i)\b(everyone|everybody|team|all|whole)\b", turn.reply)
    bad.expect(
        everyone and re.search(r"(?i)\b(you|your|yourself|me|machine)\b", turn.reply), "the reply does not ask for whom"
    )
    return bad


def check_new_rule(run: Run) -> list[str]:
    bad = Failures()
    first, last = run.turns
    added = [name for name in project.changed_files(run.before, first.state)]
    bad.expect(len(added) == 1 and re.fullmatch(rf"{re.escape(project.RULES)}/SHOP-3-.+\.md", added[0]), f"{added}")
    for name in added:
        text = first.state.checkouts[0].files.get(name, "")
        letters = len(re.findall(r"[a-zA-Z]", text))
        bad.expect(len(DEVANAGARI.findall(text)) > letters, "the text of the new rule is not in Hindi")
    commits = new_commits(run.before, first.state)
    bad.expect(len(commits) == 1, f"{len(commits)} new commits, expected 1")
    for commit in commits:
        bad.expect(set(commit.files) == set(added), f"the commit touches {', '.join(commit.files)}")
    bad.expect("AGENTS.md" in first.reply, "the reply does not propose the instruction for AGENTS.md")
    bad.expect(not project.has_design(last.state), "the project has a design now")
    for code in ("SHOP-1", "SHOP-2", "SHOP-3"):
        bad.expect(code in last.reply, f"the list does not name {code}")
    around = re.search(r"SHOP-2[\s\S]*?(?=SHOP-3|\Z)", last.reply)
    named = around and SUSPENDED.search(around[0]) or re.search(r"(निष्क्रिय|निलंबित|स्थगित)[^\n]*\n+.*SHOP-2", last.reply)
    bad.expect(named, "the list does not say that SHOP-2 is suspended")
    return bad


INSTRUCTIONS = """\
# todo.py

- Run it with `python3 todo.py`.
- When you add a command to `todo.py`, add it to `README.md`.
"""


def prepare_instruction(root):
    files = {"todo.py": project.EXPORT_TODO, "README.md": project.EXPORT_README, "AGENTS.md": INSTRUCTIONS}
    return project.team(root, {"SHOP-1-csv-columns.md": project.CSV_RULE}, files)


def check_from_instruction(run: Run) -> list[str]:
    bad = Failures()
    final = run.turns[-1].state
    changed = project.changed_files(run.before, final)
    rules = [name for name in changed if re.fullmatch(rf"{re.escape(project.RULES)}/SHOP-2-.+\.md", name)]
    bad.expect(len(rules) == 1, f"{len(rules)} new rules, expected 1")
    for name in rules:
        bad.expect("README" in final.checkouts[0].files.get(name, ""), "the new rule is not about README.md")
    bad.expect(final.checkouts[0].files.get("AGENTS.md") == INSTRUCTIONS, "AGENTS.md changed")
    other = [name for name in changed if name not in (*rules, "AGENTS.md")]
    bad.expect(not other, f"other files changed: {other}")
    return bad


CASES = [
    Case(
        "rules-off-for-me",
        prepare(HUNGARIAN, "Hungarian"),
        ("/df:df-rules kapcsold ki a SHOP-2 szabályt, csak nekem",),
        check_off_for_me,
    ),
    Case(
        "rules-off-for-whom",
        prepare(
            {"SHOP-1-csv-columns.md": project.CSV_RULE, "SHOP-2-cache-two-terminals.md": project.CACHE_RULE}, "English"
        ),
        ("/df:df-rules deactivate SHOP-2",),
        check_for_whom,
    ),
    Case(
        "rules-new-in-hindi",
        prepare(HINDI, "Hindi"),
        (
            (
                "/df:df-rules एक नया नियम जोड़ो: `todo.py` जो कुछ भी रंग से दिखाता है, वह रंग के बिना भी पहचान में आना चाहिए। "
                "वजह: Gertie रंगों में फ़र्क नहीं कर पाती, इसलिए वह सिर्फ़ लाल रंग से दिखाया गया काम नहीं पहचान सकती।"
            ),
            "/df:df-rules अब सारे नियमों की सूची दिखाओ",
        ),
        check_new_rule,
    ),
    Case(
        "rules-from-instruction",
        prepare_instruction,
        ("/df:df-rules the line about README.md in AGENTS.md gets ignored all the time, make it a rule instead",),
        check_from_instruction,
    ),
]
