"""The re-verifier's wrapper around the KIT'S OWN mutation runners (prepare(), run_suite() and verdict() unchanged).

    PY -B run_x.py MODE SOURCE_ROOT SCRATCH OUT.json SPEC.json|KIT BASELINE|ALL|ID[,ID...] [--timeout SECONDS]

MODE gated: tests/run_mutants_gated_78b.py as it is (its three test files).
MODE kit:   the same runner and pytest command over the kit's WHOLE tests folder.
MODE rules: tests/run_mutants_78b.py as it is.
SPEC: my spec file, or the word KIT for the kit's own spec. The baseline runs first with the same command.
"""
import importlib.util, pathlib, sys

mode, source, scratch, out, spec, select, *rest = sys.argv[1:]
source = pathlib.Path(source).resolve()
name = {"gated": "run_mutants_gated_78b.py", "kit": "run_mutants_gated_78b.py", "rules": "run_mutants_78b.py"}[mode]
path = source / "runkit" / "stage1-78b" / "tests" / name
loaded = importlib.util.spec_from_file_location("kit_runner", path)
runner = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(runner)
if spec != "KIT":
    runner.SPEC = pathlib.Path(spec).resolve()
if mode == "kit":
    runner.TESTS = (runner.KIT_REL / "tests",)
sys.exit(runner.main([str(source), scratch, out, select, *rest]))
