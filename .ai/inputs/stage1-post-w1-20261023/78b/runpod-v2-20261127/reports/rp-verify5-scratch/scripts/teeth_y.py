"""HOW a mutant is killed: the kit runner's prepare() and its pytest command (with -x) plus --tb=short; the baseline
runs first with the same command. For each mutant: exit code, FAILED names, ERROR count, the failing line of the
test file, the E lines, and the kind (assert / pytest.raises / an exception through the test body).

    PY -B teeth_y.py MODE SOURCE_ROOT SCRATCH OUT.json SPEC.json|KIT ID[,ID...]
"""
import importlib.util, json, os, pathlib, re, subprocess, sys

mode, source, scratch, out, spec, select = sys.argv[1:7]
source, scratch = pathlib.Path(source).resolve(), pathlib.Path(scratch)
name = {"gated": "run_mutants_gated_78b.py", "rules": "run_mutants_78b.py"}[mode]
loaded = importlib.util.spec_from_file_location("kit_runner", source / "runkit/stage1-78b/tests" / name)
runner = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(runner)
spec_path = source / runner.SPEC if spec == "KIT" else pathlib.Path(spec)
mutants = {m["id"]: m for m in json.loads(spec_path.read_text())["mutants"]}
tests = [str(t) for t in (runner.TESTS if mode == "gated" else (runner.TEST,))]
repo = runner.prepare(source, scratch)
kit = repo / runner.KIT_REL
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
env["PYTHONDONTWRITEBYTECODE"] = "1"


def run(n):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x", "-rfE", "--tb=short",
           "--basetemp", str(scratch / f"pt-{n}"), *tests]
    done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=500)
    return done.returncode, done.stdout + done.stderr


results = {}
code, text = run(0)
results["BASELINE"] = {"exit": code, "tail": text.strip().splitlines()[-1][-60:]}
if code != 0:
    pathlib.Path(out).write_text(json.dumps(results, indent=1) + "\n")
    raise SystemExit("the baseline did not exit 0")
for n, mid in enumerate(select.split(","), start=1):
    m = mutants[mid]
    target = kit / m["file"]
    original = target.read_bytes()
    body = original.decode()
    assert body.count(m["find"]) == 1, mid
    target.write_bytes(body.replace(m["find"], m["replace"]).encode())
    try:
        code, text = run(n)
    finally:
        target.write_bytes(original)
    lines = text.splitlines()
    failed = [x for x in lines if x.startswith("FAILED ")]
    errors = [x for x in lines if x.startswith("ERROR ")]
    e_lines = [x.strip() for x in lines if x.startswith("E  ")]
    where = [x.strip() for x in lines if re.match(r"^runkit/stage1-78b/tests/\S+:\d+: in ", x)]
    frames = [x.strip() for x in lines if re.match(r"^\S+\.py:\d+: in ", x)]
    first_e = e_lines[0] if e_lines else ""
    kind = ("assert" if first_e.startswith(("E   assert", "E   AssertionError")) else
            "pytest.raises" if "DID NOT RAISE" in first_e or "Regex pattern did not match" in " ".join(e_lines[:3]) else
            "exception through the test: " + first_e[4:60])
    results[mid] = {"exit": code, "failed": [f[7:].split(" - ")[0].split("::")[-1][:140] for f in failed],
                    "errors": len(errors), "where": where[-1:], "last_frame": frames[-1:], "kind": kind,
                    "E": [e[:240] for e in e_lines[:4]]}
pathlib.Path(out).write_text(json.dumps(results, indent=1) + "\n")
print(json.dumps({k: (v.get("exit"), len(v.get("failed", [])), v.get("errors"), v.get("kind")) for k, v in results.items()}))
