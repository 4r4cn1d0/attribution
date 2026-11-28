"""Run the verifier's probe tests on the kit's code and under chosen mutants, in a prepared scratch copy (the kit
runner's prepare()). The probe tests are appended to the COPY's test_gated_78b.py; the source is never written.

    PY -B probe_y.py SOURCE_ROOT SCRATCH OUT.json PROBE.txt SPEC.json TEST_K[=MUTANT_ID] ...
"""
import importlib.util, json, os, pathlib, subprocess, sys

source, scratch, out, probe, spec = sys.argv[1:6]
pairs = [a.split("=", 1) if "=" in a else [a, None] for a in sys.argv[6:]]
source, scratch = pathlib.Path(source).resolve(), pathlib.Path(scratch)
loaded = importlib.util.spec_from_file_location("kit_runner", source / "runkit/stage1-78b/tests/run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(runner)
mutants = {m["id"]: m for m in json.loads(pathlib.Path(spec).read_text())["mutants"]}
repo = runner.prepare(source, scratch)
kit = repo / runner.KIT_REL
test_file = kit / "tests" / "test_gated_78b.py"
test_file.write_text(test_file.read_text() + pathlib.Path(probe).read_text())
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
env["PYTHONDONTWRITEBYTECODE"] = "1"


def run(n, k):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=short",
           "--basetemp", str(scratch / f"pt-{n}"), str(runner.KIT_REL / "tests" / "test_gated_78b.py"), "-k", k]
    done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=400)
    lines = (done.stdout + done.stderr).splitlines()
    return {"exit": done.returncode, "tail": ([x for x in lines if x.strip()] or [""])[-1][-80:],
            "E": [x.strip()[:300] for x in lines if x.startswith("E  ")][:6]}


results = {}
n = 0
for k, mid in pairs:
    n += 1
    results[f"{k} on the kit's code"] = run(n, k)
    if mid:
        m = mutants[mid]
        target = kit / m["file"]
        original = target.read_bytes()
        assert original.decode().count(m["find"]) == 1
        target.write_bytes(original.decode().replace(m["find"], m["replace"]).encode())
        try:
            n += 1
            results[f"{k} under {mid}"] = run(n, k)
        finally:
            target.write_bytes(original)
pathlib.Path(out).write_text(json.dumps(results, indent=1) + "\n")
print(json.dumps(results, indent=1))
