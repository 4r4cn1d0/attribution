"""Every find text of the kit's mutation specs occurs exactly once in its file; no id twice.  python3 check_specs.py KIT"""
import json, pathlib, sys, collections
kit = pathlib.Path(sys.argv[1]); bad = 0
for spec_path in sorted((kit / "tests").glob("mutation_spec_*.json")):
    spec = json.loads(spec_path.read_text())
    ids = collections.Counter(m["id"] for m in spec["mutants"])
    dup = [i for i, n in ids.items() if n > 1]
    wrong = [(m["id"], (kit / m["file"]).read_text().count(m["find"])) for m in spec["mutants"]
             if (kit / m["file"]).read_text().count(m["find"]) != 1]
    same = [m["id"] for m in spec["mutants"] if m["find"] == m["replace"]]
    keys = collections.Counter(tuple(sorted(m)) for m in spec["mutants"])
    print(spec_path.name, len(spec["mutants"]), "dup", dup, "not once", wrong, "no-op", same, dict(keys))
    bad += len(dup) + len(wrong) + len(same)
sys.exit(1 if bad else 0)
