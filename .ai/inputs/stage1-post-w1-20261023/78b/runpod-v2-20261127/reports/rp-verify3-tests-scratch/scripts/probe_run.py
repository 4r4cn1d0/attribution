"""Runs verifier 3's probe file in a prepared copy of the kit (the kit runner's prepare()): once on the kit's code
(the baseline), then once per surviving mutant applied to the copy only. The probe passes on the baseline and must
fail under each mutant.   PY -B probe_run.py SOURCE_ROOT SCRATCH PROBE.py OUT.json SPEC.json[,SPEC2.json] ID[,ID...]"""
import hashlib, importlib.util, json, os, pathlib, shutil, subprocess, sys

source, scratch, probe, out, specs, ids = sys.argv[1:7]
source, scratch, out = pathlib.Path(source).resolve(), pathlib.Path(scratch), pathlib.Path(out)
loaded = importlib.util.spec_from_file_location("kit_runner", source / "runkit/stage1-78b/tests/run_mutants_gated_78b.py")
runner = importlib.util.module_from_spec(loaded)
loaded.loader.exec_module(runner)
mutants = {m["id"]: m for s in specs.split(",") for m in json.loads(pathlib.Path(s).read_text())["mutants"]}
repo = runner.prepare(source, scratch)
kit = repo / runner.KIT_REL
shutil.copy(probe, kit / "tests" / "test_vt3_probe.py")


def run(n: int):
    cmd = [sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rfE", "--tb=short",
           "--basetemp", str(scratch / f"pt-{n}"), str(runner.KIT_REL / "tests" / "test_vt3_probe.py")]
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS", "PYTEST_PLUGINS")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    done = subprocess.run(cmd, cwd=repo, env=env, capture_output=True, text=True, timeout=300)
    shutil.rmtree(scratch / f"pt-{n}", ignore_errors=True)
    text = done.stdout + done.stderr
    lines = text.splitlines()
    return {"exit": done.returncode, "failed": sorted({x[len("FAILED "):].split(" - ")[0].split("::")[-1].split("[")[0]
                                                        for x in lines if x.startswith("FAILED ")}),
            "n_failed": sum(1 for x in lines if x.startswith("FAILED ")), "errors": sum(1 for x in lines if x.startswith("ERROR ")),
            "tail": [x for x in lines if x.strip()][-1][-120:]}, text


report = {"results": []}
report["baseline"], text = run(0)
(out.parent / "probe-baseline.txt").write_text(text)
print(json.dumps({"baseline": report["baseline"]}))
if report["baseline"]["exit"] == 0:
    for n, mid in enumerate(ids.split(","), start=1):
        m = mutants[mid]
        target = kit / m["file"]
        original = target.read_bytes()
        body = original.decode("utf-8")
        assert body.count(m["find"]) == 1, mid
        target.write_bytes(body.replace(m["find"], m["replace"]).encode("utf-8"))
        result, text = run(n)
        target.write_bytes(original)
        assert hashlib.sha256(target.read_bytes()).digest() == hashlib.sha256(original).digest()
        (out.parent / f"probe-{mid}.txt").write_text(text)
        report["results"].append({"id": mid, **result})
        print(json.dumps({"id": mid, **result}))
out.write_text(json.dumps(report, indent=1) + "\n")
