"""Item 3: one run per mutant of the kit's own specs, to READ the failing assertion. The kit runner's prepare() makes
the copy; the mutant is applied to the copy only; the command is the runner's (the same test files, -p no:cacheprovider
-q -rfE) with --tb=short added and WITHOUT -x, so every failing test and its assertion line is printed. The baseline
runs first with the same command. Output: OUT/<id>.txt per mutant and OUT/summary-<tag>.json.

    PY -B item3_run.py gated|rules SOURCE_ROOT SCRATCH OUT TAG ID[,ID...]
"""
import hashlib, importlib.util, json, os, pathlib, shutil, subprocess, sys

mode, source, scratch, out, tag, ids = sys.argv[1:7]
source, scratch, out = pathlib.Path(source).resolve(), pathlib.Path(scratch), pathlib.Path(out)
name = {"gated": "run_mutants_gated_78b.py", "rules": "run_mutants_78b.py"}[mode]
loaded = importlib.util.spec_from_file_location("kit_runner", source / "runkit/stage1-78b/tests" / name)
runner = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(runner)
tests = [str(t) for t in (runner.TESTS if mode == "gated" else (runner.TEST,))]
spec = {m["id"]: m for m in json.loads(pathlib.Path(os.environ.get("VT_SPEC") or (source / runner.SPEC)).read_text())["mutants"]}
repo = runner.prepare(source, scratch)
kit = repo / runner.KIT_REL
out.mkdir(parents=True, exist_ok=True)


def run(n: int):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=short",
           "--basetemp", str(scratch / f"pt-{n}"), *tests]
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=420)
        code, text = done.returncode, done.stdout + done.stderr
    except subprocess.TimeoutExpired as exc:
        code, text = None, (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
    shutil.rmtree(scratch / f"pt-{n}", ignore_errors=True)
    return code, text


summary = {"mode": mode, "tests": tests, "results": []}
code, text = run(0)
summary["baseline"] = {"exit": code, "tail": [x for x in text.splitlines() if x.strip()][-1]}
if code != 0:
    (out / f"summary-{tag}.json").write_text(json.dumps(summary, indent=1) + "\n")
    sys.exit(2)
for n, mid in enumerate(ids.split(","), start=1):
    m = spec[mid]
    target = kit / m["file"]
    original = target.read_bytes()
    body = original.decode("utf-8")
    assert body.count(m["find"]) == 1, mid
    target.write_bytes(body.replace(m["find"], m["replace"]).encode("utf-8"))
    code, text = run(n)
    target.write_bytes(original)
    assert hashlib.sha256(target.read_bytes()).hexdigest() == hashlib.sha256(original).hexdigest()
    lines = text.splitlines()
    failed = [x[len("FAILED "):].split(" - ")[0].split("::")[-1] for x in lines if x.startswith("FAILED ")]
    errors = [x for x in lines if x.startswith("ERROR ")]
    (out / f"{mid}.txt").write_text(text)
    summary["results"].append({"id": mid, "exit": code, "failed": failed, "errors": len(errors),
                               "tail": [x for x in lines if x.strip()][-1][-160:]})
    print(json.dumps({"id": mid, "exit": code, "n_failed": len(failed), "errors": len(errors)}))
(out / f"summary-{tag}.json").write_text(json.dumps(summary, indent=1) + "\n")
