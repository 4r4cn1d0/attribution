"""Verifier's own money probe (not the builder's fake): the 7-8B kit's budget guard against a REST v2 fake.

    PY -B probe_money.py KIT_COPY OUT.json

KIT_COPY is a copy of runkit/stage1-78b at .../tmp/family-probe-s78-olmo2-7b-0 (a working-copy name). The fake sits
behind urllib.request.urlopen of host.py (REST v2) and budget.py (GraphQL): every URL, method and header is checked.
No network. Prints one line per case and writes OUT.json; exit 0 only when every EXPECTED case holds. Cases marked
"observe" record what the code does (they are findings material, not pass/fail).
"""
import base64, datetime as dt, io, json, math, pathlib, runpy, sys, types, urllib.error, urllib.parse, urllib.request

KIT = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(KIT))
import os
os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
import budget, host  # noqa: E402

HOST = "olmo2-7b-0-1"
(KIT / "plan.json").write_text(json.dumps({"hosts": {HOST: {"cap_hours": 8.5, "container_disk_gb": 60, "volume_gb": 50}}}))
V2 = "https://api.runpod.io/v2"
CANARY = "verifier-env-canary-zz91"
results, failures = [], []


def pod(pid, status, cost=2.0, name=None, **more):
    p = {"id": pid, "name": name or f"n-{pid}", "status": status, "actions": [], "image": "i", "args": CANARY,
         "cmd": ["bash", "-c", CANARY], "disk": 60, "mounts": {"persistent": {"size": 50, "path": "/workspace"}},
         "ports": ["22/tcp"], "env": {"PUBLIC_KEY": CANARY}, "registry": None, "cloud": "SECURE", "dataCenterId": "X",
         "cudaVersion": None, "ssh": {"proxy": None, "direct": None}, "template": None, "cost": cost, "locked": False,
         "runtime": None, "createdAt": "2026-11-27T00:00:00Z", "startedAt": None, "globalNetworking": {"enabled": False},
         "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1, "vcpuCount": 16, "memory": 117}}
    if status is ...:
        del p["status"]
    if cost is ...:
        del p["cost"]
    p.update(more)
    return p


class Resp:
    def __init__(self, status, data):
        self.status, self._d = status, data
    def read(self):
        return self._d
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False


class Server:
    """Cursor pagination, newest first; opaque base64 cursors; ``mode`` breaks the listing in one way."""
    def __init__(self, pods, page=1000, mode=None, balance=1000.0):
        self.pods, self.page, self.mode, self.balance, self.calls = list(pods), page, mode, balance, []

    def rest(self, request, timeout=None):
        url, method = request.full_url, request.get_method()
        assert url.startswith(V2 + "/"), url
        assert request.get_header("Authorization") == "Bearer verifier-fake-key", "no bearer key"
        assert timeout == 60
        parts = urllib.parse.urlsplit(url)
        q = urllib.parse.parse_qs(parts.query, keep_blank_values=True)
        self.calls.append((method, parts.path, dict(q)))
        assert (method, parts.path) == ("GET", "/v2/pods"), (method, parts.path)
        start = 0
        if "cursor" in q:
            start = int(base64.urlsafe_b64decode(q["cursor"][0] + "==").decode().split("=")[1])
        n = len(self.calls)
        if self.mode == "ignores-cursor":
            start = 0
        end = start + self.page
        more = end < len(self.pods)
        cur = base64.urlsafe_b64encode(f"createdAt={end}".encode()).decode().rstrip("=") if more else None
        body = {"pods": self.pods[start:end], "pagination": {"nextCursor": cur, "hasNextPage": more}}
        if self.mode == "second-page-429" and n == 2:
            raise urllib.error.HTTPError(url, 429, "x", None, io.BytesIO(json.dumps({"title": "Too Many", "status": 429, "detail": CANARY}).encode()))
        if self.mode == "second-page-truncated-json" and n == 2:
            return Resp(200, json.dumps(body).encode()[:-7])
        if self.mode == "second-page-timeout" and n == 2:
            raise TimeoutError("timed out " + CANARY)
        if self.mode == "has-next-no-cursor" and more:
            body["pagination"]["nextCursor"] = None
        if self.mode == "has-next-as-string":
            body["pagination"]["hasNextPage"] = "false"
        if self.mode == "has-next-as-int":
            body["pagination"]["hasNextPage"] = 0
        if self.mode == "no-pagination":
            del body["pagination"]
        if self.mode == "pods-null":
            body["pods"] = None
        if self.mode == "v1-bare-list":
            return Resp(200, json.dumps(self.pods).encode())
        if self.mode == "empty-body":
            return Resp(200, b"")
        if self.mode == "204":
            return Resp(204, b"")
        if self.mode == "second-page-dup" and n == 2:
            body["pods"] = self.pods[0:self.page]          # the first page's pods again, then the list goes on
        return Resp(200, json.dumps(body).encode())

    def graphql(self, request, timeout=None):
        assert request.full_url == "https://api.runpod.io/graphql" and request.get_method() == "POST"
        assert json.loads(request.data) == {"query": "query { myself { clientBalance currentSpendPerHr } }"}
        return Resp(200, json.dumps({"data": {"myself": {"clientBalance": self.balance, "currentSpendPerHr": 0.0}}}).encode())

    def install(self):
        host.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=self.rest),
                                            error=urllib.error, parse=urllib.parse)
        budget.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=self.graphql),
                                              error=urllib.error)
        return self


