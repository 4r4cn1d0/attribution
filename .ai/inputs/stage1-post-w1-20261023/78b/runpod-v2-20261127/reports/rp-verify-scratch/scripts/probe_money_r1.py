"""Verifier's money probe, re-verification round 1 (my own fake; not the builder's).

    PY -B probe_money_r1.py KIT_COPY OUT.json

The fake keeps REST v2's listing rules as the lead's OpenAPI file states them: `limit` 1-1000 (422 outside), a cursor
is valid only with the parameters that issued it (422 otherwise), `pagination` on every reply. It sits behind
urllib.request.urlopen of host.py (REST) and budget.py (GraphQL). No network.

Every EXPECTED case is an exact decision at a boundary: with the pods counted as the rule says, a new pod of H hours
is allowed and one of H+1 hours is refused (exit 3). So a pod left out, or counted at a lower price, flips a case.
"""
import base64, datetime as dt, io, json, math, os, pathlib, shutil, sys, types, urllib.error, urllib.parse, urllib.request

KIT = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(KIT))
os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
import budget, host  # noqa: E402

HOST = "olmo2-7b-0-1"
(KIT / "plan.json").write_text(json.dumps({"hosts": {HOST: {"cap_hours": 8.5, "container_disk_gb": 60, "volume_gb": 50}}}))
V2 = "https://api.runpod.io/v2"
CANARY = "verifier-env-canary-r1-55aa"
results, failures = [], []


