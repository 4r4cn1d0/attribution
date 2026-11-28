"""Which of section 4d's tests fail under each R91F2-m-* mutant, WITHOUT -x (the kit's runner stops at the first
failure, so it shows one test only). The kit's runner's own prepare() makes the copy; the mutation is applied to the
copy only and the bytes are restored after each run.

    PY -B teeth_f2.py SOURCE_ROOT SCRATCH OUT.json
"""
import importlib.util, json, os, pathlib, re, shutil, subprocess, sys

source, scratch, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
kit_rel = pathlib.Path("runkit/stage1-78b")
spec_ = importlib.util.spec_from_file_location("runner", source / kit_rel / "tests" / "run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(runner)
repo = runner.prepare(source, scratch)
mutants = [m for m in json.loads((repo / kit_rel / "tests" / "mutation_spec_gated_78b.json").read_text())["mutants"]
           if m["id"].startswith("R91F2-m-")]
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
env["PYTHONDONTWRITEBYTECODE"] = "1"


def run(n):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=no", "--show-capture=no",
           "--basetemp", str(scratch / f"pt-{n}"), "-k", "r91_f2", str(kit_rel / "tests" / "test_gated_78b.py")]
    done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=300)
    shutil.rmtree(scratch / f"pt-{n}", ignore_errors=True)
    lines = (done.stdout + done.stderr).splitlines()
    failed = [re.sub(r"^FAILED \S+::", "", l).split(" - ")[0] for l in lines if l.startswith("FAILED ")]
    return {"exit": done.returncode, "failed": failed, "errors": sum(l.startswith("ERROR ") for l in lines),
            "tail": lines[-1] if lines else ""}


report = {"baseline": run(0), "mutants": {}}
assert report["baseline"]["exit"] == 0, report["baseline"]
for n, m in enumerate(mutants, 1):
    path = repo / kit_rel / m["file"]
    original = path.read_bytes()
    text = original.decode()
    assert text.count(m["find"]) == 1
    path.write_text(text.replace(m["find"], m["replace"]))
    try:
        report["mutants"][m["id"]] = run(n)
    finally:
        path.write_bytes(original)
out.write_text(json.dumps(report, indent=1) + "\n")
print(report["baseline"]["tail"])
for mid, r in report["mutants"].items():
    print(mid, r["exit"], r["errors"], len(r["failed"]), sorted({f.split("[")[0][:60] for f in r["failed"]}),
          sorted({f.split("[")[1].rstrip("]") for f in r["failed"] if "[" in f}))
