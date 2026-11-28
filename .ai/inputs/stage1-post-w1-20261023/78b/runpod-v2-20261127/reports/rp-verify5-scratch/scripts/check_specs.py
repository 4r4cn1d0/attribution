"""Read-only check of the four kit specs: each find text exactly once in its file, ids once, no no-op, the mutated
file still compiles (for .py). Prints counts and every problem; lists the R94-m- entries in full."""
import json, pathlib, sys, collections
kit = pathlib.Path(sys.argv[1])
problems = []
all_pairs = set()
for name in ("gated", "rules", "runner", "scorer"):
    spec = json.loads((kit / "tests" / f"mutation_spec_{name}_78b.json").read_text())
    ids = collections.Counter(m["id"] for m in spec["mutants"])
    dup = [i for i, n in ids.items() if n > 1]
    counts = collections.Counter()
    for m in spec["mutants"]:
        text = (kit / m["file"]).read_text()
        n = text.count(m["find"])
        counts[n] += 1
        if n != 1:
            problems.append((name, m["id"], f"find occurs {n} times"))
        if m["find"] == m["replace"]:
            problems.append((name, m["id"], "no-op"))
        if m["file"].endswith(".py") and n == 1:
            try:
                compile(text.replace(m["find"], m["replace"]), m["file"], "exec")
            except SyntaxError as exc:
                problems.append((name, m["id"], f"does not compile: {exc}"))
        all_pairs.add((m["file"], m["find"], m["replace"]))
    print(name, len(spec["mutants"]), "find-count histogram", dict(counts), "duplicate ids", dup,
          "keys", sorted({k for m in spec["mutants"] for k in m}))
    for m in spec["mutants"]:
        if m["id"].startswith("R94-m-"):
            print(json.dumps(m, indent=1))
print("problems", problems)
