"""Verifier's probe, re-verification round 2 (my own fake; not the builder's).

    PY -B probe_r2.py KIT_COPY OUT.json

KIT_COPY is a copy of runkit/stage1-78b named family-probe-s78-olmo2-7b-0 in a folder of its own: the probe makes other
kit folders beside it. The fake sits behind urllib.request.urlopen (REST v2 for host.py, GraphQL for budget.py) and
keeps v2's listing rules from the lead's OpenAPI file: limit 1-1000, an opaque cursor that is valid only with the
parameters that issued it. budget.py's clock is held at one instant, so every expected number is exact and is computed
here, independently of budget.py's functions. No network.

It measures the rules behind this round's surviving mutants (the CODE, not the tests): the cap override, caps and
intents of the kits beside this one, a cap more than 15 h ahead, several untracked pods of one name, the intent on disk
before the create call, a 200 reply that is not JSON; and the money over three pages with every counted status.
"""
import base64, contextlib, datetime as real_dt, io, json, os, pathlib, shutil, sys, types, urllib.error, urllib.parse, urllib.request

KIT = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]).resolve()
assert KIT.name == "family-probe-s78-olmo2-7b-0"
sys.path.insert(0, str(KIT))
os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key-r2"
import budget, host  # noqa: E402

HOST = "olmo2-7b-0-1"
(KIT / "plan.json").write_text(json.dumps({"hosts": {HOST: {"cap_hours": 8.5, "container_disk_gb": 60, "volume_gb": 50}}}))
NAME = host.rules.POD_NAME_PREFIX + HOST
V2, GQL = "https://api.runpod.io/v2", "https://api.runpod.io/graphql"
CANARY = "verifier-canary-r2-b7e1"
REQ_CANARY = "verifier-request-canary-r2-9c20"
INSTANT = real_dt.datetime(2026, 11, 28, 12, 0, 0, tzinfo=real_dt.timezone.utc)
results, failures = [], []


class Clock(real_dt.datetime):
    @classmethod
    def now(cls, tz=None):
        return INSTANT.astimezone(tz) if tz else INSTANT.replace(tzinfo=None)


budget.dt = types.SimpleNamespace(datetime=Clock, timezone=real_dt.timezone, timedelta=real_dt.timedelta)


def at(hours: float, z: bool = False) -> str:
    text = (INSTANT + real_dt.timedelta(hours=hours)).isoformat(timespec="seconds")
    return text.replace("+00:00", "Z") if z else text


