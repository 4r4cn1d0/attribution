"""Run the verifier's mutants with the kit's own runner functions (the same prepare, command and verdict rule).
    PY -B run_my_mutants.py SOURCE SCRATCH OUT.json MODE ID[,ID...]
MODE: gated (the gated runner's three test files, -x), rules (tests/test_rules_78b.py, -x) or kit (the whole tests
folder, -x). The baseline runs first with the same command and must exit 0. killed = exit 1, a FAILED line, no ERROR
line; exit 0 = survived; anything else (a timeout too) = invalid."""
import importlib.util
import json
import pathlib
import sys

source, scratch, out, mode, ids = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), sys.argv[4], sys.argv[5].split(",")
S = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("kit_runner", source / "runkit/stage1-78b/tests/run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
if mode == "rules":
    runner.TESTS = (runner.KIT_REL / "tests" / "test_rules_78b.py",)
elif mode == "kit":
    runner.TESTS = (runner.KIT_REL / "tests",)
else:
    assert mode == "gated"
mutants = [m for m in json.loads((S / "out" / "my-mutants.json").read_text())["mutants"] if m["id"] in ids]
assert len(mutants) == len(ids), "unknown id"
repo = runner.prepare(source, scratch)
kit = repo / runner.KIT_REL
timeout = int(sys.argv[6]) if len(sys.argv) > 6 else 500
report = {"mode": mode, "tests": [str(t) for t in runner.TESTS], "utc_start": runner.utc(), "results": []}
report["baseline"] = runner.run_suite(repo, scratch, 0, timeout)
if report["baseline"]["exit"] != 0:
    out.write_text(json.dumps(report, indent=1) + "\n")
    print("the baseline did not exit 0:", report["baseline"])
    sys.exit(2)
for n, m in enumerate(mutants, start=1):
    target = kit / m["file"]
    original = target.read_bytes()
    text = original.decode()
    assert text.count(m["find"]) == 1
    target.write_bytes(text.replace(m["find"], m["replace"]).encode())
    r = runner.run_suite(repo, scratch, n, timeout)
    target.write_bytes(original)
    report["results"].append({"id": m["id"], "describes": m["describes"], "file": m["file"], "result": r, "verdict": runner.verdict(r)})
    print(m["id"], runner.verdict(r), r["exit"], (r["failed"] or [""])[0][-110:], "|", r["tail"])
report["utc_end"] = runner.utc()
out.write_text(json.dumps(report, indent=1) + "\n")
print("baseline:", report["baseline"]["exit"], report["baseline"]["tail"])
