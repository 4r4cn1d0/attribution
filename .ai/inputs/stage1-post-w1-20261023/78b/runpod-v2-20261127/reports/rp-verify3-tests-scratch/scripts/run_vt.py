"""Verifier 3's wrapper around the KIT'S OWN mutation runners (their prepare(), run_suite() and verdict() unchanged).

    PY -B run_vt.py MODE SOURCE_ROOT SCRATCH OUT.json SPEC.json BASELINE|ALL|ID[,ID...] [--timeout SECONDS]

MODE gated: runkit/stage1-78b/tests/run_mutants_gated_78b.py as it is (its three test files), with my spec file.
MODE kit:   the same runner, the same pytest command, over the kit's WHOLE tests folder (TESTS = the folder).
MODE rules: runkit/stage1-78b/tests/run_mutants_78b.py as it is (tests/test_rules_78b.py), with my spec file.
Only two module constants are replaced (SPEC, and TESTS for MODE kit); the baseline runs first with the same command.
"""
import importlib.util, pathlib, sys

mode, source, scratch, out, spec, select, *rest = sys.argv[1:]
source = pathlib.Path(source).resolve()
name = {"gated": "run_mutants_gated_78b.py", "kit": "run_mutants_gated_78b.py", "rules": "run_mutants_78b.py"}[mode]
path = source / "runkit" / "stage1-78b" / "tests" / name
loaded = importlib.util.spec_from_file_location("kit_runner", path)
runner = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(runner)
runner.SPEC = pathlib.Path(spec).resolve()          # args.source / SPEC is this absolute path
if mode == "kit":
    runner.TESTS = (runner.KIT_REL / "tests",)
sys.exit(runner.main([str(source), scratch, out, select, *rest]))
