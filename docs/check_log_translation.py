"""Check that RESEARCH_LOG.en.md mirrors RESEARCH_LOG.md entry by entry.

For every "## " entry (paired by position): the dates, the number of "### " headings, the number of
table rows, the multiset of commit-like hex strings, the links, the code blocks and the numbers must match.
Numbers are normalised (Estonian "1 419" and "32,5", English "1,419" and "32.5"). Standard library only.
Usage: python docs/check_log_translation.py   (exit status 1 if anything differs)
"""

from collections import Counter
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HEX = re.compile(r"(?<![0-9a-zA-Z])[0-9a-f]{7,40}(?![0-9a-zA-Z])")
LINK = re.compile(r"\]\(([^)\s]+)\)")
FENCE = re.compile(r"```.*?```", re.S)


def entries(text):
    parts = re.split(r"^## ", text, flags=re.M)
    return [("## " + p) for p in parts[1:]]


def numbers(text, estonian):
    text = FENCE.sub(" ", text)
    text = LINK.sub(" ", text)
    text = HEX.sub(" ", text)
    text = re.sub(r"`[^`]*`", " ", text)
    text = text.replace("{,}", "." if estonian else "").replace(r"\,", "")  # LaTeX decimal comma or thousands, thin space
    text = re.sub(r"\\{[\d,]+\\}", " ", text)                 # LaTeX sets such as \{0,1\}
    text = text.replace("(0,0)", "(0 0)")                       # the tuple (0,0)
    text = re.sub(r"\{[\d,\s–-]+\}", " ", text)             # sets of solution indices such as {1,3,4}
    if estonian:
        text = re.sub(r"(?<![\d.,])([1-9]\d{0,2})((?: \d{3})+)(?![\d]|,\d)", lambda m: m.group(1) + m.group(2).replace(" ", ""), text)
        text = re.sub(r"(?<=\d),(?=\d)", ".", text)          # 32,5 -> 32.5
    else:
        text = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", text)  # 1,419 -> 1419
    return Counter(re.findall(r"\d+(?:\.\d+)?", text))


def main():
    sys.stdout.reconfigure(errors="replace")
    et = entries((ROOT / "RESEARCH_LOG.md").read_text(encoding="utf-8"))
    en = entries((ROOT / "RESEARCH_LOG.en.md").read_text(encoding="utf-8"))
    problems = []
    if len(et) != len(en):
        problems.append(f"entry count differs: {len(et)} vs {len(en)}")
    for i, (a, b) in enumerate(zip(et, en), 1):
        title = a.splitlines()[0][:70]
        checks = {
            "date": (re.findall(r"\d{4}-\d{2}-\d{2}", a.splitlines()[0]), re.findall(r"\d{4}-\d{2}-\d{2}", b.splitlines()[0])),
            "### headings": (len(re.findall(r"^### ", a, re.M)), len(re.findall(r"^### ", b, re.M))),
            "table rows": (len(re.findall(r"^\|", a, re.M)), len(re.findall(r"^\|", b, re.M))),
            "hex hashes": (Counter(HEX.findall(a)), Counter(HEX.findall(b))),
            "links": (Counter(LINK.findall(a)), Counter(LINK.findall(b))),
            "code blocks": ([c.replace("<tee>", "<path>") for c in FENCE.findall(a)], FENCE.findall(b)),
        }
        for name, (x, y) in checks.items():
            if x != y:
                problems.append(f"entry {i} ({title}): {name} differ")
        nx, ny = numbers(a, True), numbers(b, False)
        if nx != ny:
            missing, extra = nx - ny, ny - nx
            problems.append(f"entry {i} ({title}): numbers differ, only Estonian {dict(missing)}, only English {dict(extra)}")
    for p in problems:
        print(p)
    print(f"{len(et)} entries compared, {len(problems)} differences")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