def clean_hosts():
    import shutil
    shutil.rmtree(KIT / "hosts", ignore_errors=True)
    (KIT / "budget-checks.jsonl").unlink(missing_ok=True)


def check(hours="1", price="1.85"):
    """budget.py check as launch.py reads it: the exit status of the process."""
    sys.argv = ["budget.py", "check", hours, price]
    try:
        code = budget.main()
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else ("refused:" + str(exc.code))
    except Exception as exc:                                   # a crash: the process would exit 1 with a traceback
        code = "crash:" + type(exc).__name__
    return code


def note(case, expect, got, ok=None, kind="expected"):
    ok = (expect == got) if ok is None else ok
    results.append({"case": case, "kind": kind, "expect": expect, "got": got, "ok": ok})
    if kind == "expected" and not ok:
        failures.append(case)
    print(("PASS " if ok else ("FAIL " if kind == "expected" else "NOTE ")) + case + " -> " + json.dumps(got, default=str))


# ---- A. every status, at the cap and at the fallback cap ------------------------------------------------------------
STATUSES = ["PROVISIONING", "STARTING", "RUNNING", "ERROR", "PAUSED", "STOPPING", "exited", " EXITED", "EXITED ", "Exited",
            "TERMINATING", "", None, ..., 0, 1, True, False, ["EXITED"], {"s": "EXITED"}, "EXITED\n", "QUEUED", "UNKNOWN"]
for s in STATUSES:
    clean_hosts()
    cap = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=4)).isoformat(timespec="seconds")
    (KIT / "hosts" / HOST).mkdir(parents=True)
    (KIT / "hosts" / HOST / "pod.json").write_text(json.dumps({"id": "capped", "name": "x", "cap_stop_utc": cap}))
    srv = Server([pod("capped", s, 2.0), pod("free", s, 3.0), pod("old", "EXITED", 9.0), pod("gone", "TERMINATED", 9.0)]).install()
    proj = budget.projection()
    rows = {r["name"]: r for r in proj["running"]}
    ok = (set(rows) == {"n-capped", "n-free"} and 7.9 < rows["n-capped"]["committed_usd"] <= 8.0
          and rows["n-free"]["committed_usd"] == 45.0 and proj["committed_upper_usd"] == round(rows["n-capped"]["committed_usd"] + 45.0, 2))
    label = "ABSENT" if s is ... else repr(s)
    note(f"A status {label}: both pods counted, capped at 4 h x $2, uncapped at 15 h x $3; EXITED/TERMINATED not", True, ok)
    # the decision: balance 1000 - (8 + 45) = 947; a new pod of 500 h x $1.85 = 925 leaves 22 >= 6 -> allowed;
    # 510 h x 1.85 = 943.5 leaves 3.5 < 6 -> refused (3). Without the count, both would be allowed.
    note(f"A status {label}: check refuses (3) only because the pods are counted", [0, 3], [check("500"), check("510")])
    assert CANARY not in json.dumps(proj) and CANARY not in (KIT / "budget-checks.jsonl").read_text()
for s in ("EXITED", "TERMINATED"):
    clean_hosts()
    srv = Server([pod("a", s, 2.0), pod("b", s, 3.0)]).install()
    proj = budget.projection()
    note(f"A status {s!r}: not counted", [], proj["running"])

