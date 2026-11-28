"""The verifier's own helpers (rp-verify3-money): a new working copy of the kit, and a fake of RunPod REST v2 and of
the GraphQL balance behind urllib.request.urlopen (process-wide, so host.py, budget.py and account.py all meet it).
Written without the kit's test helpers. No network: every URL that is not one of the two bases fails the probe."""
import io
import json
import pathlib
import re
import shutil
import sys
import urllib.error
import urllib.parse
import urllib.request

S = pathlib.Path(__file__).resolve().parents[1]
C = S / "c"
import os
KIT_SRC = pathlib.Path(os.environ.get("VM_KIT_SRC") or C / "runkit" / "stage1-78b")   # a mutated copy for the teeth runs
V2 = "https://api.runpod.io/v2"
GQL = "https://api.runpod.io/graphql"
KEY = "verifier-fake-operator-key"
REPLY_CANARY = "VM-REPLY-ENV-CANARY-" + "z9" * 8        # in every fake pod's env, args, cmd, template and error texts
REQUEST_CANARY = "VM-REQUEST-ENV-CANARY-" + "w4" * 8    # in every env value a create sends and in ssh/key.pub
HOST = "olmo2-7b-0-1"
MODULES = ("rules_78b", "stage1_rules", "budget", "host", "secret_scan", "account")


def new_kit(tag: str, family: str = "olmo2-7b", hosts=None, cap_hours: float = 8.5) -> pathlib.Path:
    """A new working copy S/w/<tag>/tmp/family-probe-s78-<family>-0 with a plan.json written by hand."""
    base = S / "w" / (tag + os.environ.get("VM_TEETH", ""))
    if base.exists():
        shutil.rmtree(base)
    kit = base / "tmp" / f"family-probe-s78-{family}-0"
    shutil.copytree(KIT_SRC, kit, ignore=shutil.ignore_patterns("__pycache__", "tests", "packed-*"))
    hosts = hosts or [HOST]
    (kit / "plan.json").write_text(json.dumps({"hosts": {h: {"cap_hours": cap_hours, "container_disk_gb": 60,
                                                             "volume_gb": 50} for h in hosts}}))
    (kit / "ssh").mkdir(exist_ok=True)
    (kit / "ssh" / "key.pub").write_text("ssh-ed25519 synthetic " + REQUEST_CANARY + "\n")
    return kit


def load(kit: pathlib.Path):
    """(host, budget) imported fresh from ``kit``."""
    for name in MODULES:
        sys.modules.pop(name, None)
    sys.path[:] = [p for p in sys.path if "family-probe-" not in p and "stage1-78b" not in p and "stage1-olmo" not in p
                   and "gate-b-olmo" not in p]
    sys.path.insert(0, str(kit))
    import host
    import budget
    assert pathlib.Path(host.__file__).parent == kit and pathlib.Path(budget.__file__).parent == kit
    return host, budget


def pod(pod_id="pod-a", name="some-pod", status="RUNNING", cost=2.19, **change) -> dict:
    """A v2 pod object with the key names of the live reply of 28 Nov (the lead's record), a canary in env, args, cmd."""
    running = status == "RUNNING"
    p = {"actions": ["stop", "restart", "terminate"] if running else ["start", "terminate"],
         "args": "echo " + REPLY_CANARY, "cloud": "SECURE", "cmd": ["bash", "-c", "echo " + REPLY_CANARY],
         "cost": cost, "createdAt": "2026-11-24T11:50:00.000Z", "cudaVersion": "12.8", "dataCenterId": "US-KS-2",
         "disk": 60, "env": {"PUBLIC_KEY": REPLY_CANARY, "POD_TIMER_B64_00": REPLY_CANARY},
         "globalNetworking": {"enabled": False},
         "gpu": {"count": 1, "id": "NVIDIA A100-SXM4-80GB", "memory": 250, "vcpuCount": 16},
         "id": pod_id, "image": "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404", "locked": False,
         "mounts": {"persistent": {"size": 20, "path": "/workspace"}}, "name": name, "ports": ["22/tcp"],
         "registry": None, "runtime": None,
         "ssh": {"direct": {"host": "203.0.113.50", "port": 40122, "username": "root", "command": "ssh"} if running
                 else None, "proxy": None},
         "startedAt": "2026-11-24T11:54:34.337Z", "status": status, "tags": [],
         "template": {"env": {"X": REPLY_CANARY}}}
    p.update(change)
    return {k: v for k, v in p.items() if v is not ...}


