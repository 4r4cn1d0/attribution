"""Runs given mutant ids of one 7-8B spec with the kit's own runner, in N parallel shards, each under macOS's sandbox
with outbound IP denied (the baseline first in each shard, the same command).

    PY -B run_ids.py SOURCE_ROOT OUT_DIR TAG SPEC N ID[,ID...]|@FILE
SPEC is gated or rules. Reports: OUT_DIR/TAG-NN.json. Exit 0 only if every mutant was killed."""
import json, pathlib, shutil, subprocess, sys, time
SB = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'
RUNNERS = {"gated": "run_mutants_gated_78b.py", "rules": "run_mutants_78b.py"}
source, out_dir, tag, spec, n = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5])
arg = sys.argv[6]
ids = [i for i in (pathlib.Path(arg[1:]).read_text().replace("\n", ",") if arg.startswith("@") else arg).split(",") if i]
shards = [ids[i::n] for i in range(n) if ids[i::n]]
runner = source / "runkit" / "stage1-78b" / "tests" / RUNNERS[spec]
started, jobs = time.time(), []
for k, shard in enumerate(shards):
    scratch, out = out_dir / f"{tag}-{k:02d}.scratch", out_dir / f"{tag}-{k:02d}.json"
    shutil.rmtree(scratch, ignore_errors=True); out.unlink(missing_ok=True)
    cmd = ["sandbox-exec", "-p", SB, sys.executable, "-B", str(runner), str(source), str(scratch), str(out), ",".join(shard)]
    jobs.append((k, shard, scratch, out, subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                 env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "PYTHONDONTWRITEBYTECODE": "1", "HOME": str(pathlib.Path.home())})))
total, bad, killed_by = {}, [], {}
for k, shard, scratch, out, job in jobs:
    text, _ = job.communicate()
    shutil.rmtree(scratch, ignore_errors=True)
    report = json.loads(out.read_text()) if out.exists() else {}
    for key, v in report.get("counts", {}).items():
        total[key] = total.get(key, 0) + v
    for e in report.get("results", []):
        if e["verdict"] != "killed":
            bad.append((e["id"], e["verdict"], e.get("reason") or (e.get("result") or {}).get("tail")))
        else:
            killed_by[e["id"]] = e["result"]["failed"][0].split("::", 1)[1]
    print(json.dumps({"shard": f"{tag}-{k:02d}", "mutants": len(shard), "exit": job.returncode,
                      "baseline": report.get("baseline"), "counts": report.get("counts")}))
    if not out.exists():
        print(text[-800:])
(out_dir / f"{tag}-killed-by.json").write_text(json.dumps(killed_by, indent=1, sort_keys=True) + "\n")
print(json.dumps({"tag": tag, "ids": len(ids), "total": total, "not_killed": bad, "seconds": round(time.time() - started)}))
sys.exit(0 if not bad and set(total) <= {"killed"} and sum(total.values()) == len(ids) else 1)