def pod(pid, status, cost=2.0, name=None, **more):
    p = {"id": pid, "name": name or f"n-{pid}", "status": status, "actions": [], "image": "i", "args": CANARY,
         "cmd": ["bash", "-c", CANARY], "disk": 60, "mounts": {"persistent": {"size": 50, "path": "/workspace"}},
         "ports": ["22/tcp"], "env": {"PUBLIC_KEY": CANARY, "POD_TIMER_B64_00": CANARY}, "cloud": "SECURE",
         "ssh": {"proxy": None, "direct": None}, "cost": cost, "runtime": None, "startedAt": None,
         "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1, "vcpuCount": 16, "memory": 117}}
    if status is ...:
        del p["status"]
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


class World:
    """REST v2 and GraphQL behind urlopen."""

    def __init__(self, pods=(), balance=1000.0, server_page=1000):
        self.pods, self.balance, self.server_page = list(pods), balance, server_page
        self.calls, self.slept, self.hook, self.raw = [], [], None, {}
        self.after_stop = "EXITED"

    def urlopen(self, request, timeout=None):
        url, method = request.full_url, request.get_method()
        assert request.get_header("Authorization") == "Bearer verifier-fake-key-r2", "wrong key header"
        assert timeout == 60
        if url == GQL:
            assert method == "POST" and "clientBalance" in json.loads(request.data)["query"]
            return Resp(200, json.dumps({"data": {"myself": {"clientBalance": self.balance, "currentSpendPerHr": 0.0}}}).encode())
        assert url.startswith(V2 + "/"), f"not REST v2: {url}"
        path = url[len(V2):]
        body = json.loads(request.data) if request.data else None
        self.calls.append((method, path, body))
        if self.hook:
            self.hook(method, path, body)
        route, _, query = path.partition("?")
        kind = ("list" if (method, route) == ("GET", "/pods") else "create" if (method, route) == ("POST", "/pods") else
                "action" if method == "POST" and route.endswith("/action") else "read" if method == "GET" else None)
        assert kind, f"not a call of this kit: {method} {path}"
        if self.raw.get(kind):                       # a forced raw reply: (status, bytes)
            status, data = self.raw[kind].pop(0)
            if status >= 400:
                raise urllib.error.HTTPError(url, status, "x", None, io.BytesIO(data))
            return Resp(status, data)
        status, reply = self.answer(kind, route, query, body)
        data = json.dumps(reply).encode()
        if status >= 400:
            raise urllib.error.HTTPError(url, status, "x", None, io.BytesIO(data))
        return Resp(status, data)

    def answer(self, kind, route, query, body):
        if kind == "list":
            params = urllib.parse.parse_qs(query, keep_blank_values=True, strict_parsing=bool(query))
            if set(params) - {"includeClusterPods", "limit", "cursor"} or any(len(v) != 1 for v in params.values()):
                return 422, {"title": "t", "status": 422, "detail": CANARY}
            limit = int(params.get("limit", ["1000"])[0])
            if not 1 <= limit <= 1000:
                return 422, {"title": "t", "status": 422, "detail": CANARY}
            issued = {k: v[0] for k, v in params.items() if k != "cursor"}
            start = 0
            if "cursor" in params:
                try:
                    token = json.loads(base64.urlsafe_b64decode(params["cursor"][0].split("~", 1)[1]))
                except Exception:
                    return 422, {"title": "t", "status": 422, "detail": CANARY}
                if token["p"] != issued:
                    return 422, {"title": "t", "status": 422, "detail": CANARY}
                start = token["at"]
            visible = [p for p in self.pods if issued.get("includeClusterPods") == "true" or not p.get("cluster")]
            end = start + min(limit, self.server_page)
            more = end < len(visible)
            cursor = "c+/= &%~" + base64.urlsafe_b64encode(json.dumps({"at": end, "p": issued}).encode()).decode() if more else None
            return 200, {"pods": visible[start:end], "pagination": {"nextCursor": cursor, "hasNextPage": more}}
        if kind == "create":
            made = pod("pod-made", "PROVISIONING", cost=1.79, name=body["name"])
            self.pods.append(made)
            return 201, made
        pid = route.split("/")[2]
        found = next((p for p in self.pods if p.get("id") == pid), None)
        if found is None:
            return 404, {"title": "Not Found", "status": 404, "detail": CANARY}
        if kind == "action":
            if body != {"action": "stop"}:
                return 422, {"title": "t", "status": 422, "detail": CANARY}
            found["status"] = self.after_stop
        return 200, found

    def kinds(self, kind):
        out = []
        for method, path, body in self.calls:
            route = path.partition("?")[0]
            k = ("list" if (method, route) == ("GET", "/pods") else "create" if (method, route) == ("POST", "/pods") else
                 "action" if method == "POST" and route.endswith("/action") else "read")
            if k == kind:
                out.append((method, path, body))
        return out


def install(world):
    urllib.request.urlopen = world.urlopen
    host.SLEEP = world.slept.append
    return world


def reset_folders():
    for sibling in KIT.parent.iterdir():
        if sibling != KIT:
            shutil.rmtree(sibling)
    shutil.rmtree(KIT / "hosts", ignore_errors=True)
    for name in ("budget-checks.jsonl", "account-latest.json"):
        (KIT / name).unlink(missing_ok=True)


def write(path: pathlib.Path, record) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record))


