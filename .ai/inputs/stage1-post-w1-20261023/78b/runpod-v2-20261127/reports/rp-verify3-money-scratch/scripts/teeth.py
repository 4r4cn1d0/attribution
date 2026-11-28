"""Do my probes fail when the kit's rule is broken? Each pair: (probe, mutant id). A mutated copy of the kit (no tests
folder) is made under S/mutkit/ID and the probe runs against it (VM_KIT_SRC). Expected: a non-zero exit with failed cases.
    PY -B teeth.py OUT.json PROBE:ID [PROBE:ID ...]"""
import json
import os
import pathlib
import shutil
import subprocess
import sys

S = pathlib.Path(__file__).resolve().parents[1]
KIT = S / "c" / "runkit" / "stage1-78b"
mutants = {m["id"]: m for m in json.loads((S / "out" / "my-mutants.json").read_text())["mutants"]}
mutants["LEAD-R92"] = {"id": "LEAD-R92", "file": "rules_78b.py", "find": "        return 0 < finite(price) <= MAX_PRICE_USD\n",
                       "replace": "        return finite(price) <= MAX_PRICE_USD\n"}
mutants["VH-NO-CLUSTER"] = {"id": "VH-NO-CLUSTER", "file": "host.py", "find": "?includeClusterPods=true&limit=", "replace": "?limit="}
mutants["VH-PRICE-ZERO"] = {"id": "VH-PRICE-ZERO", "file": "host.py", "find": "                and price > 0 and price <= MAX_PRICE)", "replace": "                and price <= MAX_PRICE)"}
mutants["VH-INTENT-LATE"] = {"id": "VH-INTENT-LATE", "file": "host.py",
                             "find": "    status, pod = api(\"POST\", \"/pods\", request)     # rp-migrate: ignore (a path under REST, the v2 base)\n",
                             "replace": "    (root / \"create-intent.json\").unlink()\n    status, pod = api(\"POST\", \"/pods\", request)     # rp-migrate: ignore (a path under REST, the v2 base)\n    save(root / \"create-intent.json\", {\"utc\": now(), \"cap_stop_utc\": settings[\"cap_stop_utc\"], \"cap_hours\": cap_hours, \"request_without_env\": {k: v for k, v in request.items() if k != \"env\"}, \"env_names\": sorted(env)})\n"}
mutants["VB-STATUS-V1"] = {"id": "VB-STATUS-V1", "file": "budget.py", "find": "        if not counts_as_running(p.get(\"desiredStatus\")):\n",
                           "replace": "        if p.get(\"desiredStatus\") != \"RUNNING\":\n"}
mutants["VB-OVERRIDE-OFF"] = {"id": "VB-OVERRIDE-OFF", "file": "budget.py", "find": "            if override.exists():\n", "replace": "            if False:\n"}
mutants["VB-EXIT3-ON-LIST-FAIL"] = {"id": "VB-EXIT3-ON-LIST-FAIL", "file": "host.py", "find": "        raise SystemExit(f\"cannot list pods ({status})\")\n",
                                    "replace": "        sys.exit(3)\n"}
out, rows = pathlib.Path(sys.argv[1]), []
for pair in sys.argv[2:]:
    probe, mid = pair.split(":")
    m = mutants[mid]
    kit = S / "mutkit" / mid / "stage1-78b"
    if kit.parent.exists():
        shutil.rmtree(kit.parent)
    shutil.copytree(KIT, kit, ignore=shutil.ignore_patterns("__pycache__", "tests"))
    text = (kit / m["file"]).read_text()
    assert text.count(m["find"]) == 1, (mid, text.count(m["find"]))
    (kit / m["file"]).write_text(text.replace(m["find"], m["replace"]))
    env = {**os.environ, "VM_KIT_SRC": str(kit), "VM_TEETH": mid}
    done = subprocess.run([sys.executable, "-B", str(S / "scripts" / f"{probe}.py")], capture_output=True, text=True, env=env, timeout=540)
    last = (done.stdout.strip().splitlines() or [""])[-1]
    rows.append({"probe": probe, "mutant": mid, "exit": done.returncode, "last_line": last[:160], "stderr_tail": done.stderr.strip()[-200:]})
    print(probe, mid, "exit", done.returncode, "|", last[:120], "|", done.stderr.strip()[-120:].replace("\n", " "))
    shutil.rmtree(kit.parent)
out.write_text(json.dumps(rows, indent=1) + "\n")
