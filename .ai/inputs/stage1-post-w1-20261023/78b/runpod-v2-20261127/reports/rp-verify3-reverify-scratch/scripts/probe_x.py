"""Runs the re-verifier's probe file in a prepared copy of the kit (the kit runner's prepare()): once on the kit's
code (the baseline), then once per mutant applied to the copy only.
    PY -B probe_x.py SOURCE_ROOT SCRATCH PROBE.py OUT.json SPEC.json ID[,ID...]"""
import hashlib, importlib.util, json, os, pathlib, shutil, subprocess, sys
source, scratch, probe, out, spec, ids = sys.argv[1:7]
source, scratch, out = pathlib.Path(source).resolve(), pathlib.Path(scratch), pathlib.Path(out)
loaded = importlib.util.spec_from_file_location("kit_runner", source / "runkit/stage1-78b/tests/run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(loaded); loaded.loader.exec_module(runner)
mutants = {m["id"]: m for m in json.loads(pathlib.Path(spec).read_text())["mutants"]}
repo = runner.prepare(source, scratch)
kit = repo / runner.KIT_REL
shutil.copy(probe, kit / "tests" / "test_vx_probe.py")

def run(n):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=short",
           "--basetemp", str(scratch / f"pt-{n}"), str(runner.KIT_REL / "tests" / "test_vx_probe.py")]
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=300)
    lines = (done.stdout + done.stderr).splitlines()
    return {"exit": done.returncode, "failed": [x[7:].split(" - ")[0].split("::")[-1] for x in lines if x.startswith("FAILED ")],
            "errors": sum(1 for x in lines if x.startswith("ERROR ")), "E": [x.strip()[:160] for x in lines if x.startswith("E  ")][:2],
            "tail": [x for x in lines if x.strip()][-1][-80:]}
report = {"baseline": run(0), "results": []}
print(json.dumps({"baseline": report["baseline"]}))
if report["baseline"]["exit"] == 0:
    for n, mid in enumerate(ids.split(","), start=1):
        m = mutants[mid]; target = kit / m["file"]; original = target.read_bytes(); body = original.decode()
        assert body.count(m["find"]) == 1, mid
        target.write_bytes(body.replace(m["find"], m["replace"]).encode())
        try:
            result = run(n)
        finally:
            target.write_bytes(original)
        report["results"].append({"id": mid, **result}); print(json.dumps({"id": mid, **result}))
out.write_text(json.dumps(report, indent=1) + "\n")
