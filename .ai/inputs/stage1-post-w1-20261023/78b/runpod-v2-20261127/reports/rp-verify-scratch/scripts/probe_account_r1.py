"""Verifier's probe of account.py after fix round 1: the saved file, the printout and the exit for a whole listing, an
empty whole listing, and a listing that failed or is not complete.   PY -B probe_account_r1.py KIT_COPY OUT.json"""
import contextlib, http.client, io, json, os, pathlib, sys, types, urllib.error, urllib.parse, urllib.request
KIT, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(KIT))
os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
import host
CANARY = "canary-r1-acct-9e"
class Resp:
    def __init__(self, s, d): self.status, self._d = s, d
    def read(self): return self._d
    def __enter__(self): return self
    def __exit__(self, *a): return False
def graphql(request, timeout=None):
    assert request.full_url == "https://api.runpod.io/graphql"
    return Resp(200, json.dumps({"data": {"myself": {"clientBalance": 40.0, "currentSpendPerHr": 3.58, "spendLimit": 80}}}).encode())
urllib.request.urlopen = graphql
def pod(i, status, cost=1.79):
    return {"id": f"p{i}", "name": f"pod-{i}", "status": status, "cost": cost, "env": {"K": CANARY}, "args": CANARY,
            "mounts": {"persistent": {"size": 50, "path": "/workspace"}}}
PODS = [pod(0, "RUNNING"), pod(1, "STARTING"), pod(2, "PROVISIONING", None), pod(3, "ERROR"), pod(4, "EXITED"), pod(5, "TERMINATED"),
        pod(6, None), pod(7, "MIGRATING")]
END = {"nextCursor": None, "hasNextPage": False}
def whole(request, timeout=None): return Resp(200, json.dumps({"pods": PODS, "pagination": END}).encode())
def empty(request, timeout=None): return Resp(200, json.dumps({"pods": [], "pagination": END}).encode())
def paged(request, timeout=None):
    q = urllib.parse.parse_qs(urllib.parse.urlsplit(request.full_url).query)
    at = int(q["cursor"][0]) if "cursor" in q else 0
    nxt = at + 3
    return Resp(200, json.dumps({"pods": PODS[at:nxt], "pagination": {"nextCursor": str(nxt) if nxt < len(PODS) else None, "hasNextPage": nxt < len(PODS)}}).encode())
def fault(kind):
    def rest(request, timeout=None):
        url = request.full_url
        if kind in ("401", "403", "413", "422", "429", "500"):
            raise urllib.error.HTTPError(url, int(kind), "x", None, io.BytesIO(json.dumps({"title": "T", "status": int(kind), "detail": CANARY}).encode()))
        if kind == "timeout": raise TimeoutError(CANARY)
        if kind == "cut": raise http.client.IncompleteRead(b"{", 10)
        if kind == "no pagination": return Resp(200, json.dumps({"pods": PODS}).encode())
        if kind == "next page without a cursor": return Resp(200, json.dumps({"pods": PODS, "pagination": {"nextCursor": None, "hasNextPage": True}}).encode())
        if kind == "bare v1 list": return Resp(200, json.dumps(PODS).encode())
        if kind == "second page 500":
            if "cursor" in url:
                raise urllib.error.HTTPError(url, 500, "x", None, io.BytesIO(b"{}"))
            return Resp(200, json.dumps({"pods": PODS[:3], "pagination": {"nextCursor": "3", "hasNextPage": True}}).encode())
        if kind == "cursor loop": return Resp(200, json.dumps({"pods": PODS[:1], "pagination": {"nextCursor": "same", "hasNextPage": True}}).encode())
        if kind == "endless pages":
            n = int(urllib.parse.parse_qs(urllib.parse.urlsplit(url).query).get("cursor", ["0"])[0]) + 1
            return Resp(200, json.dumps({"pods": PODS[:1], "pagination": {"nextCursor": str(n), "hasNextPage": True}}).encode())
        if kind == "204": return Resp(204, b"")
        if kind == "206 with a whole listing": return Resp(206, json.dumps({"pods": PODS, "pagination": END}).encode())
        raise AssertionError(kind)
    return rest