def pod(pid, status, cost=2.0, **more):
    p = {"id": pid, "name": f"n-{pid}", "status": status, "actions": [], "image": "i", "args": CANARY,
         "cmd": ["bash", "-c", CANARY], "disk": 60, "mounts": {"persistent": {"size": 50, "path": "/workspace"}},
         "ports": ["22/tcp"], "env": {"PUBLIC_KEY": CANARY}, "cloud": "SECURE", "ssh": {"proxy": None, "direct": None},
         "cost": cost, "runtime": None, "startedAt": None, "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1}}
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


def http_error(url, code):
    return urllib.error.HTTPError(url, code, "x", None, io.BytesIO(json.dumps(
        {"title": "t", "status": code, "detail": CANARY, "errors": [CANARY]}).encode()))


class Server:
    def __init__(self, pods, cap=1000, mode=None, balance=1000.0):
        self.pods, self.cap, self.mode, self.balance, self.calls = list(pods), cap, mode, balance, []

    def rest(self, request, timeout=None):
        url, method = request.full_url, request.get_method()
        assert url.startswith(V2 + "/"), url
        assert request.get_header("Authorization") == "Bearer verifier-fake-key"
        assert timeout == 60 and request.data is None
        parts = urllib.parse.urlsplit(url)
        q = urllib.parse.parse_qs(parts.query, keep_blank_values=True, strict_parsing=True)
        self.calls.append((method, parts.path, {k: v for k, v in q.items()}))
        assert (method, parts.path) == ("GET", "/v2/pods"), (method, parts.path)
        assert all(len(v) == 1 for v in q.values()), q                       # no parameter twice
        n = len(self.calls)
        if self.mode == "refuses-limit" and "limit" in q:
            raise http_error(url, 422)
        if self.mode == "413-over-10" and int(q.get("limit", ["1000"])[0]) > 10:
            raise http_error(url, 413)
        limit = q.get("limit", ["1000"])[0]
        if not limit.isdigit() or not 1 <= int(limit) <= 1000:
            raise http_error(url, 422)
        params = "&".join(f"{k}={q[k][0]}" for k in sorted(q) if k != "cursor")
        start = 0
        if "cursor" in q:
            try:
                issued, at = base64.urlsafe_b64decode(q["cursor"][0].encode()).decode().rsplit("|", 1)
            except Exception:
                raise http_error(url, 422)
            if issued != params:                                               # a cursor of other parameters
                raise http_error(url, 422)
            start = int(at)
        size = min(int(limit), self.cap)
        end = start + size
        more = end < len(self.pods)
        # opaque cursors with characters a query string must quote: + / = and padding
        cur = base64.urlsafe_b64encode(f"{params}|{end}".encode()).decode() if more else None
        body = {"pods": self.pods[start:end], "pagination": {"nextCursor": cur, "hasNextPage": more}}
        if self.mode == "second-page-429" and n == 2:
            raise http_error(url, 429)
        if self.mode == "last-page-500" and not more:
            raise http_error(url, 500)
        if self.mode == "second-page-cut" and n == 2:
            import http.client
            raise http.client.IncompleteRead(b"{", 400)
        if self.mode == "has-next-no-cursor" and more:
            body["pagination"]["nextCursor"] = None
        if self.mode == "has-next-null":
            body["pagination"]["hasNextPage"] = None
        if self.mode == "no-pagination":
            del body["pagination"]
        if self.mode == "one-item-not-object":
            body["pods"] = body["pods"] + ["RUNNING"]
        if self.mode == "pods-is-object":
            body["pods"] = {p["id"]: p for p in body["pods"]}
        if self.mode == "data-wrapper":
            body = {"data": body}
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


def clean():
    shutil.rmtree(KIT / "hosts", ignore_errors=True)
    (KIT / "budget-checks.jsonl").unlink(missing_ok=True)


def check(hours, price="1.0"):
    sys.argv = ["budget.py", "check", str(hours), price]
    try:
        code = budget.main()
    except SystemExit as exc:
        code = exc.code if isinstance(exc.code, int) else ("refused:" + str(exc.code))
    except Exception as exc:
        code = "crash:" + type(exc).__name__
    return code


def note(case, expect, got, kind="expected"):
    ok = expect == got
    results.append({"case": case, "kind": kind, "expect": expect, "got": got, "ok": ok})
    if kind == "expected" and not ok:
        failures.append(case)
    print(("PASS " if ok else ("FAIL " if kind == "expected" else "NOTE ")) + case + " -> " + json.dumps(got, default=str)[:260])


def boundary(committed):
    """With balance 1000, reserve 6 and a $1/h new pod: H hours allowed iff 1000 - committed - H >= 6."""
    last = math.floor(1000 - committed - budget.RESERVE_USD)
    return [check(last), check(last + 1)]


# ---- A. status x price: every pod that is not EXITED/TERMINATED is in the money, never at $0 ------------------------
STATUSES = ["PROVISIONING", "STARTING", "RUNNING", "ERROR", "MIGRATING", "QUEUED", "exited", "Exited", " EXITED", "EXITED ",
            "EXITED\n", "terminated", "", None, ..., 0, 1, True, False, ["EXITED"], {"status": "EXITED"}]
PRICES = [("2.0", 2.0, 2.0), ("0.01", 0.01, 0.01), ("9.99", 9.99, 9.99), ("25.0", 25.0, 25.0), ("int 3", 3, 3),
          ("null", None, 10.0), ("absent", ..., 10.0), ("0", 0, 10.0), ("0.0", 0.0, 10.0), ("-0.0", -0.0, 10.0),
          ("-5", -5, 10.0), ("-0.01", -0.01, 10.0), ("text '1.79'", "1.79", 10.0), ("true", True, 10.0),
          ("false", False, 10.0), ("list", [1.79], 10.0), ("object {perHr}", {"perHr": 1.79}, 10.0),
          ("NaN", float("nan"), 10.0), ("+inf", float("inf"), 10.0), ("-inf", float("-inf"), 10.0),
          ("int 10**400", 10 ** 400, 10.0)]
assert budget.RESERVE_USD == 6 and budget.CAP_FALLBACK_H == 15.0 and budget.MAX_PRICE == 10.0, "the constants moved"
bad = []
for s in STATUSES:
    for label, cost, want_price in PRICES:
        clean()
        Server([pod("free", s, cost), pod("old", "EXITED", cost), pod("gone", "TERMINATED", cost)]).install()
        proj = budget.projection()
        rows = [(r["name"], r["costPerHr"], r["hours_left_upper"], r["committed_usd"]) for r in proj["running"]]
        want_rows = [("n-free", want_price, 15.0, round(15.0 * want_price, 2))]
        decisions = boundary(15.0 * want_price) if 15.0 * want_price < 900 else None
        if rows != want_rows or (decisions is not None and decisions != [0, 3]):
            bad.append((repr(s) if s is not ... else "ABSENT", label, rows, decisions))
        assert CANARY not in json.dumps(proj)
note(f"A {len(STATUSES)} statuses x {len(PRICES)} prices: the pod is counted at 15 h x (its price, or $10 without one); "
     "EXITED and TERMINATED are not; the decision flips exactly there", [], bad)

# ---- A2. a pod with a recorded cap, without a price: the cap's hours at $10 ------------------------------------------
bad = []
for s in ("PROVISIONING", "STARTING", "RUNNING", "ERROR", "MIGRATING", None, ...):
    for label, cost, want_price in PRICES:
        clean()
        cap = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=4, seconds=30)).isoformat(timespec="seconds")
        (KIT / "hosts" / HOST).mkdir(parents=True)
        (KIT / "hosts" / HOST / "pod.json").write_text(json.dumps({"id": "capped", "name": "x", "cap_stop_utc": cap}))
        Server([pod("capped", s, cost)]).install()
        proj = budget.projection()
        (row,) = proj["running"]
        if not (row["costPerHr"] == want_price and 4.0 <= row["hours_left_upper"] <= 4.01
                and abs(row["committed_usd"] - row["hours_left_upper"] * want_price) <= 0.011 * max(1, want_price)):
            bad.append((repr(s) if s is not ... else "ABSENT", label, row))
