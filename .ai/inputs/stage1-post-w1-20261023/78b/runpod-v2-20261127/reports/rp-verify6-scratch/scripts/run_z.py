"""Verifier (round 5) wrapper around the KIT'S OWN mutation runners: prepare(), run_suite() and verdict() unchanged.

    PY -B run_y.py MODE SOURCE_ROOT SCRATCH OUT.json SPEC.json|KIT BASELINE|ALL|ID[,ID...] [--timeout SECONDS]

MODE gated: tests/run_mutants_gated_78b.py as it is.  MODE rules: tests/run_mutants_78b.py as it is.
MODE kit: the gated runner's command over the kit's whole tests folder.
SPEC: my spec file (the module constant SPEC is replaced, nothing else), or KIT for the kit's own spec.
"""
import importlib.util, pathlib, sys

mode, source, scratch, out, spec, select, *rest = sys.argv[1:]
source = pathlib.Path(source).resolve()
name = {"gated": "run_mutants_gated_78b.py", "kit": "run_mutants_gated_78b.py", "rules": "run_mutants_78b.py"}[mode]
loaded = importlib.util.spec_from_file_location("kit_runner", source / "runkit" / "stage1-78b" / "tests" / name)
runner = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(runner)
if spec != "KIT":
    runner.SPEC = pathlib.Path(spec).resolve()
if mode == "kit":
    runner.TESTS = (runner.KIT_REL / "tests",)
sys.exit(runner.main([str(source), scratch, out, select, *rest]))
