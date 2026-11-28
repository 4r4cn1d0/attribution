"""test_11_cross_kit_counting (tests/test_rules_78b.py) under the three RX-1 mutants of THIS kit's budget.py, in a copy.
    PY -B teeth_test11.py SOURCE_ROOT SCRATCH OUT.json"""
import importlib.util, json, os, pathlib, subprocess, sys
source, scratch, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
tests = source / "runkit/stage1-78b/tests"
s = importlib.util.spec_from_file_location("runner", tests / "run_mutants_78b.py"); runner = importlib.util.module_from_spec(s); s.loader.exec_module(runner)
repo = runner.prepare(source, scratch); kit = repo / "runkit/stage1-78b"
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}; env["PYTHONDONTWRITEBYTECODE"] = "1"
def run(n):
    d = subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=no", "--basetemp", str(scratch / f"pt-{n}"),
                        "runkit/stage1-78b/tests/test_rules_78b.py", "-k", "test_11_cross_kit_counting"], cwd=repo, env=env, capture_output=True, text=True)
    lines = (d.stdout + d.stderr).splitlines()
    return {"exit": d.returncode, "failed": [x for x in lines if x.startswith("FAILED ")], "errors": sum(x.startswith("ERROR ") for x in lines), "tail": lines[-1]}
report = {"baseline": run(0)}
for n, m in enumerate([m for m in json.loads((tests / "mutation_spec_gated_78b.json").read_text())["mutants"] if m["id"].startswith("R91F3-m-rx1-")], 1):
    t = kit / m["file"]; orig = t.read_bytes(); t.write_bytes(orig.decode().replace(m["find"], m["replace"]).encode()); report[m["id"]] = run(n); t.write_bytes(orig)
out.write_text(json.dumps(report, indent=1) + "\n"); print(json.dumps({k: (v["exit"], len(v["failed"]), v["errors"], v["tail"][-40:]) for k, v in report.items()}, indent=1))
