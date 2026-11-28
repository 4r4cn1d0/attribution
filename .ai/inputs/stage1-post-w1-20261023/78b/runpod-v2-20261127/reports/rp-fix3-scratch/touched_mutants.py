"""Which EARLIER mutants of a spec have their find text in a line this round changed.
    python3 touched_mutants.py KIT BEFORE_DIR SPEC_NAME [NEW_PREFIX]
Prints the ids (one line, comma separated) and, per id, the changed lines its find text touches."""
import difflib, json, pathlib, sys
kit, before, spec_name = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
prefix = sys.argv[4] if len(sys.argv) > 4 else "\0"
spec = json.loads((kit / "tests" / spec_name).read_text())
changed = {}
out = []
for m in spec["mutants"]:
    if m["id"].startswith(prefix):
        continue
    old_path = before / m["file"]
    if not old_path.exists():           # a file this round did not change
        continue
    new = (kit / m["file"]).read_text()
    if m["file"] not in changed:
        a, b = old_path.read_text().splitlines(), new.splitlines()
        lines = set()
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if tag != "equal":
                lines.update(range(j1 + 1, max(j2, j1 + 1) + 1))     # a pure deletion marks the line after it
        changed[m["file"]] = lines
    at = new.index(m["find"])
    first = new.count("\n", 0, at) + 1
    last = first + m["find"].rstrip("\n").count("\n")
    hit = sorted(set(range(first, last + 1)) & changed[m["file"]])
    if hit:
        out.append((m["id"], m["file"], first, last, hit))
for row in out:
    print(row)
print(",".join(r[0] for r in out))
