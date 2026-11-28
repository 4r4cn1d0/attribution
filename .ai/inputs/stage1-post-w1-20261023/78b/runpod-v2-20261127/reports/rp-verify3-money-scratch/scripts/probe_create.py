"""Item 2: host.create(), every exit path: the records written and their order, no env value in a file or a printout,
and exit texts that are true to the stop results. Item 3's reconcile()/orphan() cases are in probe_orphan.py."""
import contextlib
import io
import json
import pathlib
import socket
import subprocess
import sys
import urllib.error

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as c

OUT = c.S / "out" / "probe-create.json"
RECORD_KEYS = {"id", "name", "desiredStatus", "costPerHr", "machineId", "lastStartedAt", "lastStatusChange", "publicIp",
               "portMappings", "gpu", "volumeInGb", "containerDiskInGb"}
INTENT_KEYS = {"utc", "cap_stop_utc", "cap_hours", "request_without_env", "env_names"}
STOP_KEYS = {"utc", "status", "attempts", "desiredStatus", "confirmed"}
ABSENT = ...
ALLOWED_REQUEST_CANARY = {"ssh/key.pub", f"hosts/{c.HOST}/timer-settings.json"}   # my own two input files


def snapshot(kit):
    folder = kit / "hosts" / c.HOST
    names = sorted(p.name for p in folder.iterdir()) if folder.exists() else []
    orphans = folder / "orphans.jsonl"
    return {"files": names, "orphan_lines_on_disk": len(orphans.read_text().splitlines()) if orphans.exists() else 0}


def world(tag, pods=(), **fake_kw):
    kit = c.new_kit(tag)
    host, budget = c.load(kit)
    fake = c.Fake(pods=pods, **fake_kw).install(host)
    c.timer_settings(host, {})
    log = []
    real_save = host.save

    def save(path, record):
        log.append(("save", path.name))
        real_save(path, record)
    host.save = save
    fake.on_call = lambda kind, m, p, b: log.append(("api", kind, snapshot(kit)))
    return kit, host, budget, fake, log


def run(host, *argv):
    """(exit code or exit text, stdout, stderr) of host.main() with these arguments."""
    out, err = io.StringIO(), io.StringIO()
    sys.argv = ["host.py", *argv]
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = host.main()
        except SystemExit as exc:
            code = exc.code
        except BaseException as exc:      # noqa: BLE001
            code = "RAISES " + type(exc).__name__ + ": " + str(exc)
    return code, out.getvalue(), err.getvalue()


def no_env(cases, label, kit, *texts):
    reply = c.files_holding(kit, c.REPLY_CANARY)
    request = [f for f in c.files_holding(kit, c.REQUEST_CANARY) if f not in ALLOWED_REQUEST_CANARY]
    printed = [t for t in texts if isinstance(t, str) and (c.REPLY_CANARY in t or c.REQUEST_CANARY in t)]
    cases.check(f"{label}: no env value in a file or a printout", not reply and not request and not printed,
                f"reply canary in {reply}, request canary in {request}, printed {len(printed)}")


def order(log):
    return [e[1] if e[0] == "save" else "api:" + e[1] for e in log]