def check(hours, price=1.0):
    """budget.py check HOURS PRICE -> (exit code or text, printed JSON)."""
    sys.argv = ["budget.py", "check", str(hours), str(price)]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            code = budget.main()
        except SystemExit as exc:
            code = exc.code
    try:
        return code, json.loads(out.getvalue())
    except ValueError:
        return code, None


def boundary(world, committed):
    """With balance B and the $6 reserve, a new $1/h pod of H hours is allowed up to H = floor(B - committed - 6)."""
    last = int(world.balance - committed - 6.0)
    (a, pa), (b, pb) = check(last), check(last + 1)
    return {"last_allowed_h": last, "exits": [a, b], "committed_printed": [pa and pa["committed_upper_usd"], pb and pb["committed_upper_usd"]]}


def case(name, fn, expect=None):
    try:
        got = fn()
        ok = expect is None or got == expect
    except SystemExit as exc:
        got, ok = {"SystemExit": str(exc.code)[:160]}, False
    except Exception as exc:                    # a crash is a result too
        got, ok = {"raised": type(exc).__name__, "text": str(exc)[:160]}, False
    results.append({"case": name, "ok": ok, "got": got, "expected": expect})
    if not ok:
        failures.append(name)
    print(("PASS " if ok else "FAIL ") + name + " -> " + json.dumps(got, default=str)[:420], flush=True)


def leak() -> list:
    """Kit files (and files of the kits beside it) that hold a canary."""
    held = []
    for path in KIT.parent.rglob("*"):
        if path.is_file() and path.suffix in (".json", ".jsonl", ".txt") and "hosts" in path.parts or path.name in ("budget-checks.jsonl", "account-latest.json"):
            if path.is_file():
                text = path.read_text(errors="replace")
                if CANARY in text or (REQ_CANARY in text and not path.name.startswith("timer-settings")):
                    held.append(str(path.relative_to(KIT.parent)))
    return held


COUNTED = {"RUNNING": "RUNNING", "PROVISIONING": "PROVISIONING", "STARTING": "STARTING", "ERROR": "ERROR",
           "unknown": "MIGRATING", "null": None, "absent": ...}

# ---- M1: the cap override: the later of the recorded cap and cap-override.json -------------------------------------
OVERRIDES = {"later, +00:00 form": (at(6), 6.0), "later, Z form": (at(6, z=True), 6.0), "earlier": (at(1), 2.0),
             "earlier, Z form": (at(1, z=True), 2.0), "equal": (at(2), 2.0), "no stop_at_utc key": (None, 2.0),
             "far later (40 h)": (at(40), 40.0)}
for label, (stop_at, hours) in OVERRIDES.items():
    for status_name, status in COUNTED.items():
        def run(stop_at=stop_at, hours=hours, status=status):
            reset_folders()
            world = install(World([pod("p1", status, cost=2.0), pod("p0", "EXITED", cost=9.0), pod("pt", "TERMINATED", cost=9.0)]))
            write(KIT / "hosts" / HOST / "pod.json", {"id": "p1", "name": NAME, "cap_stop_utc": at(2)})
            write(KIT / "hosts" / HOST / "cap-override.json", {"stop_at_utc": stop_at} if stop_at else {"lease": "x"})
            proj = budget.projection()
            rows = [(r["name"], r["costPerHr"], r["hours_left_upper"], r["committed_usd"]) for r in proj["running"]]
            return {"rows": rows, "boundary": boundary(world, hours * 2.0)}
        expected_last = int(1000.0 - hours * 2.0 - 6.0)
        case(f"M1 override {label}; status {status_name}", run,
             {"rows": [("n-p1", 2.0, hours, hours * 2.0)],
              "boundary": {"last_allowed_h": expected_last, "exits": [0, 3], "committed_printed": [hours * 2.0, hours * 2.0]}})