note("A2 a pod WITH a recorded cap, 7 counted statuses (RUNNING too) x 21 prices: 4 h x (its price, or $10)", [], bad)

# ---- A3. a pod whose cap has passed counts at the fallback, at $10 without a price ----------------------------------
clean()
(KIT / "hosts" / HOST).mkdir(parents=True)
(KIT / "hosts" / HOST / "pod.json").write_text(json.dumps({"id": "late", "name": "x", "cap_stop_utc": "2026-11-01T00:00:00+00:00"}))
Server([pod("late", "ERROR", None)]).install()
note("A3 an ERROR pod past its cap, no price: 15 h x $10", [("n-late", 10.0, 15.0, 150.0)],
     [(r["name"], r["costPerHr"], r["hours_left_upper"], r["committed_usd"]) for r in budget.projection()["running"]])

# ---- B. every page, with limit=100 and includeClusterPods=true on each ----------------------------------------------
for total, cap in ((250, 1000), (100, 1000), (101, 1000), (1, 1000), (0, 1000), (4999, 1000), (5000, 1000), (37, 1), (50, 1), (300, 7)):
    clean()
    pods = [pod(f"p{i}", "EXITED", 9.0) for i in range(max(total - 1, 0))] + ([pod("last", "PROVISIONING", None)] if total else [])
    srv = Server(pods, cap=cap).install()
    proj = budget.projection()
    size = min(100, cap)
    want_pages = max(1, math.ceil(total / size))
    cursors = [c[2].get("cursor", [None])[0] for c in srv.calls]
    got = {"running": [(r["name"], r["committed_usd"]) for r in proj["running"]], "pages": len(srv.calls),
           "params_on_every_page": all(c[2].get("includeClusterPods") == ["true"] and c[2].get("limit") == ["100"]
                                       and set(c[2]) <= {"includeClusterPods", "limit", "cursor"} for c in srv.calls),
           "cursors_distinct": len(set(cursors)) == len(cursors), "first_without_cursor": cursors[0] is None}
    note(f"B {total} pods, server page cap {cap}: every page read; the PROVISIONING pod without a price at the very end is counted at $150",
         {"running": [("n-last", 150.0)] if total else [], "pages": want_pages, "params_on_every_page": True,
          "cursors_distinct": True, "first_without_cursor": True}, got)