def main() -> int:
    cases = c.Cases("probe_create")
    H = c.HOST

    # ---- P1: the usual create (the live price 2.19) --------------------------------------------------------------
    kit, host, budget, fake, log = world("create")
    code, out, err = run(host, "create", H)
    folder = kit / "hosts" / H
    cases.check("P1 exit 0", code == 0, repr(code))
    cases.check("P1 order", order(log) == ["api:list", "create-intent.json", "api:create", "create-result.json", "pod.json"],
                repr(order(log)))
    at_post = [e[2] for e in log if e[0] == "api" and e[1] == "create"][0]
    cases.check("P1 at POST /pods: the intent is on disk, the result and pod.json are not",
                at_post["files"] == ["create-intent.json", "timer-settings.json"], repr(at_post))
    intent = json.loads((folder / "create-intent.json").read_text())
    result = json.loads((folder / "create-result.json").read_text())
    record = json.loads((folder / "pod.json").read_text())
    cases.check("P1 intent keys", set(intent) == INTENT_KEYS and "env" not in intent["request_without_env"]
                and set(intent["request_without_env"]) == {"name", "image", "gpu", "cloud", "disk", "mounts", "ports", "cmd"}
                and intent["env_names"] == sorted(intent["env_names"]) and all(isinstance(n, str) for n in intent["env_names"]),
                repr(sorted(intent)))
    cases.check("P1 result keys", set(result) == {"utc", "status", "pod"} and result["status"] == 201
                and set(result["pod"]) == RECORD_KEYS, repr(result))
    cases.check("P1 pod.json keys", set(record) == RECORD_KEYS | {"host", "created_utc", "cap_stop_utc"}
                and record["costPerHr"] == 2.19 and record["desiredStatus"] == "PROVISIONING"
                and record["cap_stop_utc"] == "2026-11-29T20:00:00+00:00", repr(sorted(record)))
    cases.check("P1 files", sorted(p.name for p in folder.iterdir()) ==
                ["create-intent.json", "create-result.json", "pod.json", "timer-settings.json"], "")
    body = fake.sent("create")[0][2]
    cases.check("P1 the body sent", set(body) == {"name", "image", "gpu", "cloud", "disk", "mounts", "ports", "env", "cmd"}
                and body["name"] == "attribution-s78-" + H and body["gpu"] == {"id": "NVIDIA A100-SXM4-80GB", "count": 1}
                and body["cloud"] == "SECURE" and body["disk"] == 60
                and body["mounts"] == {"persistent": {"size": 50, "path": "/workspace"}} and body["ports"] == ["22/tcp"],
                repr({k: v for k, v in body.items() if k != "env"}))
    cases.check("P1 no stop, no delete", fake.sent("action") == [] and all(m in ("GET", "POST") for m, _, _ in fake.calls), "")
    no_env(cases, "P1", kit, out, err, str(code))
    # a second create is refused before any call
    calls = len(fake.calls)
    code, out, err = run(host, "create", H)
    cases.check("P1b a second create refuses with no API call", "already created" in str(code) and len(fake.calls) == calls,
                repr(code))

    # ---- P2: the price guard ------------------------------------------------------------------------------------
    for label, cost in [("0", 0), ("0.0", 0.0), ("-0.0", -0.0), ("-1", -1), ("-0.01", -0.01), ("None", None),
                        ("absent", ABSENT), ("10.01", 10.01), ("12", 12), ("NaN", float("nan")), ("inf", float("inf")),
                        ("True", True), ("'2.19'", "2.19"), ("10**400", 10 ** 400)]:
        for stop_case in ("confirmed", "the action is taken but the pod stays PROVISIONING",
                          "every action is refused 409 and the pod stays", "every action fails 500 but the pod reads EXITED"):
            def reply(fake, body, cost=cost):
                p = c.pod("pod-new", body["name"], "PROVISIONING", cost=cost)
                fake.pods.append(p)
                return 201, p
            kit, host, budget, fake, log = world("create", create_reply=reply)
            if stop_case.startswith("the action is taken"):
                fake.stop_to = lambda p: p["status"]
            elif stop_case.startswith("every action is refused"):
                fake.script["action"] = [(409, {"title": "Conflict", "status": 409, "detail": c.REPLY_CANARY})] * 5
            elif stop_case.startswith("every action fails"):
                fake.script["action"] = [(500, {"title": "x", "detail": c.REPLY_CANARY})] * 5
                fake.on_call = (lambda old: lambda kind, m, p, b: (old(kind, m, p, b),
                                                                  fake.find("pod-new").update(status="EXITED") if kind == "read" else None))(fake.on_call)
            code, out, err = run(host, "create", H)
            folder = kit / "hosts" / H
            tag = f"P2 cost {label}, {stop_case}"
            really_exited = fake.find("pod-new")["status"] == "EXITED"
            guard = json.loads((folder / "price-guard-stop.json").read_text()) if (folder / "price-guard-stop.json").exists() else None
            cases.check(f"{tag}: price-guard-stop.json", guard is not None and set(guard) == {"utc", "costPerHr", "stop"}
                        and set(guard["stop"]) == STOP_KEYS, repr(guard))
            if guard is None:
                continue
            want = f"price {(None if cost is ABSENT else cost)!r}/h is missing, not finite, not above $0 or above $10.00/h; " \
                   f"stop confirmed: {really_exited}"
            cases.check(f"{tag}: the exit text is true to the pod's state", code == want and guard["stop"]["confirmed"] is really_exited,
                        f"got {code!r}; the pod is {fake.find('pod-new')['status']}")
            want_order = ["api:list", "create-intent.json", "api:create", "create-result.json", "pod.json"] + \
                ["api:action"] * (1 if stop_case in ("confirmed", "the action is taken but the pod stays PROVISIONING") else 5) + \
                ["api:read"] * (1 if really_exited else 12) + ["price-guard-stop.json"]
            cases.check(f"{tag}: order", order(log) == want_order, repr(order(log)))
            cases.check(f"{tag}: pod.json stays, no orphan record, no new suffix, no delete",
                        (folder / "pod.json").exists() and not (folder / "orphans.jsonl").exists()
                        and not (folder / "attempt.txt").exists() and all(m in ("GET", "POST") for m, _, _ in fake.calls)
                        and all(b == {"action": "stop"} for _, _, b in fake.sent("action")), "")
            no_env(cases, tag, kit, out, err, str(code))
            # the stopped (or not stopped) pod is still in the money: counted unless EXITED
            proj = budget.projection()
            names = [r["name"] for r in proj["running"]]
            cases.check(f"{tag}: the budget counts the pod unless it reads EXITED",
                        (("attribution-s78-" + H) in names) == (not really_exited), repr(proj["running"]))

    # ---- P3: a failed reply and no pod afterwards -----------------------------------------------------------------
    err_body = {"title": "T " + c.REPLY_CANARY, "status": 0, "detail": "D " + c.REQUEST_CANARY, "errors": [c.REPLY_CANARY]}
    failed = {"400": (400, err_body), "402": (402, err_body), "403": (403, err_body), "409": (409, err_body),
              "413": (413, err_body), "422": (422, err_body), "429": (429, err_body), "500": (500, err_body),
              "503": (503, b"<html>" + c.REPLY_CANARY.encode() + b"</html>"),
              "202 queued": (202, {"id": "queued-1", "status": "QUEUED", "env": {"X": c.REPLY_CANARY}}),
              "200 a list": (200, [c.pod("pod-new", "x")]), "200 no body": (200, b""), "200 text": (200, b"ok " + c.REPLY_CANARY.encode()),
              "201 an empty object": (201, {}), "201 id null": (201, c.pod(None, "attribution-s78-" + H, "PROVISIONING")),
              "201 id empty": (201, c.pod("", "attribution-s78-" + H, "PROVISIONING")),
              "no reply (URLError)": urllib.error.URLError("refused " + c.REPLY_CANARY),
              "no reply (timeout)": socket.timeout("timed out"), "no reply (reset)": ConnectionResetError(54, "reset")}
    for label, forced in failed.items():
        kit, host, budget, fake, log = world("create")
        fake.script["create"] = [forced]
        code, out, err = run(host, "create", H)
        folder = kit / "hosts" / H
        status = 0 if isinstance(forced, BaseException) else forced[0]
        if label in ("200 text",):
            status = 0          # not JSON: api() gives status 0
        tag = f"P3 {label}"
        cases.check(f"{tag}: exit text", code == f"pod creation failed ({status}); see create-result.json", repr(code))
        cases.check(f"{tag}: three looks 20 s apart, then no more", fake.slept == [20, 20, 20]
                    and order(log) == ["api:list", "create-intent.json", "api:create", "create-result.json"] + ["api:list"] * 3,
                    f"{fake.slept} {order(log)}")
        result = json.loads((folder / "create-result.json").read_text())
        ok_pod = set(result["pod"]) == RECORD_KEYS if status in (200, 201) else set(result["pod"]) == {"error"}
        cases.check(f"{tag}: create-result.json holds the status and no reply text", result["status"] == status and ok_pod,
                    repr(result))
        cases.check(f"{tag}: no pod.json, the intent stays, no stop", not (folder / "pod.json").exists()
                    and (folder / "create-intent.json").exists() and fake.sent("action") == []
                    and not (folder / "orphans.jsonl").exists() and not (folder / "attempt.txt").exists(), "")
        proj = budget.projection()
        cases.check(f"{tag}: the budget counts the intent at $1.85/h until its cap",
                    [r["name"] for r in proj["running"]] == [f"intent:{kit.name}/{H}"] and proj["running"][0]["costPerHr"] == 1.85
                    and proj["running"][0]["committed_usd"] > 0, repr(proj["running"]))
        no_env(cases, tag, kit, out, err, str(code))

    # ---- P4: a failed reply, and the pod exists afterwards --------------------------------------------------------
    for when in (1, 2, 3):
        for kind, statuses in (("one pod, stopped", ["PROVISIONING"]), ("one pod in ERROR", ["ERROR"]),
                               ("two pods, both stopped", ["PROVISIONING", "RUNNING"]),
                               ("two pods, one in ERROR", ["STARTING", "ERROR"]),
                               ("two pods in ERROR", ["ERROR", "ERROR"]),
                               ("one pod that reads EXITED already", ["EXITED"]),
                               ("one pod TERMINATED", ["TERMINATED"])):
            kit, host, budget, fake, log = world("create")
            name = "attribution-s78-" + H
            made = [c.pod(f"pod-n{i}", name, s) for i, s in enumerate(statuses)]
            fake.script["create"] = [(500, err_body)]
            looks = {"n": 0}

            def on_call(kind_, m, p, b, old=fake.on_call, fake=fake, made=made, when=when, looks=looks):
                old(kind_, m, p, b)
                if kind_ == "list" and fake.kinds.count("create"):
                    looks["n"] += 1
                    if looks["n"] == when:
                        fake.pods.extend(made)
            fake.on_call = on_call
            code, out, err = run(host, "create", H)
            folder = kit / "hosts" / H
            tag = f"P4 found at look {when}, {kind}"
            exited = [fake.find(p["id"])["status"] == "EXITED" for p in made]
            n, k = len(made), sum(exited)
            lead = "it was stopped" if k == n else "NOT every stop is confirmed"
            want = f"the create reply failed but the pod exists: {lead}: stop confirmed for {k} of {n} (orphans.jsonl)"
            cases.check(f"{tag}: the exit text is true to the pods' states", code == want, f"got {code!r}, want {want!r}")
            lines = [json.loads(x) for x in (folder / "orphans.jsonl").read_text().splitlines()] if (folder / "orphans.jsonl").exists() else []
            cases.check(f"{tag}: one orphans.jsonl line a pod, with its stop", [x["id"] for x in lines] == [p["id"] for p in made]
                        and all(set(x) == {"utc", "id", "name", "why", "stop"} and set(x["stop"]) == STOP_KEYS
                                and x["why"] == "created although the create reply failed (500)" for x in lines)
                        and [x["stop"]["confirmed"] for x in lines] == exited, repr(lines))
            cases.check(f"{tag}: one stop action sequence a pod", sorted({p for _, p, _ in fake.sent("action")}) ==
                        sorted(f"/pods/{p['id']}/action" for p in made), repr(fake.sent("action")))
            cases.check(f"{tag}: the suffix moves once; no pod.json; the intent stays", (folder / "attempt.txt").read_text() == "-r2\n"
                        and not (folder / "pod.json").exists() and (folder / "create-intent.json").exists(), "")
            cases.check(f"{tag}: {when} look(s)", fake.slept[:when] == [20] * when and looks["n"] == when, repr(fake.slept[:4]))
            no_env(cases, tag, kit, out, err, str(code))

    # ---- P5: the reconcile exits inside create ------------------------------------------------------------------
    kit, host, budget, fake, log = world("create")
    (kit / "hosts" / H).mkdir(parents=True)
    (kit / "hosts" / H / "pod.json").write_text(json.dumps({"id": "pod-old", "name": "attribution-s78-" + H}))
    code, out, err = run(host, "create", H)
    cases.check("P5a pod.json exists: refused with no call and no write",
                code == "a pod was already created for this host; reconcile before creating another" and fake.calls == []
                and order(log) == [], repr(code))
    for label, forced, want in (("the listing fails 500", (500, err_body), "cannot list pods (500)"),
                                ("the listing fails 429", (429, err_body), "cannot list pods (429)"),
                                ("no reply", urllib.error.URLError("x"), "cannot list pods (0)"),
                                ("a bare list under 200", (200, []), "cannot list pods (200)"),
                                ("no pagination block", (200, {"pods": []}), "cannot list pods (200)"),
                                ("hasNextPage true without a cursor", (200, {"pods": [], "pagination": {"hasNextPage": True, "nextCursor": None}}),
                                 "cannot list pods (200)")):
        kit, host, budget, fake, log = world("create")
        fake.script["list"] = [forced]
        code, out, err = run(host, "create", H)
        cases.check(f"P5b {label}: refused before the intent and the create", code == want and fake.kinds == ["list"]
                    and order(log) == ["api:list"] and not (kit / "hosts" / H / "create-intent.json").exists(), repr((code, order(log))))
        no_env(cases, f"P5b {label}", kit, out, err, str(code))

    # ---- P6: the listing fails during the looks after a failed reply --------------------------------------------
    kit, host, budget, fake, log = world("create")
    fake.script["create"] = [(500, err_body)]
    fake.script["list"] = [None, (503, err_body)]
    fake.create_reply = None
    code, out, err = run(host, "create", H)
    cases.check("P6 exit text names the listing only", code == "cannot list pods (503)", repr(code))
    cases.check("P6 the intent and the result stay; no pod.json", (kit / "hosts" / H / "create-intent.json").exists()
                and (kit / "hosts" / H / "create-result.json").exists() and not (kit / "hosts" / H / "pod.json").exists(), "")

    # ---- P7: the timer settings child fails: no intent, no create ------------------------------------------------
    kit, host, budget, fake, log = world("create")

    def failing(args, **kwargs):
        raise subprocess.CalledProcessError(2, args)
    host.subprocess.run = failing
    code, out, err = run(host, "create", H)
    cases.check("P7 no intent and no create call", str(code).startswith("RAISES CalledProcessError") and fake.kinds == ["list"]
                and not (kit / "hosts" / H / "create-intent.json").exists(), repr(code))

    # ---- P8: no key ----------------------------------------------------------------------------------------------
    kit, host, budget, fake, log = world("create")
    import os
    os.environ.pop("RUNPOD_OPERATOR_API_KEY")
    code, out, err = run(host, "create", H)
    cases.check("P8 no key: refused before any call", "RUNPOD_OPERATOR_API_KEY is not set" in str(code) and fake.calls == [], repr(code))
    os.environ["RUNPOD_OPERATOR_API_KEY"] = c.KEY

    # ---- stops_text by hand -------------------------------------------------------------------------------------
    t = host.stops_text
    for stops, want in (([], "NOT every stop is confirmed: stop confirmed for 0 of 0 (orphans.jsonl)"),
                        ([{"confirmed": True}], "it was stopped: stop confirmed for 1 of 1 (orphans.jsonl)"),
                        ([{"confirmed": True}] * 3, "it was stopped: stop confirmed for 3 of 3 (orphans.jsonl)"),
                        ([{"confirmed": True}, {"confirmed": False}], "NOT every stop is confirmed: stop confirmed for 1 of 2 (orphans.jsonl)"),
                        ([{"confirmed": False}], "NOT every stop is confirmed: stop confirmed for 0 of 1 (orphans.jsonl)"),
                        ([{"confirmed": 1}], "NOT every stop is confirmed: stop confirmed for 0 of 1 (orphans.jsonl)"),
                        ([{"confirmed": "True"}], "NOT every stop is confirmed: stop confirmed for 0 of 1 (orphans.jsonl)"),
                        ([{}], "NOT every stop is confirmed: stop confirmed for 0 of 1 (orphans.jsonl)")):
        cases.check(f"stops_text({stops})", t(stops) == want, repr(t(stops)))
    return cases.done(OUT)


if __name__ == "__main__":
    sys.exit(main())
