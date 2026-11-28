"""Verifier, round 2: what the orphan check does when the listing holds a TERMINATED (or EXITED) pod of this host's name
and v2 answers 409 to the stop (the specification: stop is valid for RUNNING, PROVISIONING, STARTING only).
    PY -B probe_terminated_r2.py KIT_COPY OUT.json"""
import io, json, os, pathlib, sys, urllib.error, urllib.request
KIT, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(KIT)); os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
import budget, host
HOST = "olmo2-7b-0-1"
(KIT / "plan.json").write_text(json.dumps({"hosts": {HOST: {"cap_hours": 8.5, "container_disk_gb": 60, "volume_gb": 50}}}))
NAME = host.rules.POD_NAME_PREFIX + HOST
class Resp:
    def __init__(self, s, d): self.status, self._d = s, d
    def read(self): return self._d
    def __enter__(self): return self
    def __exit__(self, *a): return False
out = {}
for status in ("TERMINATED", "EXITED", "ERROR"):
    import shutil; shutil.rmtree(KIT / "hosts", ignore_errors=True)
    pods = [{"id": "gone", "name": NAME, "status": status, "cost": 1.79, "env": {"A": "canary-zz"}}]
    calls, slept = [], []
    def urlopen(request, timeout=None, pods=pods):
        url, method = request.full_url, request.get_method()
        if url.endswith("/graphql"):
            return Resp(200, json.dumps({"data": {"myself": {"clientBalance": 100.0, "currentSpendPerHr": 0.0}}}).encode())
        path = url[len("https://api.runpod.io/v2"):]; calls.append((method, path.split("?")[0]))
        if method == "GET" and path.startswith("/pods?"):
            return Resp(200, json.dumps({"pods": pods, "pagination": {"nextCursor": None, "hasNextPage": False}}).encode())
        if method == "POST" and path.endswith("/action"):       # not valid for this status
            raise urllib.error.HTTPError(url, 409, "Conflict", None, io.BytesIO(json.dumps({"title": "Conflict", "status": 409, "detail": "canary-zz"}).encode()))
        if method == "GET":
            return Resp(200, json.dumps(pods[0]).encode())
        raise AssertionError(path)
    urllib.request.urlopen = urlopen; host.SLEEP = slept.append
    try:
        host.reconcile(HOST); said = "no exit"
    except SystemExit as exc:
        said = str(exc.code)
    line = json.loads((KIT / "hosts" / HOST / "orphans.jsonl").read_text())
    out[status] = {"said": said, "stop": {k: line["stop"][k] for k in ("status", "attempts", "desiredStatus", "confirmed")},
                   "seconds_slept": sum(slept), "actions": sum(1 for m, p in calls if p.endswith("/action")),
                   "reads": sum(1 for m, p in calls if m == "GET" and p == "/pods/gone"),
                   "next_name": host.name_of(HOST), "counted_by_the_budget": [r["name"] for r in budget.projection()["running"]],
                   "canary_in_record": "canary-zz" in json.dumps(line)}
    print(status, json.dumps(out[status]))
OUT.write_text(json.dumps(out, indent=1) + "\n")
