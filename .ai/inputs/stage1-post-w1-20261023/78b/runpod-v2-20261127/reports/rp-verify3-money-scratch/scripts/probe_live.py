"""Item 5: the live facts of 28 Nov 2026 (the lead's read-only calls, B/lead/live-read-v2-ws.out and
live-catalog-v2.out) replayed, in exactly those shapes, through a fake; and what the code makes of them.

The shapes: GET /pods?includeClusterPods=true&limit=100 -> 200 {"pagination": {"hasNextPage": false, "nextCursor":
null}, "pods": [one pod]}; the pod has the 25 key names of the live reply, status EXITED, cost 2.19 (a float), runtime
null, ssh {direct, proxy}, mounts {persistent}; GET /pods/doesnotexist000 -> 404 {title, status, detail}; the balance
9.41 with currentSpendPerHr 0.021; the catalog's secure price of the kit's GPU: 2.19. The values of env, args, cmd and
ssh.direct were not printed by the lead (rightly): they hold my canary here."""
import contextlib
import io
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as c
from probe_create import world, run, no_env

OUT = c.S / "out" / "probe-live.json"
H = c.HOST
LIVE_KEYS = ['actions', 'args', 'cloud', 'cmd', 'cost', 'createdAt', 'cudaVersion', 'dataCenterId', 'disk', 'env',
             'globalNetworking', 'gpu', 'id', 'image', 'locked', 'mounts', 'name', 'ports', 'registry', 'runtime', 'ssh',
             'startedAt', 'status', 'tags', 'template']
LIVE_RECORD = {"containerDiskInGb": 60, "costPerHr": 2.19, "desiredStatus": "EXITED",
               "gpu": {"count": 1, "id": "NVIDIA A100-SXM4-80GB", "memory": 250, "vcpuCount": 16}, "id": "csspb8hk30nsx9",
               "lastStartedAt": "2026-11-24T11:54:34.337Z", "lastStatusChange": None, "machineId": None,
               "name": "attribution-probe-sp-ho-canary", "portMappings": None, "publicIp": None, "volumeInGb": 20}
PAGINATION = {"hasNextPage": False, "nextCursor": None}
NOT_FOUND = {"title": "Not Found", "status": 404, "detail": "pod doesnotexist000 was not found " + c.REPLY_CANARY}


def canary(ssh_direct) -> dict:
    """The stopped canary pod in the live reply's shape. ``ssh_direct``: None, or an address left on the stopped pod
    (the v2 file says ssh.direct can stay on a stopped pod; the live value was not printed)."""
    pod = {"actions": ["start", "terminate"], "args": "x " + c.REPLY_CANARY, "cloud": "SECURE",
           "cmd": ["bash", "-c", c.REPLY_CANARY], "cost": 2.19, "createdAt": "2026-11-24T11:50:01.123Z",
           "cudaVersion": "12.8", "dataCenterId": "US-KS-2", "disk": 60,
           "env": {"PUBLIC_KEY": c.REPLY_CANARY, "POD_TIMER_B64_00": c.REPLY_CANARY}, "globalNetworking": {"enabled": False},
           "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1, "vcpuCount": 16, "memory": 250}, "id": "csspb8hk30nsx9",
           "image": "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404", "locked": False,
           "mounts": {"persistent": {"size": 20, "path": "/workspace"}}, "name": "attribution-probe-sp-ho-canary",
           "ports": ["22/tcp"], "registry": None, "runtime": None, "ssh": {"direct": ssh_direct, "proxy": None},
           "startedAt": "2026-11-24T11:54:34.337Z", "status": "EXITED", "tags": [], "template": None}
    assert sorted(pod) == LIVE_KEYS
    return pod


