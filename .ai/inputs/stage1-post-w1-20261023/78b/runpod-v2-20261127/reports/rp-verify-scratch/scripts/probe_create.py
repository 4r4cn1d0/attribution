"""Verifier's create probe: the body host.py create sends, built from the REAL stop-timer settings (made offline by
experiments.durability pod-timer-settings), for one kit copy (v1 at 5469c6a, or v2 in the worktree).

    PY -B probe_create.py KIT_COPY SETTINGS.json SPEC.json|- OUT.json

Prints and writes a summary WITHOUT env values (names, types, lengths and SHA-256 only) and without the command text
(its SHA-256, length and form). No network: the API is a fake behind host.py's urlopen.
"""
import contextlib, hashlib, io, json, os, pathlib, shutil, sys, types, urllib.error, urllib.parse, urllib.request

KIT, SETTINGS, SPEC, OUT = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]), sys.argv[3], pathlib.Path(sys.argv[4])
sys.path.insert(0, str(KIT))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
import host  # noqa: E402

HOST = "olmo2-7b-0-1"
shutil.rmtree(KIT / "hosts", ignore_errors=True)
(KIT / "plan.json").write_text(json.dumps({"hosts": {HOST: {"cap_hours": 8.5, "container_disk_gb": 60, "volume_gb": 50}}}))
(KIT / "ssh").mkdir(exist_ok=True)
PUBKEY = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIverifierSyntheticKeyNotARealOne0000000000 verifier@probe"
(KIT / "ssh" / "key.pub").write_text(PUBKEY + "\n")
settings = json.loads(SETTINGS.read_text())
calls = []


class Resp:
    def __init__(self, status, data):
        self.status, self._d = status, data
    def read(self):
        return self._d
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False


def urlopen(request, timeout=None):
    url, method = request.full_url, request.get_method()
    body = json.loads(request.data) if request.data else None
    calls.append((method, url, body))
    v2 = url.startswith("https://api.runpod.io/v2/")
    if method == "GET":
        return Resp(200, json.dumps({"pods": [], "pagination": {"nextCursor": None, "hasNextPage": False}} if v2 else []).encode())
    if v2:
        reply = {"id": "podv2", "name": body["name"], "status": "PROVISIONING", "cost": 1.79, "env": body["env"],
                 "cmd": body.get("cmd"), "args": json.dumps({"cmd": body.get("cmd")}), "disk": body["disk"],
                 "mounts": body["mounts"], "gpu": {**body["gpu"], "vcpuCount": 16, "memory": 117}, "runtime": None,
                 "ssh": {"proxy": None, "direct": None}, "startedAt": None}
    else:
        reply = {"id": "podv1", "name": body["name"], "desiredStatus": "RUNNING", "costPerHr": 1.79, "env": body["env"]}
    return Resp(201, json.dumps(reply).encode())


host.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=urlopen),
                                    error=urllib.error, parse=urllib.parse)
real_run = host.subprocess.run


def timer_settings(args, **kwargs):
    out = pathlib.Path(args[args.index("--out") + 1])
    assert args[args.index("--cap-minutes") + 1] == "510", args
    assert args[1:5] == ["-m", "experiments.durability", "pod-timer-settings", "--state-dir"], args[1:5]
    out.write_text(json.dumps(settings))
    return types.SimpleNamespace(returncode=0)


host.subprocess = types.SimpleNamespace(run=timer_settings, DEVNULL=-3)
printed = io.StringIO()
with contextlib.redirect_stdout(printed), contextlib.redirect_stderr(printed):
    sys.argv = ["host.py", "create", HOST]
    code = host.main()
(method, url, body), = [c for c in calls if c[0] == "POST"]
env = body["env"]
cmd_key = "cmd" if "cmd" in body else "dockerStartCmd"
cmd = body[cmd_key]
canon = lambda o: hashlib.sha256(json.dumps(o, sort_keys=True, separators=(",", ":")).encode()).hexdigest()  # noqa: E731
summary = {"kit": str(KIT), "exit": code, "post_url": url, "list_urls": sorted({u for m, u, _ in calls if m == "GET"}),
           "body_keys": sorted(body), "body_without_env_and_cmd": {k: v for k, v in body.items() if k not in ("env", cmd_key)},
           "cmd_key": cmd_key, "cmd_form": [type(a).__name__ for a in cmd] if isinstance(cmd, list) else type(cmd).__name__,
           "cmd_first_two": cmd[:2] if isinstance(cmd, list) else None, "cmd_sha256": canon(cmd),
           "cmd_equals_settings_docker_start_cmd": cmd == settings["docker_start_cmd"],
           "env_names": sorted(env), "env_value_types": sorted({type(v).__name__ for v in env.values()}),
           "env_value_lengths": {k: len(v) if isinstance(v, str) else None for k, v in sorted(env.items())},
           "env_sha256": canon(env), "env_is_settings_env_plus_three": env == {**settings["env"], "PUBLIC_KEY": PUBKEY,
                                                                                 "CUBLAS_WORKSPACE_CONFIG": ":4096:8",
                                                                                 "TOKENIZERS_PARALLELISM": "false"},
           "body_bytes": len(json.dumps(body).encode()), "body_bytes_compact": len(json.dumps(body, separators=(",", ":")).encode())}