class Response:
    def __init__(self, status: int, data: bytes):
        self.status, self._data = status, data

    def read(self):
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class Fake:
    """REST v2 and GraphQL. ``script[kind]`` is a list of forced outcomes used in order: (status, object-or-bytes), an
    exception instance to raise, or None for the usual reply. kinds: list, create, read, action, graphql.
    ``stop_to``: the status a stop action leaves (or a function pod -> status); ``stop_code``: function pod -> the
    action's status code (default: v2's rule, 409 unless the pod's status allows stop)."""

    def __init__(self, pods=(), page_size=1000, balance=100.0, stop_to="EXITED", create_reply=None, v2_rule=True):
        self.pods = [dict(p) for p in pods]
        self.page_size, self.balance, self.stop_to, self.create_reply, self.v2_rule = page_size, balance, stop_to, create_reply, v2_rule
        self.calls, self.kinds, self.script, self.slept = [], [], {}, []
        self.at_create = None
        self.on_call = None
        self.events = []

    def install(self, host=None):
        urllib.request.urlopen = self.urlopen
        import os
        os.environ["RUNPOD_OPERATOR_API_KEY"] = KEY
        if host is not None:
            host.SLEEP = lambda s: (self.slept.append(s), self.events.append(("sleep", s)))[0]
        return self

    def sent(self, kind):
        return [c for c, k in zip(self.calls, self.kinds) if k == kind]

    def find(self, pod_id):
        return next((p for p in self.pods if p.get("id") == pod_id), None)

    def urlopen(self, request, timeout=None):
        url, method = request.full_url, request.get_method()
        assert request.get_header("Authorization") == "Bearer " + KEY, "wrong Authorization header"
        body = json.loads(request.data) if request.data else None
        if url == GQL:
            kind = "graphql"
            path = url
        else:
            assert url.startswith(V2 + "/"), f"not a REST v2 URL: {url}"
            path = url[len(V2):]
            route, _, query = path.partition("?")
            one, act = re.fullmatch(r"/pods/([^/?]+)", route), re.fullmatch(r"/pods/([^/?]+)/action", route)
            kind = ("list" if (method, route) == ("GET", "/pods") else "create" if (method, route) == ("POST", "/pods")
                    else "read" if method == "GET" and one else "action" if method == "POST" and act else None)
            assert kind, f"a call the kit should never make: {method} {path}"
        self.calls.append((method, path, body))
        self.kinds.append(kind)
        self.events.append((kind, method, path))
        if kind == "create" and self.at_create:
            self.at_create(body)
        if self.on_call:
            self.on_call(kind, method, path, body)
        queue = self.script.get(kind) or []
        forced = queue.pop(0) if queue else None
        if isinstance(forced, BaseException):
            raise forced
        if forced is not None:
            status, reply = forced
        else:
            status, reply = self.usual(kind, method, path, body)
        data = reply if isinstance(reply, bytes) else (b"" if reply is None else json.dumps(reply).encode())
        if status >= 400:
            raise urllib.error.HTTPError(url, status, "synthetic", None, io.BytesIO(data))
        return Response(status, data)

    def usual(self, kind, method, path, body):
        if kind == "graphql":
            return 200, {"data": {"myself": {"clientBalance": self.balance, "currentSpendPerHr": 0.021, "spendLimit": 80}}}
        route, _, query = path.partition("?")
        params = urllib.parse.parse_qs(query, keep_blank_values=True)
        if kind == "list":
            assert set(params) <= {"includeClusterPods", "cursor", "limit"}, params
            include = params.get("includeClusterPods", ["false"]) == ["true"]
            visible = [p for p in self.pods if include or not p.get("cluster")]
            limit = int(params.get("limit", ["1000"])[0])
            assert 1 <= limit <= 1000
            size = min(limit, self.page_size)
            start = 0
            if "cursor" in params:
                m = re.fullmatch(r"c=(\d+)&/\+(true|false)\|(\d+)", params["cursor"][0])
                if not m or m.group(2) != str(include).lower() or int(m.group(3)) != limit:
                    return 422, {"title": "Unprocessable Entity", "status": 422, "detail": "foreign cursor " + REPLY_CANARY}
                start = int(m.group(1))
            end = start + size
            more = end < len(visible)
            return 200, {"pagination": {"hasNextPage": more, "nextCursor": f"c={end}&/+{str(include).lower()}|{limit}" if more else None},
                         "pods": visible[start:end]}
        if kind == "create":
            if self.create_reply is not None:
                return self.create_reply(self, body)
            p = pod("pod-new", body["name"], "PROVISIONING", cost=2.19)
            self.pods.append(p)
            return 201, p
        pod_id = re.fullmatch(r"/pods/([^/?]+)(/action)?", route).group(1)
        p = self.find(pod_id)
        if p is None:
            return 404, {"title": "Not Found", "status": 404, "detail": "no pod " + REPLY_CANARY}
        if kind == "action":
            if body != {"action": "stop"}:
                return 422, {"title": "Unprocessable Entity", "status": 422, "detail": "bad action"}
            if self.v2_rule and p.get("status") not in ("RUNNING", "PROVISIONING", "STARTING"):
                return 409, {"title": "Conflict", "status": 409, "detail": "not valid for this status " + REPLY_CANARY}
            new = self.stop_to(p) if callable(self.stop_to) else self.stop_to
            p.update(status=new)
            return 200, p
        return 200, p


