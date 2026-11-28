"""Verifier's stop / read / create / transport probe over a REAL HTTP exchange on the loopback interface.

    PY -B probe_stop_transport.py KIT_COPY OUT.json

host.REST is pointed at http://127.0.0.1:<port>/v2 (a server in this process); the kit's real api() and the real
urllib do the rest. Nothing leaves the machine. Every request the server receives is recorded; a canary is put in
every reply's env, args, cmd and in every error text, and searched for in every saved file and every printed line.
"""
import contextlib, http.server, io, json, os, pathlib, shutil, sys, threading, types

KIT, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(KIT))
os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
for name in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(name, None)
os.environ["no_proxy"] = "*"
import host  # noqa: E402

HOST, CANARY = "olmo2-7b-0-1", "verifier-canary-env-7f3a9"
results, failures, received = [], [], []
route = {"fn": None}


def pod(status="RUNNING", pid="pod1", cost=1.79, **more):
    p = {"id": pid, "name": host.rules.POD_NAME_PREFIX + HOST, "status": status, "cost": cost, "env": {"PUBLIC_KEY": CANARY},
         "args": CANARY, "cmd": ["bash", "-c", CANARY], "disk": 60, "mounts": {"persistent": {"size": 50, "path": "/workspace"}},
         "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1, "vcpuCount": 16, "memory": 117}, "runtime": None,
         "ssh": {"proxy": None, "direct": None}, "startedAt": None, "actions": []}
    if status is ...:
        del p["status"]
    p.update(more)
    return p


