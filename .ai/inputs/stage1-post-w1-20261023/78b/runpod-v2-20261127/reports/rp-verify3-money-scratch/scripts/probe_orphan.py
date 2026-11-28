"""Item 3: reconcile() and orphan(): every pod of the host's name, over every page, gets one stop and one
orphans.jsonl line; the name suffix moves once per orphan call; the exit text is true to the stop results."""
import itertools
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as c
from probe_create import world, run, no_env, STOP_KEYS, order

OUT = c.S / "out" / "probe-orphan.json"
H = c.HOST
NAME = "attribution-s78-" + H
STOPPABLE = ("RUNNING", "PROVISIONING", "STARTING")
STATUSES = ("RUNNING", "PROVISIONING", "STARTING", "ERROR", "EXITED", "TERMINATED", "SOMETHING_NEW", None)


def others() -> list:
    """Pods the orphan check must leave alone."""
    return [c.pod("o-1", "attribution-s78-llama31-8b-0-1", "RUNNING"), c.pod("o-2", NAME + "-r2", "RUNNING"),
            c.pod("o-3", NAME.upper(), "RUNNING"), c.pod("o-4", NAME + " ", "RUNNING"), c.pod("o-5", None, "RUNNING"),
            c.pod("o-6", "x" + NAME, "PROVISIONING"), c.pod("o-7", NAME[:-1], "STARTING"),
            c.pod("o-8", "attribution-probe-sp-ho-canary", "EXITED")]


