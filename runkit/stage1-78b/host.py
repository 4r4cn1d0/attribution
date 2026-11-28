"""Administrative host tool for one 7-8B host (no experiment logic; the stage-1 kit's host.py, itself from
runkit/family-probe/host.py, with the gated download and the OLMo 3 kit's pull-states brought back; K3 of T4).

The stage-1 kit's changes kept: PULL_ITEMS hold the anchor output (anchor-*), the jobs' engine job files, the
diagnostics and Gate C outputs (round1 holds the attributes unit; gatec/), deferral.json, the pod-side environment
records (BUNDLE-CHECKED.json, pip-version.txt) and the per-job JOB-DONE records (job-done/). K3 adds the gated
download's receipt folders (gated-download-*, gated-download-receipt.json: Llama-3.1-8B's policy is a gated repository).

    host.py create HOST        one A100-SXM4-80GB pod with the in-pod stop timer (the host's cap); refuses a second
    host.py reconcile HOST     stop an untracked pod of this host's name, else archive the earlier attempt's records
    host.py get HOST           refresh the pod record (status, connection)
    host.py ssh HOST 'CMD'     run a command on the pod
    host.py send HOST LOCAL REMOTE SHA256   copy a file to the pod and check its SHA-256 there
    host.py fetch HOST REMOTE LOCAL         copy one file from the pod (used for small records)
    host.py pull HOST          copy the run outputs and receipts back, as a tar, into retrieved/HOST/
    host.py pull-states HOST CHECKPOINT   the OLMo 3 state rule (KD5): copy every unit's saved state of CHECKPOINT
                                  (round1/*/states/CHECKPOINT/: the adapter, the optimizer moments and the RNG files)
                                  as a tar into retrieved/HOST/; states_tool.py check verifies it against each unit's
                                  COMPLETE.json. The finisher runs it before its stop (a stopped pod has no SSH
                                  address); an archive without a file is refused and not kept. This kit has no delete
                                  command: a delete waits for a verified backup and the user's yes by pod name.
    host.py gated-download HOST   (stdin: the HF token, one line) run the gated download on the pod: the token goes to
                                  ssh's stdin and from there to download_models_stage1.py --gated --token-stdin under
                                  process_receipt.py (gated-download-STAMP/); never an argument, a file, a log or the
                                  environment. Records hosts/HOST/gated-download.json {ok, exit, attempt} only.
    host.py stop HOST          stop the pod (never terminate or delete): retried, then confirmed by reading the pod until
                               its status is EXITED; exit 1 when that cannot be confirmed (review fix 10)
    host.py extend-cap HOST SECONDS   the only way to move the pod's stop: an extension first passes budget.py check for
                                  the added hours at the planning price ([D20]); writes hosts/HOST/cap-override.json

Review fixes (8 October): a create whose reply fails, or a pod with this host's name and no pod.json, is an orphan:
it is stopped, recorded in hosts/HOST/orphans.jsonl with its stop's ``confirmed`` (the exit text says for how many of
the pods the stop was confirmed: v2 refuses the stop of a pod in ERROR), and the next try uses a new name suffix; an earlier
attempt's intent is archived only after the pod listing shows no pod with this host's name; extend-cap holds
budget.lock() from its check through the override. Each gated download has its own receipt folder (review fix 7).

The creation limit (the user, 9 Oct 2026 15:29 UTC, FOCUS): a pod priced above $10/h, or without a finite numeric
price, is stopped at once (an integer too large for a float is refused too: the OLMo 3 kit's fix); the budget guard
plans at stage1_rules.PLANNING_PRICE_USD ($1.85/h). A price that is not above 0 is no price either (R-92, 28 Nov 2026):
price_allowed() and budget.counted_price() share one rule for what a price is.

The RunPod key comes from RUNPOD_OPERATOR_API_KEY (the user's secrets file) and goes only into the
Authorization header. Records are written per host under hosts/HOST/ without secrets.
Adapted from tmp/study-v2-20261004/host.py (4 October run).

RunPod REST v2 (the lead's ruling R-91, 27 Nov 2026: REST v1's host name no longer resolves). Every call goes to
https://api.runpod.io/v2 through api(); the account balance stays on GraphQL (budget.py; R-91: it works, and it is the
guard's tested path). REST v2 has a balance route too (GET /billing/balance and GET /account/limits, measured on
28 Nov 2026): it is the fallback if GraphQL stops working, and the kit does not call it.
The kit's records (pod.json, pod-latest.json, create-result.json, orphans.jsonl, stops.jsonl) keep their keys: SAFE
names THE KIT'S RECORD FIELDS, not RunPod's field names. record_of() is the one place a v2 pod object is read:

    record key          from the v2 pod object
    id, name, gpu       the same keys, as they are (gpu is v2's {id, count, vcpuCount, memory})
    desiredStatus       status (PROVISIONING, STARTING, RUNNING, EXITED, ERROR, TERMINATED; any other value is kept)
    costPerHr           cost (the hourly compute price in USD; the price guard and the budget read this key)
    publicIp            the ip of the runtime.ports[] item with private 22 and type tcp; without one, and only while the
    portMappings        status is RUNNING, ssh.direct's host. portMappings is {"22": that item's public port} (or
                        ssh.direct's port), else None (then connection() refuses: no SSH address yet). The v2
                        file says a pod starts as PROVISIONING, then STARTING, and that ssh.direct can stay on a
                        stopped pod (so ssh.direct is read only while RUNNING). The account's last create (24 Nov
                        2026, over REST v2) showed more (R-93, VR-4): the 201 reply said RUNNING at once, port 22
                        came about 33 s later, and an EXITED pod still listed its runtime port for some seconds.
                        runtime.ports is read in EVERY status, so a stopped pod's record can keep its last address,
                        as the v1 records did; host.py ssh to it then ends in ssh's 15 s connection timeout, not in
                        a refusal.
    volumeInGb          mounts.persistent.size
    containerDiskInGb   disk
    lastStartedAt       startedAt
    machineId           None: v2 gives no host identity (only dataCenterId, which the kit does not record)
    lastStatusChange    None: v2 has no such field

Nothing else of a reply is kept: a pod object's env (the stop timer's script and the kit's public key), args, cmd and
every other field never reach a file or a printout, and a failed call keeps its status code and the NAMES of the v2
error fields only (title, status, detail, errors, code), never their text. Calls: create is POST /pods (create_body()),
read is GET /pods/ID, stop is POST /pods/ID/action {"action": "stop"} (then reads until EXITED; never terminate, never
DELETE), the listing is GET /pods with includeClusterPods=true and limit=100 (LIST_PAGE_SIZE), followed over
pagination.nextCursor to the last page (pods_listing(): the orphan check here and budget.py read it through
list_pods(), account.py calls it directly). A
reply that is cut short (http.client's IncompleteRead) counts as no reply (status 0), as a timeout does.

RunPod's inventory scanner (rp_api_inventory.py) reads a bare "/pods" path and the kit's record keys as REST v1. The
comments that begin "rp-migrate:" in this file mark those lines for it: the paths are joined to REST (the v2 base), and
the keys are the kit's own.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import http.client
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import budget  # noqa: E402
import stage1_rules as rules  # noqa: E402
import secret_scan  # noqa: E402

ROOT = HERE.parents[1]
PLAN = HERE / "plan.json"
REST = "https://api.runpod.io/v2"       # R-91: the one REST transport (v1's host name is gone; there is no rollback flag)
ERROR_FIELDS = ("title", "status", "detail", "errors", "code")   # the v2 error reply's fields: names are kept, never values
LIST_PAGE_SIZE = 100                    # v2's `limit` (1-1000; its default is 1000): a kit pod's listing entry holds its
#                                         stop timer's env (about 12 kB), and a reply over v2's size cap answers 413
LIST_PAGES_MAX = 50                     # the listing refuses past this many pages (50 pages of LIST_PAGE_SIZE pods)
GPU = "NVIDIA A100-SXM4-80GB"
IMAGE = "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404"
PLANNING_PRICE = rules.PLANNING_PRICE_USD  # [D20]: extend-cap's guard price
MAX_PRICE = rules.MAX_PRICE_USD            # [D20] as amended (the user, rev. 17): create refuses above $10.00/h
REMOTE_ROOT = "/workspace/attribution-headroom"
# Addendum §29 point 2 (stage-1 kit gap 1): every folder a stage-1 job writes a unit to is pulled. The job runner writes
# units to round1/ (arms, regenerations), rescore/ (LN-15e's retrains and re-scores) and cert/ (C1-C3), and job-I/
# (B10's units, O-ext and unit-free outputs, ledgers), job files to jobs/, records to job-done/, JOB-DONE.json and
# deferral.json (tests: every path the runner records lies under this list). pull-light leaves out *.safetensors.
PULL_ITEMS = ("round1 rescore cert job-* jobs anchor-* gatec cuda-preflight-* "
              "preflight-process-* preflight-outer worker-bootstrap-process-001 setup-001 BOOTSTRAP-READY.json "
              "BUNDLE-CHECKED.json pip-version.txt PREFLIGHT-DONE.json JOB-DONE.json deferral.json "
              "model-download-receipt.json gated-download-* gated-download-receipt.json environment-linux.lock")
STATE_CHECKPOINTS = ("init", "q", "e1")   # the states a unit saves (the engine's states/<checkpoint>/; KD5 pulls e1)
STOP_TRIES, CONFIRM_TRIES = 5, 12
SLEEP = time.sleep                  # replaced in tests


def clean_env() -> dict:
    """This process's environment without any token variable (for every child process; review fix 5)."""
    return secret_scan.scrubbed(os.environ, rules.TOKEN_ENV_NAMES)