def error(code):
    return {"title": "t " + CANARY, "status": code, "detail": "d " + CANARY, "errors": ["$.env: " + CANARY], "code": CANARY}


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def serve(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        body = json.loads(raw) if raw else None
        received.append((self.command, self.path, body, self.headers.get("Authorization")))
        status, payload, extra = route["fn"](self.command, self.path, body)
        data = payload if isinstance(payload, bytes) else (b"" if payload is None else json.dumps(payload).encode())
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        if not (extra or {}).get("Content-Length"):
            self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_DELETE = do_PATCH = do_PUT = serve


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
host.REST = f"http://127.0.0.1:{server.server_address[1]}/v2"
slept = []
host.SLEEP = slept.append


def reset(plan=True, pod_json=True):
    shutil.rmtree(KIT / "hosts", ignore_errors=True)
    received.clear(); slept.clear()
    (KIT / "plan.json").write_text(json.dumps({"hosts": {HOST: {"cap_hours": 8.5, "container_disk_gb": 60, "volume_gb": 50}}}))
    (KIT / "hosts" / HOST).mkdir(parents=True)
    if pod_json:
        (KIT / "hosts" / HOST / "pod.json").write_text(json.dumps({"id": "pod1", "name": host.rules.POD_NAME_PREFIX + HOST,
                                                                    "created_utc": "2026-11-27T00:00:00+00:00",
                                                                    "cap_stop_utc": "2026-11-27T08:30:00+00:00"}))


def run(*args):
    """host.py ARGS as the kit runs it: (exit status, printed text)."""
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
    held = [str(p.relative_to(KIT)) for p in (KIT / "hosts").rglob("*") if p.is_file() and CANARY.encode() in p.read_bytes()]
    return held + (["<printed>"] if CANARY in printed or "verifier-fake-key" in printed else [])


def note(case, expect, got, kind="expected"):
    ok = expect == got
    results.append({"case": case, "kind": kind, "expect": expect, "got": got, "ok": ok})
    if kind == "expected" and not ok:
        failures.append(case)
    print(("PASS " if ok else ("FAIL " if kind == "expected" else "NOTE ")) + case + " -> " + json.dumps(got, default=str)[:300])


def stop_case(label, action_replies, read_replies, want_confirmed, want_reads=None, want_actions=None, kind="expected"):
    reset()
    actions, reads = list(action_replies), list(read_replies)

    def fn(method, path, body):
        if method == "POST" and path == "/v2/pods/pod1/action":
            return actions.pop(0) if len(actions) > 1 else actions[0]
        if method == "GET" and path == "/v2/pods/pod1":
            return reads.pop(0) if len(reads) > 1 else reads[0]
        return 599, {"unexpected": [method, path]}, None
    route["fn"] = fn
    code, printed = run("stop", HOST)
    sent_actions = [r for r in received if r[0] == "POST"]
    sent_reads = [r for r in received if r[0] == "GET"]
    line = json.loads((KIT / "hosts" / HOST / "stops.jsonl").read_text().splitlines()[-1]) if (KIT / "hosts" / HOST / "stops.jsonl").exists() else {}
    got = {"exit": code, "confirmed": line.get("confirmed"), "actions": len(sent_actions), "reads": len(sent_reads)}
    want = {"exit": 0 if want_confirmed else 1, "confirmed": want_confirmed,
            "actions": want_actions if want_actions is not None else got["actions"],
            "reads": want_reads if want_reads is not None else got["reads"]}
    note("stop: " + label, want, got, kind)
    bad = [r for r in received if r[0] not in ("GET", "POST") or (r[0] == "POST" and r[2] != {"action": "stop"})
           or r[3] != "Bearer verifier-fake-key" or not r[1].startswith("/v2/pods/pod1")]
    note("stop: " + label + ": only GET /v2/pods/pod1 and POST .../action {action: stop}, with the key", [], bad)
    note("stop: " + label + ": no env text in a file or a printout", [], canary_anywhere(printed))
    return line


ok200 = lambda p: (200, p, None)  # noqa: E731
# 1. the usual stop
line = stop_case("accepted, then RUNNING, RUNNING, EXITED", [ok200(pod("RUNNING"))],
                 [ok200(pod("RUNNING")), ok200(pod("RUNNING")), ok200(pod("EXITED"))], True, want_reads=3, want_actions=1)
note("stop: sleeps between reads are 10 s", [10, 10], list(slept))
note("stop: stops.jsonl keys", ["attempts", "confirmed", "desiredStatus", "status", "utc"], sorted(line))
# 2. every status but EXITED never confirms
for s in ("PROVISIONING", "STARTING", "RUNNING", "ERROR", "TERMINATED", "exited", "Exited", " EXITED", "EXITED ", "EXITED\n",
          "STOPPED", "STOPPING", "", None, ..., 0, True, ["EXITED"], {"EXITED": 1}):
    label = "ABSENT" if s is ... else repr(s)
    stop_case(f"status stays {label}: not confirmed after 12 reads", [ok200(pod("RUNNING"))], [ok200(pod(s))], False,
              want_reads=12, want_actions=1)
# 3. read replies that are not the pod object, or not 200
for label, reply in (("a v1 pod (desiredStatus EXITED, no status)", (200, {"id": "pod1", "desiredStatus": "EXITED"}, None)),
                     ("a wrapped pod {pod: {...}}", (200, {"pod": pod("EXITED")}, None)),
                     ("a list holding the pod", (200, [pod("EXITED")], None)),
                     ("the bare string EXITED", (200, "EXITED", None)), ("null", (200, None, None)),
                     ("203 with an EXITED pod", (203, pod("EXITED"), None)), ("202 with an EXITED pod", (202, pod("EXITED"), None)),
                     ("206 with an EXITED pod", (206, pod("EXITED"), None)), ("404 with an EXITED pod as the body", (404, pod("EXITED"), None)),
                     ("409 with an EXITED pod as the body", (409, pod("EXITED"), None)),
                     ("500 with an error body", (500, error(500), None)), ("text that is not JSON", (200, b"EXITED", None))):
    stop_case("read gives " + label + ": not confirmed", [ok200(pod("RUNNING"))], [reply], False, want_reads=12)
# 4. the stop action refused
for code in (400, 401, 403, 404, 409, 413, 422, 429, 500, 502, 503):
    stop_case(f"action {code} five times, pod RUNNING: not confirmed", [(code, error(code), None)], [ok200(pod("RUNNING"))], False,
              want_reads=12, want_actions=5)
stop_case("action 409 five times, pod already EXITED: confirmed by the read", [(409, error(409), None)], [ok200(pod("EXITED"))], True,
          want_reads=1, want_actions=5)
note("stop: sleeps after refused actions are 5, 10, 20, 40, 60 s", [5, 10, 20, 40, 60], list(slept))
stop_case("action 500 then 200, reads 500, 500, EXITED: confirmed", [(500, error(500), None), ok200(pod("RUNNING"))],
          [(500, error(500), None), (500, error(500), None), ok200(pod("EXITED"))], True, want_reads=3, want_actions=2)
stop_case("action 200 with a body that is not JSON (observe: re-sent)", [(200, b"<html>ok</html>", None)], [ok200(pod("EXITED"))], True,
          kind="observe")
stop_case("action 204 without a body, then EXITED", [(204, None, None)], [ok200(pod("EXITED"))], True, want_reads=1, want_actions=1)
# 5. host.py get: every reply that is not 200 with an object refuses and writes no pod-latest.json
for code in (201, 202, 204, 206, 300, 304, 400, 401, 403, 404, 409, 413, 422, 429, 500, 502, 503):
    reset()
    route["fn"] = lambda m, p, b, code=code: (code, pod("EXITED") if code < 300 and code != 204 else (error(code) if code >= 400 else None), None)
    c, printed = run("get", HOST)
    note(f"get: status {code} refuses, no pod-latest.json, no env text",
         {"exit": 1, "latest": False, "canary": []},
         {"exit": c, "latest": (KIT / "hosts" / HOST / "pod-latest.json").exists(), "canary": canary_anywhere(printed)})
reset()
route["fn"] = lambda m, p, b: (200, pod("RUNNING", runtime={"uptime": 5, "ports": [{"private": 22, "public": 34446, "type": "tcp", "ip": "195.26.233.3"}]},
                                        ssh={"proxy": None, "direct": {"host": "195.26.233.3", "port": 34446, "username": "root", "command": "x"}}), None)
c, printed = run("get", HOST)
latest = json.loads((KIT / "hosts" / HOST / "pod-latest.json").read_text())
note("get: 200 writes pod-latest.json with the kit's keys and the address of the spec's example",
     {"exit": 0, "keys": sorted(list(host.SAFE) + ["utc"]), "ip": "195.26.233.3", "ports": {"22": 34446}, "canary": []},
     {"exit": c, "keys": sorted(latest), "ip": latest["publicIp"], "ports": latest["portMappings"], "canary": canary_anywhere(printed)})
note("get: connection() gives the address", ["195.26.233.3", 34446], list(host.connection(HOST)))
# 6. the server is gone: no reply at all
reset()
closed = host.REST
host.REST = "http://127.0.0.1:9/v2"                      # the discard port: nothing listens
c, printed = run("get", HOST)
note("get: no reply (connection refused) refuses with status 0", {"exit": 1, "text": True}, {"exit": c, "text": "pod read failed (0)" in printed})
c2, printed2 = run("stop", HOST)
note("stop: no reply at all is not confirmed (exit 1)", 1, c2)
host.REST = closed
# 7. a body cut short (the server says more bytes than it sends)
reset()
route["fn"] = lambda m, p, b: (200, json.dumps(pod("EXITED")).encode()[:40], {"Content-Length": "4000"})
c, printed = run("get", HOST)
note("get: a reply cut short (observe)", None, {"exit": c, "printed": printed[:160], "latest": (KIT / "hosts" / HOST / "pod-latest.json").exists()}, "observe")
reset()
c, printed = run("stop", HOST)
note("stop: a reply cut short on every call (observe)", None, {"exit": c, "printed": printed[:160],
                                                                 "stops_jsonl": (KIT / "hosts" / HOST / "stops.jsonl").exists()}, "observe")
# 8. a redirect on the read (observe: urllib follows it; the Authorization header goes with it)
reset()
def redirecting(m, p, b):
    if p == "/v2/pods/pod1":
        return 302, None, {"Location": host.REST + "/elsewhere"}
    return 200, pod("EXITED"), None
route["fn"] = redirecting
c, printed = run("get", HOST)
note("get: a 302 is followed by urllib with the Authorization header (observe; the same as before R-91)", None,
     {"exit": c, "requests": [(r[0], r[1], r[3] is not None) for r in received]}, "observe")

# 9. create over real HTTP
(KIT / "ssh").mkdir(exist_ok=True)
(KIT / "ssh" / "key.pub").write_text("ssh-ed25519 AAAA-verifier-synthetic\n")
def timer_settings(args, **kwargs):
    pathlib.Path(args[args.index("--out") + 1]).write_text(json.dumps({
        "env": {"POD_TIMER_B64_00": "request-" + CANARY}, "docker_start_cmd": ["bash", "-c", "true"],
        "cap_stop_utc": "2026-11-28T00:00:00+00:00"}))
    return types.SimpleNamespace(returncode=0)
host.subprocess = types.SimpleNamespace(run=timer_settings, DEVNULL=-3)
empty = {"pods": [], "pagination": {"nextCursor": None, "hasNextPage": False}}


def create_case(label, create_reply, listing=None, read=None, want=None, kind="expected"):
    reset(pod_json=False)
    listed = list(listing or [empty])

    def fn(method, path, body):
        if method == "POST" and path == "/v2/pods":
            return create_reply
        if method == "GET" and path.startswith("/v2/pods?"):
            return 200, (listed.pop(0) if len(listed) > 1 else listed[0]), None
        if method == "POST" and path.endswith("/action"):
            return 200, pod("RUNNING"), None
        if method == "GET":
            return read or (200, pod("EXITED"), None)
        return 599, None, None
    route["fn"] = fn
    code, printed = run("create", HOST)
    folder = KIT / "hosts" / HOST
    result = json.loads((folder / "create-result.json").read_text()) if (folder / "create-result.json").exists() else None
    got = {"exit": code, "pod_json": (folder / "pod.json").exists(),
           "result_pod": (result or {}).get("pod") if not isinstance((result or {}).get("pod"), dict) or "error" in (result or {}).get("pod", {})
           else "record:" + str((result["pod"].get("id"), result["pod"].get("costPerHr"))),
           "stops": [(r[1], r[2]) for r in received if r[0] == "POST" and r[1].endswith("/action")],
           "deletes": [r for r in received if r[0] == "DELETE"], "canary": canary_anywhere(printed),
           "timer_settings_only": sorted(p.name for p in folder.glob("*") if CANARY.encode() in p.read_bytes())}
    got["canary"] = [c for c in got["canary"] if not c.endswith("timer-settings.json")]
    del got["timer_settings_only"]
    results.append({"case": "create: " + label, "kind": kind, "expect": want, "got": got, "ok": want is None or all(got[k] == v for k, v in want.items())})
    ok = results[-1]["ok"]
    if kind == "expected" and not ok:
        failures.append("create: " + label)
    print(("PASS " if ok else ("FAIL " if kind == "expected" else "NOTE ")) + "create: " + label + " -> " + json.dumps(got, default=str)[:420])
    return got, printed


stop_sent = [("/v2/pods/pod1/action", {"action": "stop"})]
create_case("201 with a pod at $1.79", (201, pod("PROVISIONING"), None),
            want={"exit": 0, "pod_json": True, "result_pod": "record:('pod1', 1.79)", "stops": [], "deletes": [], "canary": []})
create_case("200 with a pod at $1.79", (200, pod("PROVISIONING"), None),
            want={"exit": 0, "pod_json": True, "stops": [], "canary": []})
for label, cost in (("$10.01", 10.01), ("no cost", None), ("cost as text", "1.79"), ("cost 1e999", 1e999)):
    create_case(f"201 with {label}: stopped at once, never deleted", (201, pod("PROVISIONING", cost=cost), None),
                want={"exit": 1, "pod_json": True, "stops": stop_sent, "deletes": [], "canary": []})
for code in (400, 401, 402, 403, 404, 409, 413, 422, 429, 500, 502, 503):
    create_case(f"{code} with an error that repeats the env: refused, field names only", (code, error(code), None),
                want={"exit": 1, "pod_json": False, "result_pod": {"error": {"fields": ["title", "status", "detail", "errors", "code"]}},
                      "stops": [], "deletes": [], "canary": []})
create_case("202 with a queued pod: refused, the reply is not saved", (202, {"id": "q1", "status": "QUEUED", "env": {"A": CANARY}}, None),
            want={"exit": 1, "pod_json": False, "result_pod": {"error": "not a created pod"}, "stops": [], "canary": []})
create_case("204 without a body: refused", (204, None, None), want={"exit": 1, "pod_json": False, "stops": [], "canary": []})
create_case("201 with an object that has no id: refused", (201, {"name": "x", "status": "PROVISIONING", "cost": 1.79, "env": {"A": CANARY}}, None),
            want={"exit": 1, "pod_json": False, "stops": [], "canary": []})
create_case("201 with a list: refused", (201, [pod("PROVISIONING")], None), want={"exit": 1, "pod_json": False, "stops": [], "canary": []})
create_case("500, but the pod shows in the listing on the second look: stopped as an orphan",
            (500, error(500), None), listing=[empty, empty, {"pods": [pod("STARTING")], "pagination": {"nextCursor": None, "hasNextPage": False}}],
            want={"exit": 1, "pod_json": False, "stops": stop_sent, "deletes": [], "canary": []})
got, printed = create_case("a pod of this name already listed (any status, here PROVISIONING): reconcile stops it, no create",
                           (201, pod("PROVISIONING"), None),
                           listing=[{"pods": [pod("PROVISIONING")], "pagination": {"nextCursor": None, "hasNextPage": False}}],
                           want={"exit": 1, "pod_json": False, "stops": stop_sent, "deletes": [], "canary": []})
note("create: no POST /v2/pods was sent when a pod of this name exists", [], [r[1] for r in received if r[0] == "POST" and r[1] == "/v2/pods"])

shutil.rmtree(KIT / "hosts", ignore_errors=True)
shutil.rmtree(KIT / "ssh", ignore_errors=True)
(KIT / "plan.json").unlink(missing_ok=True)
server.shutdown()
OUT.write_text(json.dumps({"results": results, "failures": failures}, indent=1, default=str) + "\n")
print(json.dumps({"cases": len(results), "expected_failed": failures}))
sys.exit(1 if failures else 0)