# ---- B. every page -------------------------------------------------------------------------------------------------
for total, page in ((2501, 1000), (7, 1), (1000, 1000), (1001, 1000), (49, 1), (50, 1)):
    clean_hosts()
    pods = [pod(f"p{i}", "EXITED", 9.0) for i in range(total - 1)] + [pod("last", "STARTING", 2.0)]
    srv = Server(pods, page=page).install()
    proj = budget.projection()
    pages = len(srv.calls)
    cursors = [c[2].get("cursor", [None])[0] for c in srv.calls]
    ok = [r["name"] for r in proj["running"]] == ["n-last"] and proj["committed_upper_usd"] == 30.0 \
        and pages == math.ceil(total / page) and len(set(cursors)) == pages \
        and all(c[2].get("includeClusterPods") == ["true"] for c in srv.calls)
    note(f"B {total} pods at {page} a page: {pages} pages read, the STARTING pod on the last page is counted at 15 h", True, ok)
clean_hosts()
srv = Server([pod(f"p{i}", "EXITED") for i in range(50)] + [pod("last", "RUNNING")], page=1).install()
note("B 51 pages of one pod: the listing refuses at the page limit (never a shorter list)", "refused:cannot list pods (200)", check())

# ---- C. a listing that is not whole ---------------------------------------------------------------------------------
for mode, want in (("ignores-cursor", "refused:cannot list pods (200)"), ("second-page-429", "refused:cannot list pods (429)"),
                   ("second-page-truncated-json", "refused:cannot list pods (0)"), ("second-page-timeout", "refused:cannot list pods (0)"),
                   ("has-next-no-cursor", "refused:cannot list pods (200)"), ("has-next-as-string", "refused:cannot list pods (200)"),
                   ("has-next-as-int", "refused:cannot list pods (200)"), ("no-pagination", "refused:cannot list pods (200)"),
                   ("pods-null", "refused:cannot list pods (200)"), ("v1-bare-list", "refused:cannot list pods (200)"),
                   ("empty-body", "refused:cannot list pods (200)"), ("204", "refused:cannot list pods (204)")):
    clean_hosts()
    srv = Server([pod("a", "EXITED"), pod("b", "EXITED"), pod("c", "RUNNING", 2.0)], page=2, mode=mode).install()
    got = check()
    note(f"C listing fault {mode}: the guard exits non-zero and not 3, and logs no check", want, got)
    note(f"C listing fault {mode}: no budget-checks.jsonl line", False, (KIT / "budget-checks.jsonl").exists())
clean_hosts()
srv = Server([pod("a", "RUNNING", 2.0), pod("b", "EXITED"), pod("c", "STARTING", 1.0), pod("d", "EXITED")], page=2, mode="second-page-dup").install()
proj = budget.projection()
note("C a pod listed on two pages is counted twice (conservative), observe", None,
     [(r["name"], r["committed_usd"]) for r in proj["running"]], kind="observe")

# ---- D. the price of a counted pod ----------------------------------------------------------------------------------
for label, cost in (("None", None), ("0", 0), ("ABSENT", ...), ("0.0", 0.0), ("string '1.79'", "1.79"), ("-5", -5.0),
                    ("NaN", float("nan")), ("True", True), ("list", [1.79]), ("1e400 (inf)", float("inf"))):
    clean_hosts()
    srv = Server([pod("s", "PROVISIONING", cost)]).install()
    try:
        proj = budget.projection()
        got = {"running": [(r["name"], r["costPerHr"], r["committed_usd"]) for r in proj["running"]],
               "committed": proj["committed_upper_usd"], "check_500h": check("500"), "check_539h": check("539")}
    except Exception as exc:
        got = "crash:" + type(exc).__name__
    note(f"D a PROVISIONING pod with cost {label}", None, got, kind="observe")

# ---- E. the script itself (as launch.py runs it), a failed listing -------------------------------------------------
clean_hosts()
srv = Server([pod("a", "STARTING", 2.0)], mode="second-page-429").install()
srv.mode = None
real_urlopen = urllib.request.urlopen
urllib.request.urlopen = srv.graphql          # the script's own budget module reads urllib.request.urlopen
try:
    for mode, want in ((None, 0), ("no-pagination", "str")):
        srv.mode = mode
        sys.argv = [str(KIT / "budget.py"), "check", "1", "1.85"]
        try:
            runpy.run_path(str(KIT / "budget.py"), run_name="__main__")
            got = "no exit"
        except SystemExit as exc:
            got = exc.code if isinstance(exc.code, int) else "str"
        note(f"E budget.py as a script, listing mode {mode}: exit", want, got)
finally:
    urllib.request.urlopen = real_urlopen
clean_hosts()
(KIT / "plan.json").unlink()
OUT.write_text(json.dumps({"results": results, "failures": failures}, indent=1, default=str) + "\n")
print(json.dumps({"cases": len(results), "expected_failed": failures}))
sys.exit(1 if failures else 0)