# ---- M2 + M3: caps and intents of the kits beside this one ----------------------------------------------------------
def other_kits():
    reset_folders()
    parent = KIT.parent
    world = install(World([pod("pg", "RUNNING", cost=2.0), pod("ps", "STARTING", cost=3.0), pod("pf", "ERROR", cost=None),
                           pod("po", "RUNNING", cost=4.0), pod("pk", "PROVISIONING", cost=1.5), pod("px", "EXITED", cost=9.0)]))
    write(parent / "gate-b-olmo" / "hosts" / "h1" / "pod.json", {"id": "pg", "cap_stop_utc": at(4)})
    write(parent / "stage1-olmo" / "hosts" / "h1" / "pod.json", {"id": "ps", "cap_stop_utc": at(5)})
    write(parent / "family-probe-x" / "hosts" / "h1" / "pod.json", {"id": "pf", "cap_stop_utc": at(7)})
    write(parent / "family-probe-x" / "hosts" / "h1" / "cap-override.json", {"stop_at_utc": at(9, z=True)})
    write(parent / "other-kit" / "hosts" / "h1" / "pod.json", {"id": "po", "cap_stop_utc": at(1)})      # not a kit folder
    write(KIT / "hosts" / HOST / "pod.json", {"id": "pk", "name": NAME, "cap_stop_utc": at(8.5)})
    write(parent / "gate-b-olmo" / "hosts" / "h2" / "create-intent.json", {"utc": at(0), "cap_stop_utc": at(3)})
    write(parent / "family-probe-x" / "hosts" / "h2" / "create-intent.json", {"utc": at(0)})
    write(parent / "stage1-olmo" / "hosts" / "h2" / "create-intent.json", {"utc": at(0), "cap_stop_utc": at(-2)})
    write(parent / "other-kit" / "hosts" / "h2" / "create-intent.json", {"utc": at(0), "cap_stop_utc": at(3)})
    write(parent / "stage1-olmo" / "hosts" / "h1" / "create-intent.json", {"utc": at(0), "cap_stop_utc": at(5)})   # has pod.json
    proj = budget.projection()
    rows = sorted((r["name"], r["costPerHr"], r["hours_left_upper"], r["committed_usd"]) for r in proj["running"])
    committed = 4 * 2.0 + 5 * 3.0 + 9 * 10.0 + 15 * 4.0 + 8.5 * 1.5 + 3 * 1.85 + 15 * 1.85 + 0.0
    return {"kits": sorted(p.name for p in budget.kit_folders()), "rows": rows, "committed": proj["committed_upper_usd"],
            "mine": round(committed, 2), "boundary": boundary(world, committed)}


mine = round(4 * 2.0 + 5 * 3.0 + 9 * 10.0 + 15 * 4.0 + 8.5 * 1.5 + 3 * 1.85 + 15 * 1.85, 2)
case("M2/M3 caps, an override and intents of the kits beside this one", other_kits,
     {"kits": ["family-probe-s78-olmo2-7b-0", "family-probe-x", "gate-b-olmo", "stage1-olmo"],
      "rows": sorted([("n-pg", 2.0, 4.0, 8.0), ("n-ps", 3.0, 5.0, 15.0), ("n-pf", 10.0, 9.0, 90.0), ("n-po", 4.0, 15.0, 60.0),
                      ("n-pk", 1.5, 8.5, 12.75), ("intent:gate-b-olmo/h2", 1.85, 3.0, 5.55),
                      ("intent:family-probe-x/h2", 1.85, 15.0, 27.75), ("intent:stage1-olmo/h2", 1.85, 0.0, 0.0)]),
      "committed": mine, "mine": mine,
      "boundary": {"last_allowed_h": int(1000.0 - mine - 6.0), "exits": [0, 3], "committed_printed": [mine, mine]}})

