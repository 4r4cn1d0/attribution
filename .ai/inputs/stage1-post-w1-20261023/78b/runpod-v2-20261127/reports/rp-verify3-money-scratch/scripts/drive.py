"""Run one kit script as __main__ with my fake behind urllib.request.urlopen, and leave with the script's REAL exit
status. Usage: drive.py SCENARIO.json KIT SCRIPT [ARGS...]. The scenario: pods, page_size, balance, script (forced
outcomes per kind: [status, body], {"raise": "URLError"|"timeout"|"IncompleteRead"}, {"bytes": "..."} bodies, or null),
subprocess ("ok": the stop timer settings child is replaced). Writes SCENARIO.calls.json (the calls' kinds and paths)."""
import http.client
import json
import pathlib
import runpy
import socket
import sys
import time
import urllib.error

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as c

scenario_path = pathlib.Path(sys.argv[1])
scenario = json.loads(scenario_path.read_text())
kit, script, args = pathlib.Path(sys.argv[2]), sys.argv[3], sys.argv[4:]
slept = []
time.sleep = slept.append                      # host.SLEEP is bound to time.sleep at import


def decode(forced):
    if forced is None:
        return None
    if isinstance(forced, dict) and "raise" in forced:
        return {"URLError": urllib.error.URLError("no route"), "timeout": socket.timeout("timed out"),
                "IncompleteRead": http.client.IncompleteRead(b"{")}[forced["raise"]]
    status, body = forced
    if isinstance(body, dict) and set(body) == {"bytes"}:
        body = body["bytes"].encode()
    return status, body


fake = c.Fake(pods=scenario.get("pods", []), page_size=scenario.get("page_size", 1000), balance=scenario.get("balance", 100.0),
              stop_to=scenario.get("stop_to", "EXITED"))
for kind, queue in scenario.get("script", {}).items():
    fake.script[kind] = [decode(f) for f in queue]
if "repeat" in scenario:                        # one forced outcome for EVERY call of a kind
    kind, forced = scenario["repeat"]
    fake.script[kind] = [decode(forced)] * 1000
fake.install()
if scenario.get("no_key"):
    import os
    os.environ.pop("RUNPOD_OPERATOR_API_KEY")
sys.path[:] = [p for p in sys.path if "stage1-78b" not in p]
sys.path.insert(0, str(kit))
if scenario.get("subprocess") == "ok":            # process-wide: the script runs as __main__, not as the module "host"
    import subprocess
    real_run = subprocess.run

    def run(args, **kwargs):
        assert "pod-timer-settings" in args, f"a child process the probe did not expect: {args[:4]}"
        out = pathlib.Path(args[args.index("--out") + 1])
        out.write_text(json.dumps({"env": {"POD_TIMER_B64_00": c.REQUEST_CANARY, "POD_TIMER_CAP_MINUTES": "510 " + c.REQUEST_CANARY},
                                   "docker_start_cmd": ["bash", "-c", "exec sleep infinity"],
                                   "cap_stop_utc": "2026-11-29T20:00:00+00:00"}))
        return subprocess.CompletedProcess(args, 0)
    subprocess.run = run
sys.argv = [str(kit / script), *args]
try:
    runpy.run_path(str(kit / script), run_name="__main__")
finally:
    pathlib.Path(str(scenario_path) + ".calls.json").write_text(json.dumps(
        {"kinds": fake.kinds, "paths": [p for _, p, _ in fake.calls], "bodies": [b if k == "action" else None for (_, _, b), k in zip(fake.calls, fake.kinds)],
         "slept": slept}) + "\n")