if SPEC != "-":
    import v2schema
    spec = json.loads(pathlib.Path(SPEC).read_text())
    summary["spec_errors_CreatePodRequest"] = v2schema.errors_of(body, "CreatePodRequest", spec)
    # the reader has teeth on this very body: each v1 key is refused, name/image are required
    teeth = {}
    for key in ("imageName", "gpuTypeIds", "gpuCount", "cloudType", "interruptible", "containerDiskInGb", "volumeInGb",
                "volumeMountPath", "supportPublicIp", "dockerStartCmd", "dockerEntrypoint", "bogus"):
        teeth[key] = v2schema.errors_of({**body, key: 1}, "CreatePodRequest", spec)
    teeth["no name"] = v2schema.errors_of({k: v for k, v in body.items() if k != "name"}, "CreatePodRequest", spec)
    teeth["no image"] = v2schema.errors_of({k: v for k, v in body.items() if k != "image"}, "CreatePodRequest", spec)
    teeth["gpu without id"] = v2schema.errors_of({**body, "gpu": {"count": 1}}, "CreatePodRequest", spec)
    teeth["gpu extra key"] = v2schema.errors_of({**body, "gpu": {"id": "x", "count": 1, "gpuCount": 1}}, "CreatePodRequest", spec)
    teeth["persistent without path"] = v2schema.errors_of({**body, "mounts": {"persistent": {"size": 50}}}, "CreatePodRequest", spec)
    teeth["persistent size 9"] = v2schema.errors_of({**body, "mounts": {"persistent": {"size": 9, "path": "/workspace"}}}, "CreatePodRequest", spec)
    teeth["mounts extra key"] = v2schema.errors_of({**body, "mounts": {"persistent": {"size": 50, "path": "/w"}, "volume": 1}}, "CreatePodRequest", spec)
    teeth["env int value"] = v2schema.errors_of({**body, "env": {"A": 1}}, "CreatePodRequest", spec)
    teeth["cmd string"] = v2schema.errors_of({**body, "cmd": "bash -c x"}, "CreatePodRequest", spec)
    teeth["cloud ALL"] = v2schema.errors_of({**body, "cloud": "ALL"}, "CreatePodRequest", spec)
    summary["reader_teeth_all_refused"] = all(teeth.values())
    summary["reader_teeth_not_refused"] = sorted(k for k, v in teeth.items() if not v)
    summary["stop_action_errors"] = v2schema.errors_of(dict(getattr(host, "STOP_ACTION", {})), "PodActionRequest", spec)
# what was saved and printed: no env value, no key
long_values = {k: v for k, v in env.items() if isinstance(v, str) and len(v) >= 12}
leaks = []
for path in sorted((KIT / "hosts").rglob("*")):
    if path.is_file():
        text = path.read_text(errors="replace")
        for k, v in long_values.items():
            if v in text or json.dumps(v)[1:-1] in text:
                leaks.append((str(path.relative_to(KIT)), k))
summary["files_saved"] = sorted(str(p.relative_to(KIT)) for p in (KIT / "hosts").rglob("*") if p.is_file())
summary["files_holding_an_env_value"] = leaks
out = printed.getvalue()
summary["printed_holds_env_value"] = sorted(k for k, v in long_values.items() if v in out or json.dumps(v)[1:-1] in out)
summary["printed_holds_key"] = "verifier-fake-key" in out
summary["printed_keys"] = sorted(json.loads(out)) if out.strip().startswith("{") else out[:200]
intent = json.loads((KIT / "hosts" / HOST / "create-intent.json").read_text())
summary["intent_keys"] = sorted(intent)
summary["intent_request_without_env_keys"] = sorted(intent["request_without_env"])
summary["pod_json"] = {k: v for k, v in json.loads((KIT / "hosts" / HOST / "pod.json").read_text()).items()}
summary["create_result"] = json.loads((KIT / "hosts" / HOST / "create-result.json").read_text())
shutil.rmtree(KIT / "hosts", ignore_errors=True)
(KIT / "plan.json").unlink()
shutil.rmtree(KIT / "ssh", ignore_errors=True)
OUT.write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
print(json.dumps(summary, indent=1, sort_keys=True))