# ---- M4: a recorded cap more than 15 h ahead counts in full ---------------------------------------------------------
for ahead in (15.0, 15.5, 20.0, 40.0, 100.0):
    for status_name, status in COUNTED.items():
        def run(ahead=ahead, status=status):
            reset_folders()
            world = install(World([pod("p1", status, cost=2.0), pod("p2", status, cost=None)], balance=5000.0))
            write(KIT / "hosts" / HOST / "pod.json", {"id": "p1", "name": NAME, "cap_stop_utc": at(ahead)})
            write(KIT.parent / "family-probe-y" / "hosts" / "h" / "pod.json", {"id": "p2", "cap_stop_utc": at(ahead)})
            proj = budget.projection()
            return {"rows": [(r["costPerHr"], r["hours_left_upper"], r["committed_usd"]) for r in proj["running"]],
                    "boundary": boundary(world, ahead * 12.0)}
        case(f"M4 a cap {ahead} h ahead; status {status_name}", run,
             {"rows": [(2.0, ahead, ahead * 2.0), (10.0, ahead, ahead * 10.0)],
              "boundary": {"last_allowed_h": int(5000.0 - ahead * 12.0 - 6.0), "exits": [0, 3],
                           "committed_printed": [ahead * 12.0, ahead * 12.0]}})

# ---- M5: every counted status over three pages of 100 (250 pods), with caps, an override and no price ---------------
def three_pages():
    reset_folders()
    pods = [pod(f"e{i}", "EXITED" if i % 2 else "TERMINATED", cost=9.0) for i in range(250)]
    places = {0: ("RUNNING", 2.0), 57: ("PROVISIONING", None), 99: ("STARTING", 3.0), 100: ("ERROR", 0), 163: ("MIGRATING", 1.5),
              199: (None, 2.5), 200: (..., -1), 249: ("PROVISIONING", None)}
    for index, (status, cost) in places.items():
        pods[index] = pod(f"c{index}", status, cost=cost, cluster={"id": "cl"} if index == 163 else None)
    world = install(World(pods, balance=3000.0))
    write(KIT / "hosts" / HOST / "pod.json", {"id": "c57", "name": NAME, "cap_stop_utc": at(8.5)})
    write(KIT.parent / "stage1-olmo" / "hosts" / "h" / "pod.json", {"id": "c249", "cap_stop_utc": at(2)})
    write(KIT.parent / "stage1-olmo" / "hosts" / "h" / "cap-override.json", {"stop_at_utc": at(6, z=True)})
    proj = budget.projection()
    expected = [("n-c0", 2.0, 15.0), ("n-c57", 10.0, 8.5), ("n-c99", 3.0, 15.0), ("n-c100", 10.0, 15.0), ("n-c163", 1.5, 15.0),
                ("n-c199", 2.5, 15.0), ("n-c200", 10.0, 15.0), ("n-c249", 10.0, 6.0)]
    committed = round(sum(price * hours for _, price, hours in expected), 2)
    listing = world.kinds("list")
    queries = [urllib.parse.parse_qs(path.partition("?")[2]) for _, path, _ in listing]
    return {"rows_ok": [(r["name"], r["costPerHr"], r["hours_left_upper"]) for r in proj["running"]] == expected,
            "committed": proj["committed_upper_usd"], "mine": committed, "pages": len(listing),
            "every_page_has_both": all(q.get("includeClusterPods") == ["true"] and q.get("limit") == ["100"] for q in queries),
            "cursors_distinct": len({q["cursor"][0] for q in queries if "cursor" in q}) == len(listing) - 1,
            "boundary": boundary(world, committed), "no_env_in_log": CANARY not in (KIT / "budget-checks.jsonl").read_text()}


mine5 = round(2.0 * 15 + 10.0 * 8.5 + 3.0 * 15 + 10.0 * 15 + 1.5 * 15 + 2.5 * 15 + 10.0 * 15 + 10.0 * 6, 2)
case("M5 eight counted pods among 250 over three pages (one a cluster member, one on the last line)", three_pages,
     {"rows_ok": True, "committed": mine5, "mine": mine5, "pages": 3, "every_page_has_both": True, "cursors_distinct": True,
      "boundary": {"last_allowed_h": int(3000.0 - mine5 - 6.0), "exits": [0, 3], "committed_printed": [mine5, mine5]},
      "no_env_in_log": True})

