"""One test (-k EXPR) on the kit's code and under each given mutant of the kit's gated spec, in a prepared scratch copy
(the kit runner's prepare(); the source is never written). Baseline first, the same command.
    PY -B one_test_under_mutants.py SOURCE_ROOT SCRATCH OUT.json K_EXPR ID[,ID...]"""
import importlib.util, json, os, pathlib, re, subprocess, sys

source, scratch, out, k, select = sys.argv[1:6]
source, scratch = pathlib.Path(source).resolve(), pathlib.Path(scratch)
loaded = importlib.util.spec_from_file_location("kit_runner", source / "runkit/stage1-78b/tests/run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(runner)
mutants = {m["id"]: m for m in json.loads((source / runner.SPEC).read_text())["mutants"]}
repo = runner.prepare(source, scratch)
kit = repo / runner.KIT_REL
env = {key: v for key, v in os.environ.items() if key not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
env["PYTHONDONTWRITEBYTECODE"] = "1"


def run(n):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=short",
           "--basetemp", str(scratch / f"pt-{n}"), str(runner.KIT_REL / "tests" / "test_gated_78b.py"), "-k", k]
    done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=400)
    lines = (done.stdout + done.stderr).splitlines()
    e_lines = [x.strip() for x in lines if x.startswith("E  ")]
    return {"exit": done.returncode, "tail": ([x for x in lines if x.strip()] or [""])[-1][-70:],
            "failed": len([x for x in lines if x.startswith("FAILED ")]), "errors": len([x for x in lines if x.startswith("ERROR ")]),
            "where": sorted({re.match(r"^\S+:(\d+): in ", x).group(1) for x in lines if re.match(r"^runkit/\S+:\d+: in test_", x)}),
            "first_E": [e[:120] for e in e_lines[:1]]}


results = {"BASELINE": run(0)}
assert results["BASELINE"]["exit"] == 0, results
for n, mid in enumerate(select.split(","), start=1):
    m = mutants[mid]
    target = kit / m["file"]
    original = target.read_bytes()
    assert original.decode().count(m["find"]) == 1
    target.write_bytes(original.decode().replace(m["find"], m["replace"]).encode())
    try:
        results[mid] = run(n)
    finally:
        target.write_bytes(original)
pathlib.Path(out).write_text(json.dumps(results, indent=1) + "\n")
print(json.dumps(results, indent=1))
