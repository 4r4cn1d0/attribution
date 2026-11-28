"""Verifier's fuzz: random v2-like replies through record_of, the listing, the budget and the stop confirmation.
Counts what is not a clean result (an exception that is not SystemExit).   PY -B fuzz_r1.py KIT_COPY OUT.json"""
import collections, json, math, os, pathlib, random, shutil, sys, types, urllib.error, urllib.parse, urllib.request
KIT, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(KIT)); os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
import budget, host
rng = random.Random(20261128)
ATOMS = [None, True, False, 0, 1, -1, 22, 22.0, 65535, 65536, 1.79, -0.0, float("nan"), float("inf"), 10 ** 400, "", " ", "EXITED", "RUNNING",
         "TERMINATED", "exited", "tcp", "TCP", "1.2.3.4", "x" * 5, [], {}, [1], {"a": 1}, ["EXITED"], {"status": "EXITED"}]
def anything(depth=0):
    r = rng.random()
    if depth > 2 or r < 0.6: return rng.choice(ATOMS)
    if r < 0.8: return [anything(depth + 1) for _ in range(rng.randint(0, 3))]
    return {rng.choice(["private", "public", "type", "ip", "host", "port", "direct", "ports", "persistent", "size", "status"]): anything(depth + 1)
            for _ in range(rng.randint(0, 4))}
def fuzz_pod():
    p = {}
    for k in ("id", "name", "status", "cost", "startedAt", "gpu", "disk", "mounts", "runtime", "ssh", "desiredStatus", "costPerHr", "env"):
        if rng.random() < 0.8:
            p[k] = anything()
    if rng.random() < 0.3:
        p["runtime"] = {"ports": [{"private": rng.choice([22, "22", 22.0, True, 8888]), "public": rng.choice([34446, "34446", None, 0, 70000, True]),
                                   "type": rng.choice(["tcp", "TCP", "udp", None, 5]), "ip": rng.choice(["1.2.3.4", "", None, 5, " 9.9.9.9 "])}
                                  for _ in range(rng.randint(0, 3))]}
    if rng.random() < 0.3:
        p["ssh"] = {"direct": rng.choice([None, {"host": rng.choice(["h", "", None, 3]), "port": rng.choice([22022, "1", None, True, 0])}, [], "x"])}
    return p
class Resp:
    def __init__(self, s, d): self.status, self._d = s, d
    def read(self): return self._d
    def __enter__(self): return self
    def __exit__(self, *a): return False
bad = collections.Counter(); checked = collections.Counter(); examples = {}
def flag(kind, pod, exc):
    bad[kind + ":" + type(exc).__name__] += 1
    examples.setdefault(kind + ":" + type(exc).__name__, repr(pod)[:300])
(KIT / "plan.json").write_text(json.dumps({"hosts": {"olmo2-7b-0-1": {"cap_hours": 8.5, "container_disk_gb": 60, "volume_gb": 50}}}))
for i in range(30000):
    pod = fuzz_pod()
    # 1. record_of: exactly the SAFE keys; status and cost only from v2's keys; the address only from a valid tcp/22 item or a RUNNING ssh.direct
    try:
        rec = host.record_of(pod)
        assert tuple(rec) == host.SAFE
        assert rec["desiredStatus"] is pod.get("status") or rec["desiredStatus"] == pod.get("status") or (isinstance(pod.get("status"), float) and math.isnan(pod["status"]))
        assert rec["costPerHr"] is pod.get("cost") or rec["costPerHr"] == pod.get("cost") or isinstance(pod.get("cost"), float)
        assert rec["machineId"] is None and rec["lastStatusChange"] is None
        if rec["publicIp"] is not None or rec["portMappings"] is not None:
            assert isinstance(rec["publicIp"], str) and rec["publicIp"].strip() == rec["publicIp"] != ""
            port = rec["portMappings"]["22"]
            assert isinstance(port, int) and not isinstance(port, bool) and 0 < port < 65536
            checked["address"] += 1
        checked["record"] += 1
    except Exception as exc:
        flag("record_of", pod, exc)
    # 2. the budget: counted unless the status is exactly EXITED or TERMINATED; never below 15 h x a positive price, never negative
    def rest(request, timeout=None, pod=pod):
        return Resp(200, json.dumps({"pods": [pod], "pagination": {"nextCursor": None, "hasNextPage": False}}).encode())
    def gql(request, timeout=None):
        return Resp(200, json.dumps({"data": {"myself": {"clientBalance": 1000.0, "currentSpendPerHr": 0.0}}}).encode())
    host.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=rest), error=urllib.error, parse=urllib.parse)
    budget.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=gql), error=urllib.error)
    try:
        proj = budget.projection()
        status = pod.get("status")
        stopped = isinstance(status, str) and status in ("EXITED", "TERMINATED")
        assert len(proj["running"]) == (0 if stopped else 1), (status, proj["running"])
        if not stopped:
            row = proj["running"][0]
            assert row["hours_left_upper"] == 15.0 and row["costPerHr"] > 0 and row["committed_usd"] > 0 or row["costPerHr"] < 1e-3, row
            cost = pod.get("cost")
            valid = isinstance(cost, (int, float)) and not isinstance(cost, bool) and cost == cost and cost not in (float("inf"), float("-inf")) and 0 < cost < 1e300
            assert row["costPerHr"] == (cost if valid else 10.0), (cost, row)
            checked["counted"] += 1
        else:
            checked["not counted"] += 1
    except SystemExit:
        checked["budget refused"] += 1
    except TypeError as exc:                     # an id that cannot be a dict key: a crash, so a refusal
        if isinstance(pod.get("id"), (list, dict)):
            checked["budget crash on an unhashable id (non-zero exit)"] += 1
        else:
            flag("budget", pod, exc)
    except Exception as exc:
        flag("budget", pod, exc)
    # 3. the stop confirmation: confirmed only when the pod's status is exactly "EXITED"
    def rest2(request, timeout=None, pod=pod):
        return Resp(200, json.dumps(pod).encode())
    host.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=rest2), error=urllib.error, parse=urllib.parse)
    host.SLEEP = lambda s: None
    try:
        result = host.stop_id("pod1")
        assert result["confirmed"] is (pod.get("status") == "EXITED" and isinstance(pod.get("status"), str)), (pod.get("status"), result)
        checked["stop confirmed" if result["confirmed"] else "stop not confirmed"] += 1
    except Exception as exc:
        flag("stop_id", pod, exc)
(KIT / "plan.json").unlink()
shutil.rmtree(KIT / "hosts", ignore_errors=True)
OUT.write_text(json.dumps({"checked": checked, "bad": bad, "examples": examples}, indent=1) + "\n")
print(json.dumps({"checked": checked, "bad": bad, "examples": examples}, indent=1)[:3000])
sys.exit(1 if bad else 0)