# ---- M6: several untracked pods of this host's name: every one is stopped --------------------------------------------
for count, statuses in ((2, ("RUNNING", "PROVISIONING")), (3, ("STARTING", "ERROR", "RUNNING")), (4, ("RUNNING",) * 4)):
    def run(count=count, statuses=statuses):
        reset_folders()
        pods = [pod("other", "RUNNING", name="someone-elses")]
        for i, status in enumerate(statuses):
            pods += [pod(f"o{i}", status, name=NAME), pod(f"x{i}", "RUNNING", name=NAME + "-r2")]
        world = install(World(pods, server_page=1))                 # one pod a page: the orphans are on different pages
        try:
            host.reconcile(HOST)
            said = "no exit"
        except SystemExit as exc:
            said = str(exc.code)
        lines = [json.loads(x) for x in (KIT / "hosts" / HOST / "orphans.jsonl").read_text().splitlines()]
        stopped = sorted(path.split("/")[2] for _, path, body in world.kinds("action") if body == {"action": "stop"})
        return {"said": said[:60], "stopped": stopped, "recorded": sorted(x["id"] for x in lines),
                "all_confirmed": all(x["stop"]["confirmed"] for x in lines), "suffix": (KIT / "hosts" / HOST / "attempt.txt").read_text(),
                "other_bodies": [b for _, _, b in world.calls if b not in (None, {"action": "stop"})],
                "methods": sorted({m for m, _, _ in world.calls}), "leak": leak()}
    ids = sorted(f"o{i}" for i in range(count))
    case(f"M6 {count} untracked pods of this host's name on different pages", run,
         {"said": "a pod with this host's name existed without pod.json: it was stopped (orphans.jsonl)"[:60], "stopped": ids,
          "recorded": ids,
          "all_confirmed": True, "suffix": "-r2\n", "other_bodies": [], "methods": ["GET", "POST"], "leak": []})

# ---- M7: create-intent.json is on disk, without env, when the create call is sent ------------------------------------
def fake_settings(args, **kwargs):
    out = pathlib.Path(args[args.index("--out") + 1])
    out.write_text(json.dumps({"env": {"POD_TIMER_B64_00": REQ_CANARY, "POD_TIMER_DIR": "/workspace/" + REQ_CANARY},
                               "docker_start_cmd": ["bash", "-c", "echo 'two words'"], "cap_stop_utc": at(8.5)}))
    return types.SimpleNamespace(returncode=0)


def intent_before_post(create_reply=None):
    reset_folders()
    (KIT / "ssh").mkdir(exist_ok=True)
    (KIT / "ssh" / "key.pub").write_text("ssh-ed25519 " + REQ_CANARY + "\n")
    world = install(World([]))
    real_subprocess = host.subprocess
    host.subprocess = types.SimpleNamespace(run=fake_settings, DEVNULL=real_subprocess.DEVNULL)
    seen = {}

    def hook(method, path, body):
        if (method, path) == ("POST", "/pods"):
            folder = KIT / "hosts" / HOST
            intent = folder / "create-intent.json"
            seen["intent_on_disk"] = intent.exists()
            seen["intent_has_no_env_value"] = intent.exists() and REQ_CANARY not in intent.read_text()
            seen["intent_keys"] = sorted(json.loads(intent.read_text())) if intent.exists() else None
            seen["pod_json_on_disk"] = (folder / "pod.json").exists()
            seen["counted_as_intent"] = [(r["name"], r["costPerHr"], r["hours_left_upper"]) for r in budget.pending_intents(INSTANT)]
    world.hook = hook
    if create_reply:
        world.raw["create"] = [create_reply]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            host.create(HOST)
        seen["said"] = "created"
    except SystemExit as exc:
        seen["said"] = str(exc.code)[:48]
    finally:
        host.subprocess = real_subprocess
    seen["intents_after"] = [(r["name"], r["hours_left_upper"]) for r in budget.pending_intents(INSTANT)]
    seen["leak"] = leak()
    return seen