# The keys of the kit's pod record (pod.json, pod-latest.json, create-result.json). They are THE KIT'S RECORD FIELDS,
# kept from the REST v1 time so that every reader of those files is unchanged; record_of() fills them from a v2 pod.
# rp-migrate: ignore start (the kit's record keys, not API fields)
SAFE = ("id", "name", "desiredStatus", "costPerHr", "machineId", "lastStartedAt", "lastStatusChange", "publicIp",
        "portMappings", "gpu", "volumeInGb", "containerDiskInGb")
# rp-migrate: ignore end


class Failure(dict):
    """What api() returns in place of a reply's body when a call fails. It holds no text of a reply, and it is built in
    three places: twice in api(), {"error": {"fields": [...]}} for an HTTP error and {"error": "<exception class>"}
    without a reply; and once in create(), {"error": "not a created pod"} (a fixed text), for create-result.json when
    the create's status is not 200 or 201 and its reply's body is not a Failure."""


def key() -> str:
    value = os.environ.get("RUNPOD_OPERATOR_API_KEY", "").strip()
    if not value:
        raise SystemExit("RUNPOD_OPERATOR_API_KEY is not set (source the secrets file)")
    return value


def api(method: str, path: str, payload=None):
    request = urllib.request.Request(REST + path, method=method,
                                     data=None if payload is None else json.dumps(payload).encode(),
                                     headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json",
                                              "Accept": "application/json", "User-Agent": "attribution-gate-b"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = response.read()
            return response.status, (json.loads(body) if body else None)
    except urllib.error.HTTPError as exc:    # the status code and the NAMES of the v2 error fields; never the text
        return exc.code, Failure(error={"fields": error_field_names(exc)})
    # A timeout, a dropped link or a reply cut short (http.client.IncompleteRead): no reply (status 0), so a stop's
    # tries go on and a create looks for the pod in the listing.
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:
        return 0, Failure(error=type(exc).__name__)


def error_field_names(exc) -> list[str]:
    """Which of the v2 error fields (ERROR_FIELDS) an HTTP error's body holds. Only these names are returned: an error
    text can repeat parts of the request (a create's request holds env), so no value of it is kept or printed."""
    try:
        body = json.loads(exc.read())
    except (OSError, ValueError, AttributeError, http.client.HTTPException):   # no body, one cut short, or not JSON
        return []
    return [name for name in ERROR_FIELDS if isinstance(body, dict) and name in body]


def is_port(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and 0 < value < 65536


def ssh_address(pod: dict) -> tuple:
    """(ip, public port) of the pod's own port 22 over TCP, or (None, None). First v2's live mapping
    (runtime.ports[]: private 22, type tcp, with an ip and a public port); without one, ssh.direct (the same mapping
    as the API reports it), but only while the status is RUNNING: the v2 specification says ssh.direct can stay on a
    stopped pod. A pod object with neither (the usual form while a pod starts and after it stops) makes
    connection() refuse. runtime.ports is read in every status (R-93, VR-4: no status condition here): a stopped
    pod that still lists its port keeps its last address in the record, as the v1 records did, and ssh to it ends
    in its 15 s connection timeout."""
    runtime = pod.get("runtime")
    ports = runtime.get("ports") if isinstance(runtime, dict) else None
    for item in ports if isinstance(ports, list) else []:
        if (isinstance(item, dict) and is_port(item.get("private")) and item["private"] == 22
                and isinstance(item.get("type"), str) and item["type"].lower() == "tcp"
                and isinstance(item.get("ip"), str) and item["ip"].strip() and is_port(item.get("public"))):
            return item["ip"].strip(), item["public"]
    ssh_block = pod.get("ssh")
    direct = ssh_block.get("direct") if isinstance(ssh_block, dict) else None
    if (pod.get("status") == "RUNNING" and isinstance(direct, dict) and isinstance(direct.get("host"), str)
            and direct["host"].strip() and is_port(direct.get("port"))):
        return direct["host"].strip(), direct["port"]
    return None, None


def record_of(pod) -> dict:
    """THE one mapping from a REST v2 pod object to the kit's pod record (R-91 point 2; the table in this file's
    docstring). The result has exactly the SAFE keys, with their REST v1 meaning; a reply that is not an object gives
    every key as None. No other field of the pod is read, so its env never reaches a record."""
    pod = pod if isinstance(pod, dict) else {}
    mounts = pod.get("mounts")
    persistent = mounts.get("persistent") if isinstance(mounts, dict) else None
    ip, port = ssh_address(pod)
    # rp-migrate: ignore start (the kit's record keys, not API fields)
    return {"id": pod.get("id"), "name": pod.get("name"), "desiredStatus": pod.get("status"),
            "costPerHr": pod.get("cost"), "machineId": None, "lastStartedAt": pod.get("startedAt"),
            "lastStatusChange": None, "publicIp": ip, "portMappings": {"22": port} if port else None,
            "gpu": pod.get("gpu"), "volumeInGb": persistent.get("size") if isinstance(persistent, dict) else None,
            "containerDiskInGb": pod.get("disk")}
    # rp-migrate: ignore end


def pods_listing() -> tuple:
    """(200, every pod of the account as a kit record) or (the failing status, None). GET /pods (v2: the reply is
    {"pods": [...], "pagination": {"nextCursor", "hasNextPage"}}), followed to the last page: the orphan check and the
    budget must see every pod, so a page that is not this form, an item that is not an object, a next page without a
    new cursor or more than LIST_PAGES_MAX pages is a failure, never a shorter list. includeClusterPods=true: v2 leaves
    cluster member pods out by default, and they are pods of this account too. limit=LIST_PAGE_SIZE keeps a page under
    v2's reply size cap (a 413 could only be refused). Both go on EVERY page: a cursor is valid only with the
    parameters that issued it. Measured on 28 Nov 2026 (the lead's read-only call): the live API answers 200 to
    includeClusterPods=true with limit=100 and with limit=1."""
    records, cursor, used = [], None, set()
    for _ in range(LIST_PAGES_MAX):
        query = f"?includeClusterPods=true&limit={LIST_PAGE_SIZE}" + \
            ("" if cursor is None else "&cursor=" + urllib.parse.quote(cursor, safe=""))
        status, body = api("GET", "/pods" + query)          # rp-migrate: ignore (a path under REST, the v2 base)
        pods = body.get("pods") if isinstance(body, dict) and not isinstance(body, Failure) else None
        page = body.get("pagination") if isinstance(body, dict) else None
        if (status != 200 or not isinstance(pods, list) or not all(isinstance(p, dict) for p in pods)
                or not isinstance(page, dict) or not isinstance(page.get("hasNextPage"), bool)):
            return status, None
        records += [record_of(p) for p in pods]
        if not page["hasNextPage"]:
            return 200, records
        cursor = page.get("nextCursor")
        if not isinstance(cursor, str) or not cursor or cursor in used:
            return status, None
        used.add(cursor)
    return 200, None


def list_pods() -> list[dict]:
    """Every pod of the account as a kit record (pods_listing()); a listing that failed or is not complete refuses."""
    status, records = pods_listing()
    if records is None:
        raise SystemExit(f"cannot list pods ({status})")
    return records


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def plan() -> dict:
    return json.loads(PLAN.read_text())


def folder(host: str) -> pathlib.Path:
    if host not in plan()["hosts"]:
        raise SystemExit(f"{host} is not a host of plan.json")
    path = HERE / "hosts" / host
    path.mkdir(parents=True, exist_ok=True)
    return path


def save(path: pathlib.Path, record) -> None:
    path.write_text(json.dumps(record, indent=1, sort_keys=True) + "\n")


def name_of(host: str) -> str:
    """The pod name; a retry after a pod that never came up carries the suffix in hosts/HOST/attempt.txt."""
    suffix_file = HERE / "hosts" / host / "attempt.txt"
    suffix = suffix_file.read_text().strip() if suffix_file.exists() else ""
    return f"{rules.POD_NAME_PREFIX}{host}{suffix}"     # e.g. attribution-s78-olmo2-7b-0-1 (never stage 1's or Gate B's)


def state(host: str) -> dict:
    record = json.loads((folder(host) / "pod.json").read_text())
    if record.get("name") != name_of(host) or not record.get("id"):
        raise SystemExit("the pod record does not belong to this host")
    return record


STOP_ACTION = {"action": "stop"}     # v2's PodActionRequest; the kit sends no other action (never terminate)


def stop_id(pod_id: str) -> dict:
    """Stop one pod by id: retry the stop action, then read the pod until its status is EXITED (never delete). Only
    the exact status EXITED confirms: PROVISIONING, STARTING, RUNNING, ERROR, TERMINATED or a value this kit does not
    know leaves ``confirmed`` False. The result's key ``desiredStatus`` is the kit's record field (v2's status)."""
    attempts, status = 0, None
    for attempt in range(STOP_TRIES):
        attempts = attempt + 1
        status, _ = api("POST", f"/pods/{pod_id}/action", dict(STOP_ACTION))
        if status in (200, 201, 204):
            break
        SLEEP(min(60, 5 * 2 ** attempt))
    seen = None
    # rp-migrate: ignore start (the kit's record keys, not API fields)
    for _ in range(CONFIRM_TRIES):
        code, pod = api("GET", f"/pods/{pod_id}")
        seen = record_of(pod)["desiredStatus"] if code == 200 and isinstance(pod, dict) else seen
        if seen == "EXITED":
            break
        SLEEP(10)
    return {"utc": now(), "status": status, "attempts": attempts, "desiredStatus": seen, "confirmed": seen == "EXITED"}
    # rp-migrate: ignore end


def named_pods(host: str) -> list[dict]:
    """The kit records of every pod with this host's name, over the whole listing (every page)."""
    return [p for p in list_pods() if p.get("name") == name_of(host)]


def orphan(host: str, pods: list[dict], why: str) -> list[dict]:
    """Stop every pod of this host's name that has no pod.json, record it, and move the host to a new name suffix.
    Returns each pod's stop result (stop_id()), in the order of orphans.jsonl's new lines. Each line is flushed to
    the file when its pod's stop ends (R-93, VM-5): a stop that v2 does not confirm takes up to 255 s of sleeps, and
    a process that ends during a later pod's stop must not lose the earlier pods' lines."""
    root = folder(host)
    stops = []
    with open(root / "orphans.jsonl", "a") as handle:
        for pod in pods:
            stops.append(stop_id(pod["id"]))
            handle.write(json.dumps({"utc": now(), "id": pod.get("id"), "name": pod.get("name"), "why": why,
                                     "stop": stops[-1]}) + "\n")
            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop
    suffix_file = root / "attempt.txt"
    previous = suffix_file.read_text().strip() if suffix_file.exists() else ""
    number = int(previous[2:]) + 1 if previous.startswith("-r") else 2
    suffix_file.write_text(f"-r{number}\n")
    return stops


def stops_text(stops: list[dict]) -> str:
    """What an orphan exit says about its stops (R-92, RX-7): for how many of the pods the stop was confirmed (the
    status EXITED was read). REST v2 refuses the stop of a pod in ERROR (409), so "it was stopped" is said only when
    every stop is confirmed; orphans.jsonl holds each pod's ``confirmed``."""
    confirmed = sum(1 for stop in stops if stop.get("confirmed") is True)
    lead = "it was stopped" if stops and confirmed == len(stops) else "NOT every stop is confirmed"
    return f"{lead}: stop confirmed for {confirmed} of {len(stops)} (orphans.jsonl)"


def archive_attempt(root: pathlib.Path) -> None:
    """Rename an earlier attempt's records (never delete them)."""
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    for name in ("create-intent.json", "create-result.json", "timer-settings.json"):
        if (root / name).exists():
            (root / name).rename(root / f"{name[:-5]}-failed-{stamp}.json")


def reconcile(host: str) -> None:
    """Before a create (and before its budget check): a pod of this host's name without pod.json is stopped and
    recorded; otherwise the earlier attempt's records are archived, so no stale intent is counted twice."""
    root = folder(host)
    if (root / "pod.json").exists():
        raise SystemExit("a pod was already created for this host; reconcile before creating another")
    found = named_pods(host)
    if found:                                    # review fixes 11 and 19: never a second pod; stop the untracked one
        stops = orphan(host, found, "a pod with this host's name exists without pod.json")
        raise SystemExit("a pod with this host's name existed without pod.json: " + stops_text(stops))
    archive_attempt(root)                        # only now: the listing shows no pod with this name


def price_allowed(price) -> bool:
    """[D20] as amended (the user, brief revision 17): a create-time price is accepted when it is a finite number above
    0 and at most MAX_PRICE ($10.00/h); a missing (None), non-numeric, boolean, NaN or infinite costPerHr (the record's
    key: v2's cost), or one above the limit, is refused; so is an integer too large for a float (math.isfinite raises
    OverflowError: the OLMo 3 kit's fix). R-92 (28 Nov 2026, RW-5 choice A): 0 and a negative number are refused too,
    so this guard and budget.counted_price() share one rule for what a price is. Measured: ``cost`` 2.19 on a stopped
    pod (28 Nov) and in the 201 reply and the RUNNING reads of the account's last create (24 Nov 2026, over REST v2);
    2.19 is the catalog's secure price of this GPU. The v2 file says ``cost`` is returned in every status;
    PROVISIONING, STARTING and ERROR are not measured."""
    try:
        return (isinstance(price, (int, float)) and not isinstance(price, bool) and math.isfinite(price)
                and price > 0 and price <= MAX_PRICE)
    except OverflowError:
        return False


def create_body(name: str, sizes: dict, env: dict, start_cmd: list) -> dict:
    """The POST /pods body (v2's CreatePodRequest) from the values the kit always sent: one NVIDIA A100-SXM4-80GB on
    the secure cloud, the container disk, a persistent volume of volume_gb at /workspace, port 22/tcp, the env and the
    start command. v1's dockerStartCmd (an argument list) is v2's ``cmd`` (the container CMD in exec form: the same
    list, so no shell quoting changes the command). v2 has no field for v1's interruptible (a v2 pod is on demand:
    the specification has no spot pod) or supportPublicIp (22/tcp in ``ports`` gives the public mapping)."""
    return {"name": name, "image": IMAGE, "gpu": {"id": GPU, "count": 1}, "cloud": "SECURE",
            "disk": sizes["container_disk_gb"],
            "mounts": {"persistent": {"size": sizes["volume_gb"], "path": "/workspace"}},
            "ports": ["22/tcp"], "env": env, "cmd": start_cmd}


def create(host: str) -> dict:
    root = folder(host)
    cap_hours = plan()["hosts"][host]["cap_hours"]
    reconcile(host)
    settings_path = root / "timer-settings.json"
    subprocess.run([str(ROOT / "tmp/minimal-experiment-20261002/venv/bin/python"), "-m", "experiments.durability",
                    "pod-timer-settings", "--state-dir", "/workspace/.pod-timer", "--cap-minutes", str(int(cap_hours * 60)),
                    "--out", str(settings_path)], cwd=ROOT, check=True, env={**clean_env(), "PYTHONDONTWRITEBYTECODE": "1"},
                   stdout=subprocess.DEVNULL)
    settings = json.loads(settings_path.read_text())
    env = {**settings["env"], "PUBLIC_KEY": (HERE / "ssh/key.pub").read_text().strip(),
           "CUBLAS_WORKSPACE_CONFIG": ":4096:8", "TOKENIZERS_PARALLELISM": "false"}
    sizes = plan()["hosts"][host]
    request = create_body(name_of(host), sizes, env, settings["docker_start_cmd"])
    save(root / "create-intent.json", {"utc": now(), "cap_stop_utc": settings["cap_stop_utc"], "cap_hours": cap_hours,
                                        "request_without_env": {k: v for k, v in request.items() if k != "env"},
                                        "env_names": sorted(env)})
    status, pod = api("POST", "/pods", request)     # rp-migrate: ignore (a path under REST, the v2 base)
    created = record_of(pod)                     # the kit's record of the reply; the reply itself is never saved
    save(root / "create-result.json", {"utc": now(), "status": status,
                                        "pod": created if status in (200, 201) else
                                        (pod if isinstance(pod, Failure) else Failure(error="not a created pod"))})
    if status not in (200, 201) or not isinstance(pod, dict) or not created["id"]:
        for _ in range(3):                       # review fix 11: the pod may exist although the reply failed
            SLEEP(20)
            found = named_pods(host)
            if found:
                stops = orphan(host, found, f"created although the create reply failed ({status})")
                raise SystemExit("the create reply failed but the pod exists: " + stops_text(stops))
        raise SystemExit(f"pod creation failed ({status}); see create-result.json")
    record = {**created, "host": host, "created_utc": now(), "cap_stop_utc": settings["cap_stop_utc"]}
    save(root / "pod.json", record)
    # rp-migrate: ignore start (the kit's record keys, not API fields)
    price = created["costPerHr"]
    if not price_allowed(price):        # [D20] as amended; R-92: a missing or non-finite price, one not above 0 or one over the limit stops the pod at once
        result = stop_id(created["id"])
        save(root / "price-guard-stop.json", {"utc": now(), "costPerHr": price, "stop": result})
        raise SystemExit(f"price {price!r}/h is missing, not finite, not above $0 or above ${MAX_PRICE:.2f}/h; "
                         f"stop confirmed: {result['confirmed']}")
    # rp-migrate: ignore end
    return record


def get(host: str) -> dict:
    record = state(host)
    status, pod = api("GET", f"/pods/{record['id']}")
    if status != 200 or not isinstance(pod, dict) or isinstance(pod, Failure):
        raise SystemExit(f"pod read failed ({status})")
    latest = {**record_of(pod), "utc": now()}
    save(folder(host) / "pod-latest.json", latest)
    return latest


def connection(host: str) -> tuple[str, int]:
    latest = get(host)
    ip, ports = latest.get("publicIp"), latest.get("portMappings") or {}     # rp-migrate: ignore (the kit's record keys, not API fields)
    port = ports.get("22") if isinstance(ports, dict) else None
    if not ip or not port:
        raise SystemExit("no SSH address yet (the pod may still be starting)")
    return ip, int(port)


def ssh_base(host: str) -> list[str]:
    ip, port = connection(host)
    return ["-F", "/dev/null", "-i", str(HERE / "ssh/key"), "-o", "IdentitiesOnly=yes", "-o", "StrictHostKeyChecking=accept-new",
            "-o", f"UserKnownHostsFile={folder(host) / 'known_hosts'}", "-o", "BatchMode=yes", "-o", "ForwardAgent=no",
            "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=4", "-p", str(port),
            f"root@{ip}"]


def ssh(host: str, command: str) -> int:
    return subprocess.run(["ssh", *ssh_base(host), command]).returncode


def _scp_opts(base: list[str]) -> tuple[list[str], str, str]:
    port, target = base[base.index("-p") + 1], base[-1]
    return [a for a in base[:-1] if a not in ("-p", port)], port, target


def send(host: str, local: str, remote: str, sha256: str) -> int:
    path = pathlib.Path(local).resolve()
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha256:
        raise SystemExit("the local file does not have the given SHA-256")
    if not re.fullmatch(r"/workspace/attribution-headroom/[A-Za-z0-9._/-]+", remote) or ".." in remote:
        raise SystemExit("remote path must be a plain path under the run folder")
    base = ssh_base(host)
    opts, port, target = _scp_opts(base)
    if subprocess.run(["ssh", *base, f"mkdir -p {REMOTE_ROOT} $(dirname {remote})"]).returncode:
        return 1
    if subprocess.run(["scp", *opts, "-P", port, str(path), f"{target}:{remote}"]).returncode:
        return 1
    check = f"test \"$(sha256sum {remote} | cut -c1-64)\" = {sha256}"
    return subprocess.run(["ssh", *base, check]).returncode


def fetch(host: str, remote: str, local: str) -> int:
    if not re.fullmatch(r"/workspace/attribution-headroom/[A-Za-z0-9._/-]+", remote) or ".." in remote:
        raise SystemExit("remote path must be a plain path under the run folder")
    base = ssh_base(host)
    opts, port, target = _scp_opts(base)
    pathlib.Path(local).parent.mkdir(parents=True, exist_ok=True)
    return subprocess.run(["scp", *opts, "-P", port, f"{target}:{remote}", local]).returncode


def pull(host: str, light: bool = False) -> int:
    """A complete tar of the run outputs and receipts, kept only if the transfer finished. ``light`` leaves out
    every .safetensors file (the saved model states stay on the pod's volume)."""
    out = HERE / "retrieved" / host
    out.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    part, final = out / f"pull-{stamp}.tar.part", out / f"pull-{stamp}.tar"
    exclude = "--exclude='*.safetensors' " if light else ""
    remote = f"cd {REMOTE_ROOT} && ls -d {PULL_ITEMS} 2>/dev/null | tar -cf - {exclude}-T -"
    with open(part, "wb") as handle:
        code = subprocess.run(["ssh", *ssh_base(host), remote], stdout=handle).returncode
    if code != 0 or part.stat().st_size == 0:
        part.unlink(missing_ok=True)
        return code or 1
    part.rename(final)
    digest = hashlib.sha256(final.read_bytes()).hexdigest()
    with open(out / "pulls.jsonl", "a") as handle:
        handle.write(json.dumps({"utc": now(), "file": final.name, "bytes": final.stat().st_size, "sha256": digest}) + "\n")
    return 0


def tar_file_count(path: pathlib.Path) -> int:
    """The regular files in a tar; -1 when it cannot be read (GNU tar writes a 10 KiB archive of zero blocks for an
    empty -T list, which tarfile refuses as an empty file)."""
    try:
        with tarfile.open(path) as archive:
            return sum(1 for member in archive.getmembers() if member.isfile())
    except tarfile.TarError:
        return -1


def pull_states(host: str, checkpoint: str) -> int:
    """The state rule's copy (KD5; the OLMo 3 kit's host.py): a tar of every unit's states/CHECKPOINT/ folder
    (round1/*/states/CHECKPOINT), kept only if the transfer finished and the archive holds at least one file, recorded
    in retrieved/HOST/pulls.jsonl with its SHA-256 and kind, and printed as one JSON line (the finisher reads it). By
    hand it needs a pod with an SSH address."""
    if checkpoint not in STATE_CHECKPOINTS:
        raise SystemExit(f"checkpoint must be one of {', '.join(STATE_CHECKPOINTS)}")
    out = HERE / "retrieved" / host
    out.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    part, final = out / f"states-{checkpoint}-{stamp}.tar.part", out / f"states-{checkpoint}-{stamp}.tar"
    remote = f"cd {REMOTE_ROOT} && ls -d round1/*/states/{checkpoint} 2>/dev/null | tar -cf - -T -"
    with open(part, "wb") as handle:
        code = subprocess.run(["ssh", *ssh_base(host), remote], stdout=handle).returncode
    if code != 0 or part.stat().st_size == 0:
        part.unlink(missing_ok=True)
        return code or 1
    if tar_file_count(part) < 1:                 # an empty -T list still gives an archive; never keep it
        part.unlink(missing_ok=True)
        print(f"{host}: no file under round1/*/states/{checkpoint} came back (an empty or unreadable archive): refused",
              file=sys.stderr)
        return 1
    part.rename(final)
    digest = hashlib.sha256(final.read_bytes()).hexdigest()
    with open(out / "pulls.jsonl", "a") as handle:
        handle.write(json.dumps({"utc": now(), "file": final.name, "bytes": final.stat().st_size, "sha256": digest,
                                 "kind": f"states {checkpoint}"}) + "\n")
    print(json.dumps({"file": final.name, "bytes": final.stat().st_size, "sha256": digest}))
    return 0


def stop(host: str) -> dict:
    record = state(host)
    result = stop_id(record["id"])
    with open(folder(host) / "stops.jsonl", "a") as handle:
        handle.write(json.dumps(result) + "\n")
    return result


def gated_command(stamp: str, with_base: bool = False) -> str:
    """The pod-side gated download under its own receipt folder (one per attempt): the token is read from stdin by
    download_models_stage1.py --gated --token-stdin; nothing in this command line names it. R3 K3 (R-71): a Safe LoRA
    host's run takes --with-base (Llama's gated base at its pinned revision)."""
    if not re.fullmatch(r"[0-9TZ]{16}", stamp):
        raise ValueError("bad stamp")
    return (f"cd {REMOTE_ROOT} && python3 process_receipt.py --out gated-download-{stamp} -- "
            "venv/bin/python download_models_stage1.py --gated --token-stdin" + (" --with-base" if with_base else ""))


def runs_safe_lora(host: str) -> bool:
    """Whether plan.json's host runs a safe_lora job (R-71: its downloads take the base model); False without a plan."""
    if not PLAN.is_file():
        return False
    h = (json.loads(PLAN.read_text()).get("hosts") or {}).get(host) or {}
    return any(j.get("kind") == "safe_lora" for j in h.get("jobs") or [])


def gated_download(host: str, token: str, runner=None) -> dict:
    """Run the gated download on the pod. The token is written to ssh's stdin (``input=``) and nowhere else: the ssh
    child's environment is scrubbed, the record holds the exit, the attempt stamp and ok only. ``runner`` is
    subprocess.run, resolved at the call (a test's fake replaces this module's subprocess)."""
    runner = subprocess.run if runner is None else runner
    if not token:
        raise SystemExit("no token on stdin")
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    done = runner(["ssh", *ssh_base(host), gated_command(stamp, runs_safe_lora(host))], input=token + "\n",
                  capture_output=True, text=True,
                  env=clean_env())
    record = {"utc": now(), "ok": done.returncode == 0, "exit": done.returncode, "attempt": stamp}
    save(folder(host) / "gated-download.json", record)
    return record


def extend_cap(host: str, seconds: float, runner=None) -> dict:
    """Move the in-pod stop to SECONDS from now. An extension past the recorded stop first passes the budget guard for
    the added hours at PLANNING_PRICE (the user approves each one; the lead records it in operator-leases.jsonl).
    ``runner`` is subprocess.run, resolved at the call."""
    runner = subprocess.run if runner is None else runner
    record = state(host)
    override = folder(host) / "cap-override.json"
    guard_note = {}
    with budget.lock():                       # review fix 12: no other kit's check between this check and the override
        current = json.loads(override.read_text())["stop_at_utc"] if override.exists() else record["cap_stop_utc"]
        target = dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=seconds)
        added_h = (target - dt.datetime.fromisoformat(current.replace("Z", "+00:00"))).total_seconds() / 3600
        if added_h > 0:
            guard = runner([sys.executable, str(HERE / "budget.py"), "check", f"{added_h:.4f}", str(PLANNING_PRICE)],
                           cwd=HERE, capture_output=True, text=True, env=clean_env())
            off = rules.guard_off_record(HERE)   # (E) the user's recorded decision: past the guard's refusal only
            if guard.returncode != 0 and not (off and guard.returncode == rules.GUARD_REFUSED_EXIT):
                raise SystemExit("the budget guard refused the extension")
            if off:                                   # the live balance was read (budget-checks.jsonl); noted here
                guard_note = {"budget_guard": "off", "guard_exit": guard.returncode, "decision_sha256": off["sha256"]}
        done = runner(["ssh", *ssh_base(host), f"cd /workspace/attribution-headroom && python3 extend_cap.py {int(seconds)}"],
                      capture_output=True, text=True, env=clean_env())
        line = json.loads(done.stdout.strip().splitlines()[-1]) if done.returncode == 0 and done.stdout.strip() else {}
        if not (line.get("governs") and line.get("acknowledged")):
            raise SystemExit("the pod timer did not acknowledge the new stop")
        result = {"utc": now(), "lease": line["lease"], "stop_at_utc": line["stop_at_utc"], "added_hours": round(added_h, 4),
                  **guard_note}
        save(override, result)
    return result


def main() -> int:
    command, host, *rest = sys.argv[1:]
    if command == "gated-download":      # the token: one line on stdin, never an argument
        print(json.dumps(gated_download(host, sys.stdin.readline().strip()))); return 0
    if command == "pull-states":
        return pull_states(host, rest[0])
    if command == "extend-cap":
        print(json.dumps(extend_cap(host, float(rest[0])))); return 0
    if command == "reconcile":
        reconcile(host); return 0
    if command == "create":
        print(json.dumps(create(host), indent=1)); return 0
    if command == "get":
        print(json.dumps(get(host), indent=1)); return 0
    if command == "ssh":
        return ssh(host, rest[0])
    if command == "send":
        return send(host, *rest)
    if command == "fetch":
        return fetch(host, *rest)
    if command == "pull":
        return pull(host)
    if command == "pull-light":
        return pull(host, light=True)
    if command == "stop":
        result = stop(host)
        print(json.dumps(result)); return 0 if result["confirmed"] else 1
    raise SystemExit("unknown command")


if __name__ == "__main__":
    sys.exit(main())
