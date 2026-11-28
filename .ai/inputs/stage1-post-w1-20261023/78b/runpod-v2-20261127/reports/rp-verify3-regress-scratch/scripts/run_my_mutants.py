"""Verifier's mutation runner: the kit's gated runner's rule (run_mutants_gated_78b.py), with the spec given by path.

    PY -B run_my_mutants.py SOURCE_ROOT SCRATCH OUT.json SPEC.json gated|kit ID[,ID...]|ALL|BASELINE

SOURCE_ROOT is never written: runkit/stage1-78b is copied to SCRATCH/repo/runkit/, every other entry is linked. The
baseline and each mutant run the SAME command: PY -B -m pytest -p no:cacheprovider -q -x -rfE --basetemp ... TESTS, cwd
SCRATCH/repo, PYTHONDONTWRITEBYTECODE=1. TESTS is the gated runner's three files ("gated") or the kit's whole test
folder ("kit"). KILLED: exit 1 with a FAILED line and no ERROR line. SURVIVED: exit 0. Anything else is INVALID.
"""
import hashlib, json, os, pathlib, shutil, subprocess, sys, time

KIT_REL = pathlib.Path("runkit/stage1-78b")
SETS = {"gated": [str(KIT_REL / "tests" / n) for n in ("test_gated_78b.py", "test_pp10_guard.py", "test_pp10_process_wide.py")],
        "kit": [str(KIT_REL / "tests")],
        "wide": [str(KIT_REL / "tests" / n) for n in ("test_gated_78b.py", "test_pp10_guard.py", "test_pp10_process_wide.py",
                                                     "test_rules_78b.py", "test_stage1_runkit.py", "test_kit_78b_shell.py")]}


def prepare(source, scratch):
    if scratch.exists():
        raise SystemExit(f"{scratch} exists")
    repo = scratch / "repo"
    (repo / "runkit").mkdir(parents=True)
    for entry in sorted(source.iterdir()):
        if entry.name not in ("runkit", ".git"):
            (repo / entry.name).symlink_to(entry.resolve())
    for entry in sorted((source / "runkit").iterdir()):
        if entry.name == KIT_REL.name:
            shutil.copytree(entry, repo / "runkit" / entry.name, symlinks=True, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        else:
            (repo / "runkit" / entry.name).symlink_to(entry.resolve())
    return repo


def run_suite(repo, scratch, n, tests, timeout=900):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-x", "-rfE", "--basetemp", str(scratch / f"pt-{n}"), *tests]
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    start = time.time()
    try:
        done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=timeout)
        code, text = done.returncode, done.stdout + done.stderr
    except subprocess.TimeoutExpired:
        code, text = None, ""
    shutil.rmtree(scratch / f"pt-{n}", ignore_errors=True)
    lines = text.splitlines()
    failed = [x[len("FAILED "):].split(" - ")[0] for x in lines if x.startswith("FAILED ")]
    errors = [x for x in lines if x.startswith("ERROR ")]
    tail = [x for x in lines if x.strip()][-1:] or [""]
    return {"exit": code, "failed": failed, "errors": len(errors), "tail": tail[0][-200:], "seconds": round(time.time() - start, 1),
            "command": " ".join(cmd[1:8]) + " ... " + " ".join(tests)}


def verdict(r):
    if r["exit"] == 1 and r["failed"] and not r["errors"]:
        return "killed"
    if r["exit"] == 0 and not r["errors"]:
        return "survived"
    return "invalid"


def main():
    source, scratch, out, spec_path, which, select = sys.argv[1:7]
    source, scratch, out = pathlib.Path(source), pathlib.Path(scratch), pathlib.Path(out)
    mutants = json.loads(pathlib.Path(spec_path).read_text())["mutants"]
    if select not in ("ALL", "BASELINE"):
        wanted = set(select.split(","))
        mutants = [m for m in mutants if m["id"] in wanted]
        assert len(mutants) == len(wanted), "unknown id"
    repo = prepare(source, scratch)
    kit = repo / KIT_REL
    report = {"utc_start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": str(source), "tests": which, "results": []}
    report["baseline"] = run_suite(repo, scratch, 0, SETS[which])
    if report["baseline"]["exit"] != 0 or select == "BASELINE":
        out.write_text(json.dumps(report, indent=1) + "\n")
        print(json.dumps({"baseline": report["baseline"]}))
        return 0 if report["baseline"]["exit"] == 0 else 2
    for n, m in enumerate(mutants, start=1):
        target = kit / m["file"]
        original = target.read_bytes()
        text = original.decode()
        entry = {"id": m["id"], "file": m["file"], "describes": m["describes"]}
        if text.count(m["find"]) != 1:
            entry.update(verdict="invalid", reason="find text not exactly once")
        else:
            target.write_bytes(text.replace(m["find"], m["replace"]).encode())
            r = run_suite(repo, scratch, n, SETS[which])
            entry.update(result=r, verdict=verdict(r))
            target.write_bytes(original)
            assert hashlib.sha256(target.read_bytes()).hexdigest() == hashlib.sha256(original).hexdigest()
        report["results"].append(entry)
        print(entry["id"], entry["verdict"], (entry.get("result") or {}).get("failed", [])[:1], (entry.get("result") or {}).get("seconds"), flush=True)
    report["utc_end"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out.write_text(json.dumps(report, indent=1) + "\n")
    counts = {v: sum(1 for e in report["results"] if e["verdict"] == v) for v in ("killed", "survived", "invalid")}
    print(json.dumps({"baseline": report["baseline"]["exit"], **counts}))
    return 0


sys.exit(main())