kit_name = KIT.name
case("M7 the intent is on disk, without env, when POST /pods is sent (a create that answers 201)", intent_before_post,
     {"intent_on_disk": True, "intent_has_no_env_value": True,
      "intent_keys": ["cap_hours", "cap_stop_utc", "env_names", "request_without_env", "utc"], "pod_json_on_disk": False,
      "counted_as_intent": [(f"intent:{kit_name}/{HOST}", 1.85, 8.5)], "said": "created", "intents_after": [], "leak": []})
case("M7 the same, with a create that answers 500: the intent stays and is counted",
     lambda: intent_before_post((500, json.dumps({"title": "t", "status": 500, "detail": CANARY}).encode())),
     {"intent_on_disk": True, "intent_has_no_env_value": True,
      "intent_keys": ["cap_hours", "cap_stop_utc", "env_names", "request_without_env", "utc"], "pod_json_on_disk": False,
      "counted_as_intent": [(f"intent:{kit_name}/{HOST}", 1.85, 8.5)], "said": "pod creation failed (500); see create-result.json"[:48],
      "intents_after": [(f"intent:{kit_name}/{HOST}", 8.5)], "leak": []})

# ---- M8: a 200 reply whose body is not JSON is "no reply" -------------------------------------------------------------
NOT_JSON = {"text": b"<html>" + CANARY.encode() + b"</html>", "cut JSON": b'{"pods": [{"id": "p1", "status": "EXI',
            "bytes that are not UTF-8": b"\xff\xfe\x00" + CANARY.encode(), "two documents": b'{"a": 1}{"b": 2}'}
for label, raw in NOT_JSON.items():
    def run(raw=raw):
        reset_folders()
        world = install(World([pod("p1", "RUNNING", name=NAME)]))
        write(KIT / "hosts" / HOST / "pod.json", {"id": "p1", "name": NAME})
        world.raw = {"read": [(200, raw)]}
        first = host.api("GET", "/pods/p1")
        world.raw = {"read": [(200, raw)]}
        try:
            host.get(HOST)
            got = "no refusal"
        except SystemExit as exc:
            got = str(exc.code)
        world.raw = {"list": [(200, raw)]}
        try:
            host.list_pods()
            listed = "no refusal"
        except SystemExit as exc:
            listed = str(exc.code)
        world.raw = {"list": [(200, raw)]}
        code, printed = check(1)
        world.calls.clear(); world.slept.clear()
        world.raw = {"action": [(200, raw)] * 2, "read": [(200, raw)] * 2}
        result = host.stop(HOST)
        return {"api": [first[0], isinstance(first[1], host.Failure), sorted(first[1]) == ["error"]], "get": got, "list": listed,
                "check_exit_is_a_refusal_not_3": code not in (0, 3, None), "check_log": (KIT / "budget-checks.jsonl").exists(),
                "pod_latest": (KIT / "hosts" / HOST / "pod-latest.json").exists(),
                "stop": [result["status"], result["attempts"], result["desiredStatus"], result["confirmed"]],
                "slept": world.slept, "actions": len(world.kinds("action")), "reads": len(world.kinds("read")), "leak": leak()}
    case(f"M8 a 200 reply that is not JSON ({label})", run,
         {"api": [0, True, True], "get": "pod read failed (0)", "list": "cannot list pods (0)",
          "check_exit_is_a_refusal_not_3": True, "check_log": False, "pod_latest": False,
          "stop": [200, 3, "EXITED", True], "slept": [5, 10, 10, 10], "actions": 3, "reads": 3, "leak": []})

OUT.write_text(json.dumps({"cases": len(results), "expected_failed": failures, "results": results}, indent=1, default=str) + "\n")
print(json.dumps({"cases": len(results), "expected_failed": failures}))
sys.exit(1 if failures else 0)