results, failures = [], []
def run(label, rest):
    host.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=rest), error=urllib.error, parse=urllib.parse)
    (KIT / "account-latest.json").unlink(missing_ok=True)
    sys.modules.pop("account", None)
    out = io.StringIO(); code = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            import account  # noqa: F401
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else "text:" + str(exc.code)[:40]
        except Exception as exc:
            code = "crash:" + type(exc).__name__
    saved = json.loads((KIT / "account-latest.json").read_text()) if (KIT / "account-latest.json").exists() else None
    text = out.getvalue()
    printed = json.loads(text[:text.rindex("}") + 1]) if "}" in text else None
    return {"exit": code, "saved_keys": sorted(saved) if saved else None, "pods_status": saved and saved["pods_status"],
            "saved_pods": None if not saved or saved["pods"] is None else [(r["name"], r["status"], r["costPerHr"], r["volumeInGb"]) for r in saved["pods"]],
            "row_keys": sorted(saved["pods"][0]) if saved and saved["pods"] else None,
            "balance_saved": bool(saved and saved["myself"] and saved["myself"]["clientBalance"] == 40.0),
            "printed_pods": printed and printed["pods"], "printed_running": printed and printed["running"],
            "leak": CANARY in text + json.dumps(saved) or "verifier-fake-key" in text + json.dumps(saved)}
def note(case, expect, got, kind="expected"):
    ok = all(got.get(k) == v for k, v in expect.items())
    results.append({"case": case, "kind": kind, "expect": expect, "got": got, "ok": ok})
    if kind == "expected" and not ok: failures.append(case)
    print(("PASS " if ok else "FAIL ") + case + " -> " + json.dumps(got, default=str)[:360])
KEYS = ["graphql_status", "myself", "pods", "pods_status", "utc"]
RUNNING = [["pod-0", 1.79], ["pod-1", 1.79], ["pod-2", None], ["pod-3", 1.79], ["pod-6", 1.79], ["pod-7", 1.79]]
for label, rest in (("a whole listing (one page)", whole), ("a whole listing (three pages)", paged)):
    note(label + ": exit 0, 8 pods, running = every status but EXITED and TERMINATED",
         {"exit": 0, "saved_keys": KEYS, "pods_status": 200, "printed_pods": 8, "printed_running": RUNNING, "leak": False,
          "row_keys": ["costPerHr", "name", "status", "volumeInGb"], "balance_saved": True}, run(label, rest))
note("a whole listing that is empty: exit 0, pods [] and 0", {"exit": 0, "pods_status": 200, "saved_pods": [], "printed_pods": 0,
                                                              "printed_running": [], "leak": False}, run("empty", empty))
for kind, want in (("401", 401), ("403", 403), ("413", 413), ("422", 422), ("429", 429), ("500", 500), ("timeout", 0), ("cut", 0),
                   ("no pagination", "incomplete"), ("next page without a cursor", "incomplete"), ("bare v1 list", "incomplete"),
                   ("second page 500", 500), ("cursor loop", "incomplete"), ("endless pages", "incomplete"), ("204", 204),
                   ("206 with a whole listing", 206)):
    got = run(kind, fault(kind))
    got["exit_is_text"] = isinstance(got["exit"], str) and got["exit"].startswith("text:cannot list pods")
    note(f"listing fault {kind}: pods null, pods_status {want!r}, non-zero exit, the balance still saved, no leak",
         {"exit_is_text": True, "saved_keys": KEYS, "pods_status": want, "saved_pods": None, "printed_pods": None,
          "printed_running": None, "balance_saved": True, "leak": False}, got)
(KIT / "account-latest.json").unlink(missing_ok=True)
OUT.write_text(json.dumps({"results": results, "failures": failures}, indent=1, default=str) + "\n")
print(json.dumps({"cases": len(results), "expected_failed": failures}))
sys.exit(1 if failures else 0)