for total, cap, want in ((5001, 1000, "refused:cannot list pods (200)"), (51, 1, "refused:cannot list pods (200)")):
    clean()
    srv = Server([pod(f"p{i}", "EXITED") for i in range(total - 1)] + [pod("last", "RUNNING")], cap=cap).install()
    note(f"B {total} pods, page cap {cap}: more than 50 pages refuses (never a shorter list)", [want, 50, False],
         [check(1), len(srv.calls), (KIT / "budget-checks.jsonl").exists()])

# ---- C. a listing that is not whole: refuse, never exit 0, never exit 3, no log line --------------------------------
for mode, want in (("second-page-429", "refused:cannot list pods (429)"), ("last-page-500", "refused:cannot list pods (500)"),
                   ("second-page-cut", "refused:cannot list pods (0)"), ("has-next-no-cursor", "refused:cannot list pods (200)"),
                   ("has-next-null", "refused:cannot list pods (200)"), ("no-pagination", "refused:cannot list pods (200)"),
                   ("one-item-not-object", "refused:cannot list pods (200)"), ("pods-is-object", "refused:cannot list pods (200)"),
                   ("data-wrapper", "refused:cannot list pods (200)"), ("refuses-limit", "refused:cannot list pods (422)"),
                   ("413-over-10", "refused:cannot list pods (413)")):
    clean()
    srv = Server([pod(f"p{i}", "EXITED") for i in range(150)] + [pod("c", "RUNNING", 2.0)], mode=mode).install()
    note(f"C listing fault {mode}: refused, no budget-checks.jsonl line", [want, False], [check(1), (KIT / "budget-checks.jsonl").exists()])

# ---- D. the rows and the log line hold the counted price, and no env text -------------------------------------------
clean()
Server([pod("a", "PROVISIONING", None), pod("b", "STARTING", ...), pod("c", "RUNNING", 1.79), pod("d", "ERROR", 0),
        pod("e", "EXITED", None)]).install()
code = check(1)
line = json.loads((KIT / "budget-checks.jsonl").read_text().splitlines()[-1])
note("D mixed pods: the log line's rows", [["n-a", 10.0, 150.0], ["n-b", 10.0, 150.0], ["n-c", 1.79, 26.85], ["n-d", 10.0, 150.0]],
     [[r["name"], r["costPerHr"], r["committed_usd"]] for r in line["running"]])
note("D mixed pods: committed 476.85, the row keys, no env text",
     [476.85, ["committed_usd", "costPerHr", "hours_left_upper", "name"], False],
     [line["committed_upper_usd"], sorted(line["running"][0]), CANARY in (KIT / "budget-checks.jsonl").read_text()])

# ---- E. observations (not pass/fail) --------------------------------------------------------------------------------
for label, cost in (("1e-9 (a positive number that is no real price)", 1e-9), ("1e308", 1e308)):
    clean()
    Server([pod("s", "PROVISIONING", cost)]).install()
    try:
        proj = budget.projection()
        got = {"row": [(r["costPerHr"], r["committed_usd"]) for r in proj["running"]], "check_1h": check(1)}
    except Exception as exc:
        got = "crash:" + type(exc).__name__
    note(f"E a PROVISIONING pod with cost {label}", None, got, kind="observe")

clean()
(KIT / "plan.json").unlink()
OUT.write_text(json.dumps({"results": results, "failures": failures}, indent=1, default=str) + "\n")
print(json.dumps({"cases": len(results), "expected_failed": failures}))
sys.exit(1 if failures else 0)
