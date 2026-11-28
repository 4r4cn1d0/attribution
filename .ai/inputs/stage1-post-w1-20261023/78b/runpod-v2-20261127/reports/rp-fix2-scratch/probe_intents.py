"""An observation probe (not a spec mutant): does any test of the kit's WHOLE test folder hold budget.py's rule
"a create-intent.json without a pod.json counts in the committed spend"? Applies one change to a copy (the kit's
runner's prepare()), runs runkit/stage1-78b/tests without -x, restores nothing in the source (never written).

    PY -B probe_intents.py SOURCE_ROOT SCRATCH OUT.json
"""
import importlib.util, json, os, pathlib, subprocess, sys

source, scratch, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
kit_rel = pathlib.Path("runkit/stage1-78b")
spec_ = importlib.util.spec_from_file_location("runner", source / kit_rel / "tests" / "run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(runner)
repo = runner.prepare(source, scratch)
path = repo / kit_rel / "budget.py"
text = path.read_text()
FIND, REPLACE = "    running += pending_intents(now)\n", "    running += []\n"
assert text.count(FIND) == 1
env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
env["PYTHONDONTWRITEBYTECODE"] = "1"
report = {}
for name, body in (("baseline", text), ("no intent is counted", text.replace(FIND, REPLACE))):
    path.write_text(body)
    done = subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=no",
                           "--show-capture=no", "--basetemp", str(scratch / "pt"), str(kit_rel / "tests")],
                          cwd=repo, env=env, capture_output=True, text=True, timeout=500)
    lines = (done.stdout + done.stderr).splitlines()
    report[name] = {"exit": done.returncode, "failed": [l for l in lines if l.startswith("FAILED ")][:10],
                    "errors": sum(l.startswith("ERROR ") for l in lines), "tail": lines[-1] if lines else ""}
    print(name, report[name])
out.write_text(json.dumps(report, indent=1) + "\n")
