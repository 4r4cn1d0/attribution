"""Teeth check: apply one text change to a copy of the kit, run the given test nodes (no -x), report each node's result.
    PY -B teeth.py SOURCE_ROOT SCRATCH OUT.json CASES.json
CASES.json: [{"id", "file", "find", "replace", "nodes": [...]}]. The baseline (no change) runs the same command first."""
import hashlib, importlib.util, json, os, pathlib, shutil, subprocess, sys
here = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rmm", here / "run_my_mutants.py")
src = (here / "run_my_mutants.py").read_text().replace("sys.exit(main())", "")
ns = {}; exec(compile(src, "run_my_mutants.py", "exec"), ns)
source, scratch, out, cases = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), json.loads(pathlib.Path(sys.argv[4]).read_text())
repo = ns["prepare"](source, scratch); kit = repo / "runkit/stage1-78b"
def run(nodes, n):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=line", "--basetemp", str(scratch / f"pt-{n}"), *nodes]
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}; env["PYTHONDONTWRITEBYTECODE"] = "1"
    done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=500)
    lines = (done.stdout + done.stderr).splitlines()
    shutil.rmtree(scratch / f"pt-{n}", ignore_errors=True)
    return {"exit": done.returncode, "failed": [x[7:].split(" - ")[0] for x in lines if x.startswith("FAILED ")],
            "errors": [x for x in lines if x.startswith("ERROR ")], "tail": ([x for x in lines if x.strip()] or [""])[-1][-160:]}
report = []
for n, c in enumerate(cases):
    nodes = ["runkit/stage1-78b/" + x for x in c["nodes"]]
    base = run(nodes, f"{n}b")
    target = kit / c["file"]; original = target.read_bytes(); text = original.decode()
    assert text.count(c["find"]) == 1, (c["id"], text.count(c["find"]))
    target.write_bytes(text.replace(c["find"], c["replace"]).encode())
    r = run(nodes, f"{n}m")
    target.write_bytes(original)
    report.append({"id": c["id"], "baseline": base, "mutated": r})
    print(c["id"], "| baseline exit", base["exit"], base["tail"], "| mutated exit", r["exit"], "failed:", r["failed"], "errors:", len(r["errors"]), flush=True)
out.write_text(json.dumps(report, indent=1) + "\n")