def main() -> int:
    cases = c.Cases("probe_orphan")
    n_case = 0
    # R1: N pods of the name in every mix of statuses, on pages of 1, 2, 3 and 100, between other pods
    mixes = [list(m) for n in (1, 2) for m in itertools.product(STATUSES, repeat=n)] + \
            [list(STATUSES), ["RUNNING"] * 5, ["ERROR", "RUNNING", "ERROR"], ["TERMINATED", "PROVISIONING", "EXITED", "STARTING"]]
    for mix in mixes:
        for page_size in (1, 2, 3, 100):
            if len(mix) == 2 and page_size in (2, 3) and mix[0] != mix[1] and n_case % 3:
                n_case += 1
                continue                      # a third of the two-pod mixes on the middle page sizes
            n_case += 1
            mine = [c.pod(f"m-{i}", NAME, s) if s is not None else c.pod(f"m-{i}", NAME, s) for i, s in enumerate(mix)]
            rest = others()
            pods = []
            for i in range(max(len(mine), len(rest))):       # interleaved, so the named pods lie on different pages
                pods += rest[i:i + 1] + mine[i:i + 1]
            kit, host, budget, fake, log = world("orphan", pods=pods, page_size=page_size)
            before = {p["id"]: p["status"] for p in fake.pods}
            code, out, err = run(host, "reconcile", H)
            folder = kit / "hosts" / H
            tag = f"R1 {mix} on pages of {page_size}"
            exited = [fake.find(p["id"])["status"] == "EXITED" for p in mine]
            n, k = len(mine), sum(exited)
            lead = "it was stopped" if k == n else "NOT every stop is confirmed"
            want = f"a pod with this host's name existed without pod.json: {lead}: stop confirmed for {k} of {n} (orphans.jsonl)"
            cases.check(f"{tag}: exit text true to the pods' states", code == want, f"got {code!r}; want {want!r}")
            lines = [json.loads(x) for x in (folder / "orphans.jsonl").read_text().splitlines()]
            cases.check(f"{tag}: one line a pod, in the listing's order, with its stop", [x["id"] for x in lines] == [p["id"] for p in mine]
                        and all(set(x) == {"utc", "id", "name", "why", "stop"} and set(x["stop"]) == STOP_KEYS and x["name"] == NAME
                                and x["why"] == "a pod with this host's name exists without pod.json" for x in lines)
                        and [x["stop"]["confirmed"] for x in lines] == exited, repr(lines)[:400])
            acted = [p for _, p, _ in fake.sent("action")]
            want_actions = []
            for p, s in zip(mine, mix):
                want_actions += [f"/pods/{p['id']}/action"] * (1 if s in STOPPABLE else 5)
            cases.check(f"{tag}: each named pod gets its stop action(s), no other pod gets one", acted == want_actions
                        and all(b == {"action": "stop"} for _, _, b in fake.sent("action")), repr(acted))
            cases.check(f"{tag}: the other pods keep their status", all(fake.find(p["id"])["status"] == before[p["id"]] for p in rest), "")
            cases.check(f"{tag}: the suffix moves once", (folder / "attempt.txt").read_text() == "-r2\n", "")
            cases.check(f"{tag}: nothing else written, no create", sorted(p.name for p in folder.iterdir()) == ["attempt.txt", "orphans.jsonl"]
                        and fake.sent("create") == [], repr(sorted(p.name for p in folder.iterdir())))
            want_pages = -(-len(pods) // min(page_size, 100))
            lists = fake.sent("list")
            cases.check(f"{tag}: every page read once, both parameters on each", len(lists) == want_pages
                        and all("includeClusterPods=true" in p and "limit=100" in p for _, p, _ in lists), f"{len(lists)} of {want_pages}")
            no_env(cases, tag, kit, out, err, str(code))
            # the budget still counts every pod of the name that does not read EXITED or TERMINATED
            proj = budget.projection()
            counted = sum(1 for r in proj["running"] if r["name"] == NAME)
            still = sum(1 for p in mine if fake.find(p["id"])["status"] not in ("EXITED", "TERMINATED"))
            cases.check(f"{tag}: the budget counts each named pod that is not EXITED or TERMINATED", counted == still,
                        f"counted {counted}, still up {still}")

    # R2: the suffix moves once per orphan call, from each earlier value; then the next reconcile is clean
    for previous, want in ((None, "-r2"), ("", "-r2"), ("-r2\n", "-r3"), ("-r9\n", "-r10"), ("-r10\n", "-r11"), ("-r41", "-r42")):
        kit = c.new_kit("orphan")
        host, budget = c.load(kit)
        folder = kit / "hosts" / H
        folder.mkdir(parents=True)
        if previous is not None:
            (folder / "attempt.txt").write_text(previous)
        name = host.name_of(H)
        # (my first run kept others()'s pod named NAME-r2 here: it IS a pod of the host's next name, so the kit
        # rightly stopped it; that pod is left out of this case)
        rest = [p for p in others() if p["id"] != "o-2"]
        fake = c.Fake(pods=[c.pod(f"s-{i}", name, "RUNNING") for i in range(3)] + rest, page_size=2).install(host)
        (folder / "create-intent.json").write_text(json.dumps({"cap_stop_utc": "2026-11-29T20:00:00+00:00"}))
        code, out, err = run(host, "reconcile", H)
        tag = f"R2 from {previous!r}"
        cases.check(f"{tag}: one move for three pods", (folder / "attempt.txt").read_text() == want + "\n"
                    and len((folder / "orphans.jsonl").read_text().splitlines()) == 3
                    and code == "a pod with this host's name existed without pod.json: it was stopped: stop confirmed for 3 of 3 (orphans.jsonl)",
                    repr(((folder / "attempt.txt").read_text(), code)))
        cases.check(f"{tag}: the intent is NOT archived by the orphan exit", (folder / "create-intent.json").exists(), "")
        cases.check(f"{tag}: the new name", host.name_of(H) == NAME + want, host.name_of(H))
        calls = len(fake.calls)
        code2, out, err = run(host, "reconcile", H)
        archived = sorted(p.name for p in folder.iterdir() if p.name.startswith("create-intent-failed-"))
        cases.check(f"{tag}: the next reconcile is clean, archives the intent and stops nothing", code2 == 0 and len(archived) == 1
                    and not (folder / "create-intent.json").exists() and (folder / "attempt.txt").read_text() == want + "\n"
                    and fake.kinds[calls:] == ["list"] * 5 and len((folder / "orphans.jsonl").read_text().splitlines()) == 3,
                    repr((code2, archived, fake.kinds[calls:])))

    # R3: no pod of the name: the earlier attempt's three records are renamed, never deleted; nothing is stopped
    kit, host, budget, fake, log = world("orphan", pods=others(), page_size=3)
    folder = kit / "hosts" / H
    folder.mkdir(parents=True, exist_ok=True)
    for name in ("create-intent.json", "create-result.json", "timer-settings.json"):
        (folder / name).write_text(json.dumps({"n": name}))
    code, out, err = run(host, "reconcile", H)
    names = sorted(p.name for p in folder.iterdir())
    cases.check("R3 archive: three renamed files, no stop", code == 0 and len(names) == 3 and all("-failed-" in n for n in names)
                and fake.sent("action") == [], repr((code, names)))
    cases.check("R3 the archived intent is no longer counted", budget.pending_intents(__import__("datetime").datetime.now(__import__("datetime").timezone.utc)) == [], "")
    # R3b: a listing that is not complete: nothing archived, nothing stopped, the intent stays counted
    for label, forced in (("page 2 fails", [None, (500, {"detail": c.REPLY_CANARY})]),
                          ("page 2 has no pagination", [None, (200, {"pods": []})]),
                          ("page 2 repeats the cursor", "repeat")):
        kit, host, budget, fake, log = world("orphan", pods=others() + [c.pod("late", NAME, "RUNNING")], page_size=3)
        folder = kit / "hosts" / H
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "create-intent.json").write_text(json.dumps({"cap_stop_utc": "2099-01-01T00:00:00+00:00"}))
        if forced == "repeat":
            fake.script["list"] = [None, (200, {"pods": [], "pagination": {"hasNextPage": True, "nextCursor": "c=3&/+true|100"}})]
        else:
            fake.script["list"] = list(forced)
        code, out, err = run(host, "reconcile", H)
        cases.check(f"R3b {label}: refuses; the named pod on the last page is not missed silently", str(code).startswith("cannot list pods (")
                    and (folder / "create-intent.json").exists() and fake.sent("action") == [] and not (folder / "attempt.txt").exists(),
                    repr(code))
        no_env(cases, f"R3b {label}", kit, out, err, str(code))

    # R5 (observation): is a pod's orphans.jsonl line on disk while the next pod is being stopped?
    kit, host, budget, fake, log = world("orphan", pods=[c.pod("a", NAME, "RUNNING"), c.pod("b", NAME, "ERROR")])
    code, out, err = run(host, "reconcile", H)
    seen = [e[2]["orphan_lines_on_disk"] for e in log if e[0] == "api" and e[1] == "action"]
    cases.check("R5 (observation, expected False): the first pod's line is on disk during the second pod's stop", True,
                f"lines on disk at each stop action: {seen}; the second stop slept {sum(fake.slept)} s in all")
    print("R5 lines on disk at each stop action:", seen, "sleeps", fake.slept)

    # R6: a named pod without an id does not keep the others from being stopped
    for first in (True, False):
        noid = c.pod(None, NAME, "RUNNING")
        good = c.pod("g", NAME, "RUNNING")
        kit, host, budget, fake, log = world("orphan", pods=[noid, good] if first else [good, noid])
        code, out, err = run(host, "reconcile", H)
        lines = [json.loads(x) for x in (kit / "hosts" / H / "orphans.jsonl").read_text().splitlines()]
        cases.check(f"R6 a named pod without an id ({'first' if first else 'last'}): the other is stopped, text says 1 of 2",
                    fake.find("g")["status"] == "EXITED" and len(lines) == 2
                    and code == "a pod with this host's name existed without pod.json: NOT every stop is confirmed: stop confirmed for 1 of 2 (orphans.jsonl)",
                    repr(code))

    # R7: a cluster member pod of the name is seen (includeClusterPods=true) and gets its stop
    kit, host, budget, fake, log = world("orphan", pods=[c.pod("cl", NAME, "RUNNING", cluster={"id": "cluster-1"})] + others())
    code, out, err = run(host, "reconcile", H)
    cases.check("R7 a cluster member pod of the name is found and stopped", fake.find("cl")["status"] == "EXITED"
                and "stop confirmed for 1 of 1" in str(code), repr(code))
    # R8: the stop action is ACCEPTED (200) but the pod never reads EXITED (v2's status is the observed state): the
    # exit text must not say "it was stopped"; reconcile, and a create whose reply failed
    for kind, stay in (("stays RUNNING", lambda p: p["status"]), ("goes to STARTING", lambda p: "STARTING"),
                       ("goes to ERROR", lambda p: "ERROR"), ("goes to TERMINATED", lambda p: "TERMINATED")):
        kit, host, budget, fake, log = world("orphan", pods=[c.pod("a", NAME, "RUNNING"), c.pod("b", NAME, "PROVISIONING")] + others())
        fake.stop_to = lambda p, stay=stay: "EXITED" if p["id"] == "a" else stay(p)
        code, out, err = run(host, "reconcile", H)
        lines = [json.loads(x) for x in (kit / "hosts" / H / "orphans.jsonl").read_text().splitlines()]
        cases.check(f"R8 reconcile, an accepted stop whose pod {kind}: 'NOT every stop is confirmed ... 1 of 2'",
                    code == "a pod with this host's name existed without pod.json: NOT every stop is confirmed: stop confirmed for 1 of 2 (orphans.jsonl)"
                    and [x["stop"]["confirmed"] for x in lines] == [True, False] and [x["stop"]["status"] for x in lines] == [200, 200]
                    and fake.kinds.count("action") == 2 and fake.kinds.count("read") == 1 + 12, repr((code, fake.kinds.count("read"))))
        kit, host, budget, fake, log = world("orphan")
        fake.stop_to = stay

        def reply(fake_, body):
            fake_.pods.append(c.pod("made", body["name"], "PROVISIONING"))
            return 500, {"title": "x", "detail": c.REPLY_CANARY}
        fake.create_reply = reply
        code, out, err = run(host, "create", H)
        cases.check(f"R8 create (reply failed), an accepted stop whose pod {kind}: 'NOT every stop is confirmed ... 0 of 1'",
                    code == "the create reply failed but the pod exists: NOT every stop is confirmed: stop confirmed for 0 of 1 (orphans.jsonl)",
                    repr(code))
    return cases.done(OUT)


if __name__ == "__main__":
    sys.exit(main())
