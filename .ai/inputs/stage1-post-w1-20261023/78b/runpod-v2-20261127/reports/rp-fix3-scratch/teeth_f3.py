"""Which tests fail under each R91F3-m-* mutant when the gated test file runs WITHOUT -x (the runner stops at the
first failure, so its report names one test only). In a copy; the copy's bytes are restored after each mutant.

    PY -B teeth_f3.py SOURCE_ROOT SCRATCH OUT.json"""
import importlib.util, json, os, pathlib, subprocess, sys
source, scratch, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
tests = source / "runkit/stage1-78b/tests"
spec_ = importlib.util.spec_from_file_location("runner", tests / "run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(runner)
repo = runner.prepare(source, scratch)
kit = repo / "runkit/stage1-78b"
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
env["PYTHONDONTWRITEBYTECODE"] = "1"


def run(n):
    done = subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=no",
                           "--basetemp", str(scratch / f"pt-{n}"), "runkit/stage1-78b/tests/test_gated_78b.py", "-k",
                           "r91 or create or guard"], cwd=repo, env=env, capture_output=True, text=True, timeout=500)
    lines = (done.stdout + done.stderr).splitlines()
    return {"exit": done.returncode, "failed": sorted({x[7:].split(" - ")[0].split("::", 1)[1].split("[")[0] for x in lines if x.startswith("FAILED ")}),
            "failed_cases": sum(x.startswith("FAILED ") for x in lines), "errors": sum(x.startswith("ERROR ") for x in lines),
            "tail": lines[-1] if lines else ""}


report = {"baseline": run(0), "mutants": {}}
assert report["baseline"]["exit"] == 0, report["baseline"]
mutants = [m for m in json.loads((tests / "mutation_spec_gated_78b.json").read_text())["mutants"] if m["id"].startswith("R91F3-m-")]
for n, m in enumerate(mutants, 1):
    target = kit / m["file"]; original = target.read_bytes(); text = original.decode()
    assert text.count(m["find"]) == 1
    target.write_bytes(text.replace(m["find"], m["replace"]).encode())
    report["mutants"][m["id"]] = run(n)
    target.write_bytes(original)
    print(m["id"], report["mutants"][m["id"]]["failed_cases"], report["mutants"][m["id"]]["errors"], report["mutants"][m["id"]]["failed"])
out.write_text(json.dumps(report, indent=1) + "\n")
