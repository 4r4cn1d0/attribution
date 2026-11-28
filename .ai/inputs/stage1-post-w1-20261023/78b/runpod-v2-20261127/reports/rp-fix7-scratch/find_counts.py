"""Every place in README.md and RULES-78B.md where a number stands within 60 characters of test/mutant/passed/killed/
case words (a candidate count of tests or mutants).   python3 find_counts.py KIT"""
import pathlib, re, sys
kit = pathlib.Path(sys.argv[1])
word = re.compile(r"\b(tests?|mutants?|passed|killed|cases?|spec|suite)\b", re.I)
for name in ("README.md", "RULES-78B.md"):
    lines = (kit / name).read_text().splitlines()
    for n, line in enumerate(lines, 1):
        for m in re.finditer(r"(?<![\w.\-/$:])\d[\d,]*(?![\w.\-:%])", line):
            lo, hi = max(0, m.start() - 70), min(len(line), m.end() + 70)
            near = line[lo:hi]
            if word.search(near):
                print(f"{name}:{n}: [{m.group()}] ...{near}...")