def timer_settings(host, seen: dict, cap_stop="2026-11-29T20:00:00+00:00"):
    """Replace host.py's one child (the stop timer's settings): every env value holds the request canary."""
    import subprocess
    import types

    def run(args, **kwargs):
        seen["args"] = list(args)
        seen["child_env_names"] = sorted(kwargs.get("env") or {})
        out = pathlib.Path(args[args.index("--out") + 1])
        out.write_text(json.dumps({"env": {"POD_TIMER_CAP_MINUTES": "510 " + REQUEST_CANARY,
                                           "POD_TIMER_B64_00": REQUEST_CANARY,
                                           "POD_TIMER_STATE_DIR": "/workspace/.pod-timer/" + REQUEST_CANARY},
                                   "docker_start_cmd": ["bash", "-c", "exec sleep infinity"],
                                   "cap_stop_utc": cap_stop}))
        return subprocess.CompletedProcess(args, 0)
    host.subprocess = types.SimpleNamespace(run=run, DEVNULL=subprocess.DEVNULL)


def files_holding(root: pathlib.Path, text: str) -> list:
    needle = text.encode()
    return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and needle in p.read_bytes())


def tree(root: pathlib.Path) -> list:
    return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())


class Cases:
    def __init__(self, name):
        self.name, self.rows = name, []

    def check(self, label, ok, detail=""):
        self.rows.append({"case": label, "ok": bool(ok), "detail": detail})
        if not ok:
            print(f"  FAIL {label}: {detail}")

    def done(self, out: pathlib.Path) -> int:
        bad = [r for r in self.rows if not r["ok"]]
        if os.environ.get("VM_TEETH"):          # a teeth run never overwrites a real result file
            out = out.with_name(out.stem + "-teeth-" + os.environ["VM_TEETH"] + ".json")
        out.write_text(json.dumps({"probe": self.name, "cases": len(self.rows), "failed": len(bad), "rows": self.rows},
                                  indent=1, default=repr) + "\n")
        print(f"{self.name}: {len(self.rows)} cases, {len(bad)} failed -> {out}")
        return 1 if bad else 0