def main() -> int:
    cases = c.Cases("probe_live")
    for label, direct in (("ssh.direct null", None),
                          ("ssh.direct left on the stopped pod", {"host": "203.0.113.9", "port": 40999, "username": "root",
                                                                  "command": "ssh root@203.0.113.9 -p 40999 " + c.REPLY_CANARY})):
        kit, host, budget, fake, log = world("live", pods=[canary(direct)], balance=9.41)
        # 1. the listing, as pods_listing() sends it
        status, records = host.pods_listing()
        cases.check(f"L1 [{label}] pods_listing() gives the lead's record, to the key", status == 200 and records == [LIVE_RECORD],
                    repr(records))
        sent = fake.sent("list")
        cases.check(f"L1 [{label}] one request: includeClusterPods=true&limit=100, no cursor",
                    [p for _, p, _ in sent] == ["/pods?includeClusterPods=true&limit=100"], repr(sent))
        # 1b. the exact pagination block, key order and nulls as the live reply has them
        fake.script["list"] = [(200, json.dumps({"pagination": {"hasNextPage": False, "nextCursor": None}, "pods": [canary(direct)]}).encode())]
        cases.check(f"L1b [{label}] the reply's own bytes (pagination first)", host.pods_listing() == (200, [LIVE_RECORD]), "")
        # 2. limit=1 on the same account: one pod, no next page
        code, body = host.api("GET", "/pods?includeClusterPods=true&limit=1")
        cases.check(f"L2 [{label}] limit=1: 200, the same block", code == 200 and body["pagination"] == PAGINATION and len(body["pods"]) == 1, "")
        # 3. a read of the pod, and what the three rules say
        code, pod = host.api("GET", "/pods/csspb8hk30nsx9")
        rec = host.record_of(pod)
        cases.check(f"L3 [{label}] the read's record", code == 200 and rec == LIVE_RECORD, repr(rec))
        cases.check(f"L3 [{label}] not counted as running; 2.19 is an allowed price and counts as 2.19",
                    budget.counts_as_running(rec["desiredStatus"]) is False and host.price_allowed(rec["costPerHr"]) is True
                    and budget.counted_price(rec["costPerHr"]) == 2.19, "")
        # 4. the 404
        code, failure = host.api("GET", "/pods/doesnotexist000")
        cases.check(f"L4 [{label}] the 404 keeps the three field names only", code == 404
                    and json.loads(json.dumps(failure)) == {"error": {"fields": ["title", "status", "detail"]}}
                    and isinstance(failure, host.Failure) and c.REPLY_CANARY not in json.dumps(failure), repr(failure))
        # 5. the projection the lead measured
        proj = budget.projection()
        proj.pop("utc")
        cases.check(f"L5 [{label}] budget.projection() as measured", proj == {"balance": 9.41, "spend_per_hr": 0.021, "running": [],
                                                                               "committed_upper_usd": 0, "free_after_commitments_usd": 9.41,
                                                                               "reserve_usd": 6.0}, repr(proj))
        # 6. the guard at this balance, for block 0's two caps and for the longest cap it allows
        for hours, want in (("8.5", 3), ("12.5", 3), ("1.84", 0), ("1.85", 3)):
            sys.argv = ["budget.py", "check", hours, "1.85"]
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                got = budget.main()
            cases.check(f"L6 [{label}] budget.py check {hours} 1.85 at balance 9.41: exit {want}", got == want, f"exit {got}: {out.getvalue().strip()}")
        # 7. host.py reconcile for this kit's host: the canary is not of its name, nothing is stopped
        code, out, err = run(host, "reconcile", H)
        cases.check(f"L7 [{label}] reconcile leaves the canary alone", code == 0 and fake.sent("action") == [], repr(code))
        # 8. a pod.json that names the canary: get, connection, stop
        folder = kit / "hosts" / H
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "pod.json").write_text(json.dumps({"id": "csspb8hk30nsx9", "name": host.name_of(H), "cap_stop_utc": "2026-11-24T20:00:00+00:00"}))
        latest = host.get(H)
        latest.pop("utc")
        cases.check(f"L8 [{label}] get: the record; no SSH address for the stopped pod", latest == LIVE_RECORD, repr(latest))
        try:
            host.connection(H)
            refused = False
        except SystemExit as exc:
            refused = "no SSH address" in str(exc.code)
        cases.check(f"L8 [{label}] connection() refuses for the stopped pod", refused, "")
        before = len(fake.calls)
        result = host.stop(H)
        cases.check(f"L8 [{label}] stop of the pod that is EXITED already: v2 answers 409 to each action; the read confirms",
                    result["confirmed"] is True and result["status"] == 409 and result["attempts"] == 5
                    and fake.kinds[before:] == ["action"] * 5 + ["read"] and fake.slept[-5:] == [5, 10, 20, 40, 60],
                    f"{result}; slept {fake.slept[-6:]}")
        # 9. a stop of a pod that does not exist: 404 on every call, nothing confirmed
        (folder / "pod.json").write_text(json.dumps({"id": "doesnotexist000", "name": host.name_of(H)}))
        result = host.stop(H)
        cases.check(f"L9 [{label}] stop of an id that answers 404: not confirmed, no status seen",
                    result["confirmed"] is False and result["desiredStatus"] is None and result["status"] == 404, repr(result))
        (folder / "pod.json").unlink()
        (folder / "stops.jsonl").unlink()
        no_env(cases, f"L [{label}]", kit, json.dumps(latest), json.dumps(records))

    # 10. a create whose 201 reply has the live shape with the catalog's price: status PROVISIONING, runtime null, cost 2.19
    def reply(fake, body):
        pod = canary(None)
        pod.update(id="newpod0000001", name=body["name"], status="PROVISIONING", actions=["stop", "terminate"], startedAt=None,
                   mounts={"persistent": {"size": 50, "path": "/workspace"}})
        fake.pods.insert(0, pod)                      # newest first, as the v2 file says
        return 201, pod
    for cap_hours in (8.5, 12.5):
        kit = c.new_kit("live", cap_hours=cap_hours)
        host, budget = c.load(kit)
        fake = c.Fake(pods=[canary(None)], balance=100.0, create_reply=reply).install(host)
        c.timer_settings(host, {}, cap_stop="2099-01-01T00:00:00+00:00")
        record = host.create(H)
        cases.check(f"L10 cap {cap_hours}: the create is kept (2.19 is at most $10), no stop", record["costPerHr"] == 2.19
                    and record["desiredStatus"] == "PROVISIONING" and fake.sent("action") == []
                    and not (kit / "hosts" / H / "price-guard-stop.json").exists(), repr(record))
        # what the launch check counted for this pod, and what the budget counts once the pod is listed
        import datetime as dt
        (kit / "hosts" / H / "pod.json").write_text(json.dumps({**record, "cap_stop_utc": (dt.datetime.now(dt.timezone.utc)
                                                                                         + dt.timedelta(hours=cap_hours)).isoformat(timespec="seconds")}))
        row = budget.projection()["running"][0]
        planned = round(cap_hours * host.PLANNING_PRICE, 2)
        real = round(cap_hours * 2.19, 2)
        cases.check(f"L10 cap {cap_hours}: once listed, the pod counts at 2.19/h", row["costPerHr"] == 2.19 and abs(row["committed_usd"] - real) < 0.02,
                    repr(row))
        print(f"L10 cap {cap_hours} h: the launch check's need {planned} USD at {host.PLANNING_PRICE}/h; at the live price 2.19/h: {real} USD; "
              f"difference {round(real - planned, 2)} USD ({round(100 * (2.19 / host.PLANNING_PRICE - 1), 1)}% above the planning price)")
        cases.check(f"L10 cap {cap_hours} (observation): the live price is above the planning price", True,
                    f"planned {planned}, at 2.19: {real}, difference {round(real - planned, 2)}")
    return cases.done(OUT)


if __name__ == "__main__":
    sys.exit(main())
