"""Verifier's transport probe, re-verification round 1: the fix round's new code over a REAL HTTP exchange on 127.0.0.1.

    PY -B probe_transport_r1.py KIT_COPY OUT.json

host.REST points at a server in this process; the kit's real api() and the real urllib do the exchange. The server
keeps v2's listing rules (limit 1-1000, a cursor only with the parameters that issued it) and can break a reply in the
ways http.client reports them: a body shorter than its Content-Length, a chunked body cut in a chunk, a status line
that is no HTTP, a connection closed without a reply. A canary is in every reply's env, args, cmd and every error text.
"""
import base64, contextlib, http.server, io, json, os, pathlib, shutil, sys, threading, types, urllib.parse

KIT, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(KIT))
os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
for name in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(name, None)
os.environ["no_proxy"] = "*"
import host  # noqa: E402

HOST, CANARY = "olmo2-7b-0-1", "verifier-canary-r1-c41d"
NAME = host.rules.POD_NAME_PREFIX + HOST
results, failures, received = [], [], []
route = {"fn": None}


def pod(status="RUNNING", pid="pod1", cost=1.79, name=NAME, **more):
    p = {"id": pid, "name": name, "status": status, "cost": cost, "env": {"PUBLIC_KEY": CANARY, "POD_TIMER_B64_00": CANARY},
         "args": CANARY, "cmd": ["bash", "-c", CANARY], "disk": 60, "mounts": {"persistent": {"size": 50, "path": "/workspace"}},
         "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1, "vcpuCount": 16, "memory": 117}, "runtime": None,
         "ssh": {"proxy": None, "direct": None}, "startedAt": None, "actions": []}
    p.update(more)
    return p


