"""Which tests fail, and on which line, under given gated mutants when the gated test file runs WITHOUT -x (the
runner stops at the first failure). In a copy made by the runner's own prepare(); restored after each mutant.

    PY -B teeth_f4.py SOURCE_ROOT SCRATCH OUT.json ID[,ID...]"""
import importlib.util, json, os, pathlib, re, subprocess, sys
source, scratch, out, ids = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), sys.argv[4].split(",")
tests = source / "runkit/stage1-78b/tests"
spec_ = importlib.util.spec_from_file_location("runner", tests / "run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(runner)
repo = runner.prepare(source, scratch)
kit = repo / "runkit/stage1-78b"
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
env["PYTHONDONTWRITEBYTECODE"] = "1"


def run(n):
    done = subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=line",
                           "--basetemp", str(scratch / f"pt-{n}"), "runkit/stage1-78b/tests/test_gated_78b.py", "-k",
                           "r91 or create or guard"], cwd=repo, env=env, capture_output=True, text=True, timeout=500)
    lines = (done.stdout + done.stderr).splitlines()
    failed = [x[7:].split(" - ")[0].split("::", 1)[1] for x in lines if x.startswith("FAILED ")]
    where = sorted({m.group(1) + ": " + m.group(2)[:110] for x in lines
                    for m in [re.match(r".*test_gated_78b\.py:(\d+): (.*)", x)] if m})
    return {"exit": done.returncode, "failed_cases": len(failed), "failed_tests": sorted({f.split("[")[0] for f in failed}),
            "errors": sum(x.startswith("ERROR ") for x in lines), "lines": where, "tail": lines[-1] if lines else ""}


report = {"baseline": run(0), "mutants": {}}
assert report["baseline"]["exit"] == 0, report["baseline"]
by = {m["id"]: m for m in json.loads((tests / "mutation_spec_gated_78b.json").read_text())["mutants"]}
for n, mid in enumerate(ids, 1):
    m = by[mid]
    target = kit / m["file"]; original = target.read_bytes(); text = original.decode()
    assert text.count(m["find"]) == 1
    target.write_bytes(text.replace(m["find"], m["replace"]).encode())
    report["mutants"][mid] = run(n)
    target.write_bytes(original)
    r = report["mutants"][mid]
    print(mid, r["failed_cases"], r["errors"], r["failed_tests"], r["lines"])
out.write_text(json.dumps(report, indent=1) + "\n")
print(report["baseline"]["tail"])
