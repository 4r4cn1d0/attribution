"""Runs shards of one 7-8B mutation spec in parallel, each under macOS's sandbox with outbound IP denied.

    PY -B run_shards.py SOURCE_ROOT OUT_DIR SPEC SHARD_SIZE FIRST LAST

SPEC is gated, rules, runner or scorer. The spec's mutants are cut into shards of SHARD_SIZE in file order; shards
FIRST..LAST (0-based, inclusive) run at the same time, each with the kit's own runner (its baseline first, the same
command) in its own scratch folder, which is removed afterwards. Each shard's report is OUT_DIR/SPEC-NN.json. Prints
one line per shard and the totals; exit 0 only if every mutant of these shards was killed.
"""
import json, pathlib, shutil, subprocess, sys, time

SB = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'
RUNNERS = {"gated": ("run_mutants_gated_78b.py", "mutation_spec_gated_78b.json"),
           "rules": ("run_mutants_78b.py", "mutation_spec_rules_78b.json"),
           "runner": ("run_mutants_runner_78b.py", "mutation_spec_runner_78b.json"),
           "scorer": ("run_mutants_scorer_78b.py", "mutation_spec_scorer_78b.json")}


def main():
    source, out_dir, spec = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
    size, first, last = (int(a) for a in sys.argv[4:7])
    runner, spec_file = RUNNERS[spec]
    tests = source / "runkit" / "stage1-78b" / "tests"
    ids = [m["id"] for m in json.loads((tests / spec_file).read_text())["mutants"]]
    shards = [ids[i:i + size] for i in range(0, len(ids), size)]
    out_dir.mkdir(parents=True, exist_ok=True)
    started, jobs = time.time(), []
    for n in range(first, min(last, len(shards) - 1) + 1):
        scratch, out = out_dir / f"{spec}-{n:02d}.scratch", out_dir / f"{spec}-{n:02d}.json"
        shutil.rmtree(scratch, ignore_errors=True)
        out.unlink(missing_ok=True)
        cmd = ["sandbox-exec", "-p", SB, sys.executable, "-B", str(tests / runner), str(source), str(scratch), str(out),
               ",".join(shards[n])]
        jobs.append((n, scratch, out, subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                                       env={"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "PYTHONDONTWRITEBYTECODE": "1",
                                                            "HOME": str(pathlib.Path.home())})))
    total, bad = {}, []
    for n, scratch, out, job in jobs:
        text, _ = job.communicate()
        shutil.rmtree(scratch, ignore_errors=True)
        report = json.loads(out.read_text()) if out.exists() else {}
        counts = report.get("counts", {})
        for k, v in counts.items():
            total[k] = total.get(k, 0) + v
        bad += [(e["id"], e["verdict"], e.get("reason") or (e.get("result") or {}).get("tail")) for e in report.get("results", [])
                if e["verdict"] != "killed"]
        print(json.dumps({"shard": f"{spec}-{n:02d}", "mutants": len(shards[n]), "exit": job.returncode,
                          "baseline_exit": (report.get("baseline") or {}).get("exit"), "counts": counts}))
        if not out.exists():
            print(text[-600:])
    print(json.dumps({"spec": spec, "shards_in_spec": len(shards), "ran": [first, min(last, len(shards) - 1)],
                      "mutants_in_spec": len(ids), "total": total, "not_killed": bad,
                      "seconds": round(time.time() - started)}))
    return 0 if not bad and set(total) <= {"killed"} and total else 1


sys.exit(main())