def error(code):
    return {"title": "t " + CANARY, "status": code, "detail": "d " + CANARY, "errors": ["$.env: " + CANARY], "code": CANARY}


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def serve(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        body = json.loads(raw) if raw else None
        received.append((self.command, self.path, body, self.headers.get("Authorization")))
        reply = route["fn"](self.command, self.path, body)
        self.close_connection = True
        if reply[0] == "raw":                                 # bytes straight to the socket, then close
            self.wfile.write(reply[1])
            self.wfile.flush()
            return
        status, payload = reply[0], reply[1]
        data = payload if isinstance(payload, bytes) else (b"" if payload is None else json.dumps(payload).encode())
        self.send_response(status)
        self.send_header("Content-Type", "application/json" if status < 400 else "application/problem+json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_DELETE = do_PATCH = do_PUT = serve


def cut(kind, status=200, payload=None):
    """A reply broken in one way (the bytes the socket gets)."""
    data = json.dumps(payload if payload is not None else pod("EXITED")).encode()
    head = f"HTTP/1.1 {status} X\r\nContent-Type: application/json\r\nConnection: close\r\n".encode()
    if kind == "short-content-length":
        return "raw", head + f"Content-Length: {len(data) + 500}\r\n\r\n".encode() + data
    if kind == "half-content-length":
        return "raw", head + f"Content-Length: {len(data)}\r\n\r\n".encode() + data[:len(data) // 2]
    if kind == "chunk-cut":
        return "raw", head + b"Transfer-Encoding: chunked\r\n\r\n" + f"{len(data):x}\r\n".encode() + data[:len(data) // 2]
    if kind == "chunk-size-not-hex":
        return "raw", head + b"Transfer-Encoding: chunked\r\n\r\nZZZ\r\n" + data
    if kind == "status-line-not-http":
        return "raw", b"<html>gateway</html>\r\n\r\n"
    if kind == "closed-without-a-reply":
        return "raw", b""
    if kind == "headers-cut":
        return "raw", b"HTTP/1.1 200 OK\r\nContent-Type: appl"
    raise ValueError(kind)


CUTS = ("short-content-length", "half-content-length", "chunk-cut", "chunk-size-not-hex", "status-line-not-http",
        "closed-without-a-reply", "headers-cut")
server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
host.REST = f"http://127.0.0.1:{server.server_address[1]}/v2"
slept = []
host.SLEEP = slept.append


def reset(pod_json=True):
    shutil.rmtree(KIT / "hosts", ignore_errors=True)
    received.clear(); slept.clear()
    (KIT / "plan.json").write_text(json.dumps({"hosts": {HOST: {"cap_hours": 8.5, "container_disk_gb": 60, "volume_gb": 50}}}))
    (KIT / "hosts" / HOST).mkdir(parents=True)
    if pod_json:
        (KIT / "hosts" / HOST / "pod.json").write_text(json.dumps({"id": "pod1", "name": NAME, "created_utc": "2026-11-27T00:00:00+00:00",
                                                                    "cap_stop_utc": "2026-11-27T08:30:00+00:00"}))


def run(*args):
    out = io.StringIO()
    sys.argv = ["host.py", *args]
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = host.main()
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 1
            out.write(str(exc.code))
        except Exception as exc:
            code = "crash:" + type(exc).__name__
            out.write(repr(exc))
    return code, out.getvalue()


def canary_anywhere(printed=""):
    held = [str(p.relative_to(KIT)) for p in (KIT / "hosts").rglob("*") if p.is_file() and CANARY.encode() in p.read_bytes()
            and p.name != "timer-settings.json"]
    return held + (["<printed>"] if CANARY in printed or "verifier-fake-key" in printed else [])


def note(case, expect, got, kind="expected"):
    ok = expect == got
    results.append({"case": case, "kind": kind, "expect": expect, "got": got, "ok": ok})
    if kind == "expected" and not ok:
        failures.append(case)
    print(("PASS " if ok else ("FAIL " if kind == "expected" else "NOTE ")) + case + " -> " + json.dumps(got, default=str)[:330])


# ---- 1. the listing over HTTP: both parameters on every page, the cursor quoted and given back verbatim -------------
class Listing:
    """v2's rule: limit 1-1000; a cursor is valid only with the parameters that issued it. The cursors hold characters
    a query string must quote, and one holds a parameter of its own (an injection would change the query)."""
    TAILS = ["+/=", "&limit=1&includeClusterPods=false", " %25#?", "é~\"'", "==", "a b+c"]

    def __init__(self, pods, cap=1000):
        self.pods, self.cap, self.issued = pods, cap, {}

    def __call__(self, method, path, body):
        parts = urllib.parse.urlsplit(path)
        if method != "GET" or parts.path != "/v2/pods":
            return 599, {"unexpected": [method, path]}
        q = urllib.parse.parse_qs(parts.query, keep_blank_values=True, strict_parsing=True)
        if any(len(v) != 1 for v in q.values()) or set(q) - {"includeClusterPods", "limit", "cursor"}:
            return 422, error(422)
        limit = q.get("limit", ["1000"])[0]
        if not limit.isdigit() or not 1 <= int(limit) <= 1000:
            return 422, error(422)
        params = (q.get("includeClusterPods", ["false"])[0], limit)
        start = 0
        if "cursor" in q:
            if self.issued.get(q["cursor"][0], (None,))[0] != params:
                return 422, error(422)
            start = self.issued[q["cursor"][0]][1]
        visible = [p for p in self.pods if params[0] == "true" or not p.get("cluster")]
        end = start + min(int(limit), self.cap)
        more = end < len(visible)
        cur = None
        if more:
            cur = base64.b64encode(f"{end}".encode()).decode() + self.TAILS[len(self.issued) % len(self.TAILS)] + str(end)
            self.issued[cur] = (params, end)
        return 200, {"pods": visible[start:end], "pagination": {"nextCursor": cur, "hasNextPage": more}}


for total, cap in ((250, 1000), (9, 2), (100, 1000), (0, 1000)):
    reset()
    pods = [pod("EXITED", f"e{i}", name=f"other-{i}") for i in range(max(total - 2, 0))]
    if total:
        pods += [pod("RUNNING", "cl", name="cluster-member", cluster={"id": "c1"}), pod("STARTING", "last", name="last-one")]
    listing = Listing(pods, cap)
    route["fn"] = listing
    records = host.list_pods()
    queries = [r[1] for r in received]
    want_pages = max(1, -(-total // min(100, cap)))
    note(f"list: {total} pods, server page cap {cap}: every record, {want_pages} pages, the cluster pod and the last pod are there",
         {"n": total, "pages": want_pages, "ids_in_order": True, "keys": True, "prefix": True, "auth": True},
         {"n": len(records), "pages": len(queries), "ids_in_order": [r["id"] for r in records] == [p["id"] for p in pods],
          "keys": all(tuple(r) == host.SAFE for r in records),
          "prefix": all(q.startswith("/v2/pods?includeClusterPods=true&limit=100") for q in queries),
          "auth": all(r[3] == "Bearer verifier-fake-key" for r in received)})
    note(f"list: {total} pods, cap {cap}: each cursor came back verbatim (quoted in the query, no parameter added)", True,
         all(urllib.parse.parse_qs(urllib.parse.urlsplit(q).query, keep_blank_values=True)["cursor"][0] in listing.issued
             for q in queries[1:]) and len(listing.issued) == len(queries) - 1)
    note(f"list: {total} pods, cap {cap}: no env text in a record", False, CANARY in json.dumps(records))

# ---- 2. a broken reply is "no reply" (status 0): list, get, stop --------------------------------------------------
for kind in CUTS:
    reset()
    route["fn"] = lambda m, p, b, kind=kind: cut(kind, 200, {"pods": [pod("RUNNING")], "pagination": {"nextCursor": None, "hasNextPage": False}})
    try:
        got = host.list_pods()
    except SystemExit as exc:
        got = str(exc.code)
    except Exception as exc:
        got = "crash:" + type(exc).__name__
    code0 = "200" if kind == "headers-cut" else "0"      # http.client: cut headers are "200, empty body"
    note(f"list: reply {kind}: refuses", f"cannot list pods ({code0})", got)

    reset()
    route["fn"] = lambda m, p, b, kind=kind: cut(kind, 200, pod("EXITED"))
    c, printed = run("get", HOST)
    note(f"get: reply {kind}: refuses ({code0}), no pod-latest.json, no env text",
         {"exit": 1, "text": True, "latest": False, "canary": []},
         {"exit": c, "text": f"pod read failed ({code0})" in printed, "latest": (KIT / "hosts" / HOST / "pod-latest.json").exists(),
          "canary": canary_anywhere(printed)})

    # stop: the action's reply and the first two reads are broken; then the pod reads EXITED
    reset()
    state = {"actions": 0, "reads": 0}

    def fn(m, p, b, kind=kind, state=state):
        if m == "POST" and p == "/v2/pods/pod1/action" and b == {"action": "stop"}:
            state["actions"] += 1
            return cut(kind, 200, pod("RUNNING")) if state["actions"] <= 2 else (200, pod("RUNNING"))
        if m == "GET" and p == "/v2/pods/pod1":
            state["reads"] += 1
            return cut(kind, 200, pod("EXITED")) if state["reads"] <= 2 else (200, pod("EXITED"))
        return 599, None
    route["fn"] = fn
    c, printed = run("stop", HOST)
    lines = (KIT / "hosts" / HOST / "stops.jsonl").read_text().splitlines() if (KIT / "hosts" / HOST / "stops.jsonl").exists() else []
    line = json.loads(lines[-1]) if lines else {}
    note(f"stop: reply {kind} twice on the action and twice on the read: the tries go on, confirmed by the third read",
         {"exit": 0, "actions": 1 if kind == "headers-cut" else 3, "reads": 3, "confirmed": True, "status": 200,
          "attempts": 1 if kind == "headers-cut" else 3, "sleeps": [10, 10] if kind == "headers-cut" else [5, 10, 10, 10],
          "canary": [], "only_stop": True},
         {"exit": c, "actions": state["actions"], "reads": state["reads"], "confirmed": line.get("confirmed"), "status": line.get("status"),
          "attempts": line.get("attempts"), "sleeps": list(slept), "canary": canary_anywhere(printed),
          "only_stop": all(r[0] in ("GET", "POST") and (r[0] == "GET" or r[2] == {"action": "stop"}) for r in received)})

    # stop: a broken reply to EVERY read, although the pod is EXITED: never confirmed
    reset()
    route["fn"] = lambda m, p, b, kind=kind: (200, pod("RUNNING")) if m == "POST" else cut(kind, 200, pod("EXITED"))
    c, printed = run("stop", HOST)
    line = json.loads((KIT / "hosts" / HOST / "stops.jsonl").read_text().splitlines()[-1])
    note(f"stop: every read {kind} (the cut body says EXITED): not confirmed after 12 reads, exit 1",
         {"exit": 1, "confirmed": False, "seen": None, "reads": 12},
         {"exit": c, "confirmed": line["confirmed"], "seen": line["desiredStatus"], "reads": len([r for r in received if r[0] == "GET"])})

# ---- 3. an HTTP error whose body is broken: the code, no field name, no text ----------------------------------------
for kind in ("short-content-length", "half-content-length", "chunk-cut", "chunk-size-not-hex"):
    reset()
    route["fn"] = lambda m, p, b, kind=kind: cut(kind, 500, error(500))
    status, body = host.api("GET", "/pods/pod1")
    note(f"api: a 500 whose body is {kind}: (500, no field names)", [500, {"error": {"fields": []}}, True],
         [status, dict(body), isinstance(body, host.Failure)])

# ---- 4. create over HTTP: a 201 whose reply is broken ---------------------------------------------------------------
(KIT / "ssh").mkdir(exist_ok=True)
(KIT / "ssh" / "key.pub").write_text("ssh-ed25519 AAAA-verifier-synthetic-" + CANARY + "\n")


def timer_settings(args, **kwargs):
    pathlib.Path(args[args.index("--out") + 1]).write_text(json.dumps({
        "env": {"POD_TIMER_B64_00": "request-" + CANARY, "POD_TIMER_DIR": "dir-" + CANARY},
        "docker_start_cmd": ["bash", "-c", "true"], "cap_stop_utc": "2026-11-28T00:00:00+00:00"}))
    return types.SimpleNamespace(returncode=0)


host.subprocess = types.SimpleNamespace(run=timer_settings, DEVNULL=-3)
EMPTY = {"pods": [], "pagination": {"nextCursor": None, "hasNextPage": False}}
ONE = {"pods": [pod("PROVISIONING", "made1")], "pagination": {"nextCursor": None, "hasNextPage": False}}


def create_case(label, create_reply, listings, want, kind="expected"):
    reset(pod_json=False)
    listed = list(listings)

    def fn(method, path, body):
        if method == "POST" and path == "/v2/pods":
            return create_reply
        if method == "GET" and path.startswith("/v2/pods?"):
            reply = listed.pop(0) if len(listed) > 1 else listed[0]
            return reply if isinstance(reply, tuple) else (200, reply)
        if method == "POST" and path.endswith("/action"):
            return 200, pod("RUNNING", "made1")
        if method == "GET":
            return 200, pod("EXITED", "made1")
        return 599, None
    route["fn"] = fn
    code, printed = run("create", HOST)
    folder = KIT / "hosts" / HOST
    result = json.loads((folder / "create-result.json").read_text()) if (folder / "create-result.json").exists() else None
    orphans = [json.loads(x) for x in (folder / "orphans.jsonl").read_text().splitlines()] if (folder / "orphans.jsonl").exists() else []
    got = {"exit": code, "pod_json": (folder / "pod.json").exists(), "result": None if result is None else [result["status"], result["pod"]],
           "creates": len([r for r in received if r[0] == "POST" and r[1] == "/v2/pods"]),
           "looks": len([r for r in received if r[0] == "GET" and r[1].startswith("/v2/pods?")]),
           "stops": [(r[1], r[2]) for r in received if r[0] == "POST" and r[1].endswith("/action")],
           "orphans": [(o["id"], o["stop"]["confirmed"]) for o in orphans], "deletes": len([r for r in received if r[0] == "DELETE"]),
           "attempt": (folder / "attempt.txt").read_text().strip() if (folder / "attempt.txt").exists() else None,
           "canary": canary_anywhere(printed)}
    ok = all(got[k] == v for k, v in want.items())
    results.append({"case": "create: " + label, "kind": kind, "expect": want, "got": got, "ok": ok})
    if kind == "expected" and not ok:
        failures.append("create: " + label)
    print(("PASS " if ok else ("FAIL " if kind == "expected" else "NOTE ")) + "create: " + label + " -> " + json.dumps(got, default=str)[:520])
    return got, printed


for kind in CUTS:
    name = {"status-line-not-http": "BadStatusLine", "closed-without-a-reply": "RemoteDisconnected",
            "chunk-size-not-hex": None, "headers-cut": None}.get(kind, "IncompleteRead")
    got, printed = create_case(f"the 201 reply is {kind}; the pod is in the listing: found on the first look and stopped as an orphan",
                               cut(kind, 201, pod("PROVISIONING", "made1")), [EMPTY, ONE],
                               {"exit": 1, "pod_json": False, "creates": 1, "looks": 2, "stops": [("/v2/pods/made1/action", {"action": "stop"})],
                                "orphans": [("made1", True)], "deletes": 0, "attempt": "-r2", "canary": []})
    if name:
        note(f"create: reply {kind}: create-result.json is status 0 with the error's class name only", [0, {"error": name}], got["result"])
    else:
        note(f"create: reply {kind}: create-result.json status and error (observe)", None, got["result"], "observe")
create_case("the 201 reply is cut and the pod never shows in three looks: refused (0), no pod.json; the intent stays for the budget",
            cut("short-content-length", 201, pod("PROVISIONING", "made1")), [EMPTY],
            {"exit": 1, "pod_json": False, "creates": 1, "looks": 4, "stops": [], "orphans": [], "deletes": 0, "canary": []})
note("create: after that, create-intent.json is still there (the budget counts it as a pending intent)", True,
     (KIT / "hosts" / HOST / "create-intent.json").exists())
create_case("the 201 reply is cut and the listing fails on the look (500): refused, no stop (observe: the next create's reconcile finds it)",
            cut("short-content-length", 201, pod("PROVISIONING", "made1")), [EMPTY, (500, error(500))],
            {"exit": 1, "pod_json": False, "creates": 1, "stops": [], "deletes": 0, "canary": []}, kind="observe")

# ---- 5. observations --------------------------------------------------------------------------------------------------
reset()
deep = ("[" * 200000 + "]" * 200000).encode()
route["fn"] = lambda m, p, b: (200, deep)
c, printed = run("get", HOST)
note("get: a 200 body nested 200,000 deep (observe)", None, {"exit": c, "printed": printed[:80]}, "observe")
reset()
route["fn"] = lambda m, p, b: (200, b"\xff\xfe{\"status\": \"EXITED\"}")
c, printed = run("get", HOST)
note("get: a 200 body that is not UTF-8: refuses (0)", {"exit": 1, "text": True}, {"exit": c, "text": "pod read failed (0)" in printed})
reset()
route["fn"] = lambda m, p, b: (409, error(409)) if m == "POST" else (200, pod("RUNNING", locked=True))
c, printed = run("stop", HOST)
line = json.loads((KIT / "hosts" / HOST / "stops.jsonl").read_text().splitlines()[-1])
note("stop: a locked pod (409 on every action, RUNNING on every read): not confirmed, exit 1, 5 actions, 12 reads",
     [1, False, 409, 5, 12], [c, line["confirmed"], line["status"], line["attempts"], len([r for r in received if r[0] == "GET"])])

shutil.rmtree(KIT / "hosts", ignore_errors=True)
shutil.rmtree(KIT / "ssh", ignore_errors=True)
(KIT / "plan.json").unlink(missing_ok=True)
server.shutdown()
OUT.write_text(json.dumps({"results": results, "failures": failures}, indent=1, default=str) + "\n")
print(json.dumps({"cases": len(results), "expected_failed": failures}))
sys.exit(1 if failures else 0)
