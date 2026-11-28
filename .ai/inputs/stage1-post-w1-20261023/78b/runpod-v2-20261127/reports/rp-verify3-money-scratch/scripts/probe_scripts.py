"""Item 4 (the scripts' REAL exit statuses): budget.py check, budget.py, account.py and host.py run as __main__ in a
child process (scripts/drive.py), over a listing that is whole, fails, or is not complete, and over a GraphQL reply
that fails. A listing that fails or is not complete must refuse with an exit that is not 0 and not 3."""
import json
import pathlib
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as c

OUT = c.S / "out" / "probe-scripts.json"
H = c.HOST
NAME = "attribution-s78-" + H
ERR = {"title": "T " + c.REPLY_CANARY, "status": 500, "detail": "D " + c.REPLY_CANARY}


def drive(tag: str, scenario: dict, script: str, *args, prepare=None):
    kit = c.new_kit("scripts-" + tag)
    if prepare:
        prepare(kit)
    path = kit.parents[1] / "scenario.json"
    path.write_text(json.dumps(scenario))
    done = subprocess.run([sys.executable, "-B", str(c.S / "scripts" / "drive.py"), str(path), str(kit), script, *args],
                          capture_output=True, text=True, timeout=120, cwd=str(kit))
    calls = json.loads(pathlib.Path(str(path) + ".calls.json").read_text())
    return kit, done.returncode, done.stdout, done.stderr, calls


def pods_many(n: int) -> list:
    return [c.pod(f"p-{i}", f"pod-{i}", "EXITED") for i in range(n)]


LISTING_FAULTS = {
    "page 1: 500": {"script": {"list": [[500, ERR]]}},
    "page 1: 401": {"script": {"list": [[401, ERR]]}},
    "page 1: 403": {"script": {"list": [[403, ERR]]}},
    "page 1: 413": {"script": {"list": [[413, ERR]]}},
    "page 1: 422": {"script": {"list": [[422, ERR]]}},
    "page 1: 429": {"script": {"list": [[429, ERR]]}},
    "page 1: 503 with a gateway's page": {"script": {"list": [[503, {"bytes": "<html>" + c.REPLY_CANARY + "</html>"}]]}},
    "page 1: no reply": {"script": {"list": [{"raise": "URLError"}]}},
    "page 1: a timeout": {"script": {"list": [{"raise": "timeout"}]}},
    "page 1: a reply cut short": {"script": {"list": [{"raise": "IncompleteRead"}]}},
    # (my first run named these "of 3" and forced a third page that the 3 pods on pages of 2 never have: the listing
    # was whole and the kit rightly answered; corrected to the two pages there are, and a 3-page case on pages of 1)
    "page 2 of 2: 500": {"page_size": 2, "script": {"list": [None, [500, ERR]]}},
    "page 2 of 2: no reply": {"page_size": 2, "script": {"list": [None, {"raise": "URLError"}]}},
    "page 3 of 3: no reply": {"page_size": 1, "script": {"list": [None, None, {"raise": "URLError"}]}},
    "page 3 of 3: 429": {"page_size": 1, "script": {"list": [None, None, [429, ERR]]}},
    "200 with a bare list (v1's form)": {"script": {"list": [[200, [c.pod("r", "running-pod", "RUNNING")]]]}},
    "200 without pagination": {"script": {"list": [[200, {"pods": [c.pod("r", "running-pod", "RUNNING")]}]]}},
    "200 with pagination null": {"script": {"list": [[200, {"pods": [], "pagination": None}]]}},
    "200 with pagination a list": {"script": {"list": [[200, {"pods": [], "pagination": []}]]}},
    "hasNextPage is the text 'false'": {"script": {"list": [[200, {"pods": [], "pagination": {"hasNextPage": "false", "nextCursor": None}}]]}},
    "hasNextPage null": {"script": {"list": [[200, {"pods": [], "pagination": {"hasNextPage": None, "nextCursor": None}}]]}},
    "hasNextPage 0": {"script": {"list": [[200, {"pods": [], "pagination": {"hasNextPage": 0, "nextCursor": None}}]]}},
    "hasNextPage absent": {"script": {"list": [[200, {"pods": [], "pagination": {"nextCursor": None}}]]}},
    "hasNextPage true, cursor null": {"script": {"list": [[200, {"pods": [], "pagination": {"hasNextPage": True, "nextCursor": None}}]]}},
    "hasNextPage true, cursor empty": {"script": {"list": [[200, {"pods": [], "pagination": {"hasNextPage": True, "nextCursor": ""}}]]}},
    "hasNextPage true, cursor a number": {"script": {"list": [[200, {"pods": [], "pagination": {"hasNextPage": True, "nextCursor": 7}}]]}},
    "the same cursor twice": {"repeat": ["list", [200, {"pods": [], "pagination": {"hasNextPage": True, "nextCursor": "again"}}]]},
    "an item that is not an object": {"script": {"list": [[200, {"pods": [c.pod("r", "x", "RUNNING"), "pod-id-only"], "pagination": {"hasNextPage": False, "nextCursor": None}}]]}},
    "pods null": {"script": {"list": [[200, {"pods": None, "pagination": {"hasNextPage": False, "nextCursor": None}}]]}},
    "pods an object": {"script": {"list": [[200, {"pods": {"a": 1}, "pagination": {"hasNextPage": False, "nextCursor": None}}]]}},
    "a whole listing under 206": {"script": {"list": [[206, {"pods": [], "pagination": {"hasNextPage": False, "nextCursor": None}}]]}},
    "a whole listing under 201": {"script": {"list": [[201, {"pods": [], "pagination": {"hasNextPage": False, "nextCursor": None}}]]}},
    "200 with a body that is not JSON": {"script": {"list": [[200, {"bytes": "<html>ok " + c.REPLY_CANARY + "</html>"}]]}},
    "200 with no body": {"script": {"list": [[200, {"bytes": ""}]]}},
    "200 with null": {"script": {"list": [[200, {"bytes": "null"}]]}},
    "more than 50 pages (60 pods on pages of 1)": {"page_size": 1, "pods": pods_many(60)},
}
GRAPHQL_FAULTS = {
    "500": [500, {"errors": [{"message": c.REPLY_CANARY}]}],
    "200 with errors and no data": [200, {"errors": [{"message": "x"}]}],
    "data null": [200, {"data": None}],
    "myself null": [200, {"data": {"myself": None}}],
    "clientBalance null": [200, {"data": {"myself": {"clientBalance": None, "currentSpendPerHr": 0}}}],
    "clientBalance a text": [200, {"data": {"myself": {"clientBalance": "9.41", "currentSpendPerHr": 0}}}],
    "clientBalance absent": [200, {"data": {"myself": {"currentSpendPerHr": 0}}}],
    "a body that is not JSON": [200, {"bytes": "<html></html>"}],
    "no reply": {"raise": "URLError"},
}


def main() -> int:
    cases = c.Cases("probe_scripts")
    running = [c.pod("r1", "a-running-pod", "RUNNING", cost=2.19), c.pod("r2", "a-starting-pod", "PROVISIONING", cost=None),
               c.pod("e1", "attribution-probe-sp-ho-canary", "EXITED", cost=2.19)]
    # ---- budget.py check: allowed, refused, and the cent between them (2 counted pods: 15 h x 2.19 + 15 h x 10) ----
    committed = round(15 * 2.19, 2) + 150.0
    need = round(8.5 * 1.85, 2)
    for cents, want in ((0, 0), (-1, 3), (5000, 0), (-5000, 3)):
        balance = round(committed + need + 6.0 + cents / 100, 2)
        kit, code, out, err, calls = drive("check", {"pods": running, "balance": balance, "page_size": 2}, "budget.py", "check", "8.5", "1.85")
        lines = (kit / "budget-checks.jsonl").read_text().splitlines() if (kit / "budget-checks.jsonl").exists() else []
        printed = json.loads(out) if out.strip() else {}
        cases.check(f"check at balance {balance}: exit {want}", code == want and len(lines) == 1 and printed.get("allowed") is (want == 0)
                    and printed.get("committed_upper_usd") == committed and calls["kinds"] == ["graphql", "list", "list"],
                    f"exit {code}, out {out.strip()[:200]}, err {err.strip()[-200:]}")
        cases.check(f"check at balance {balance}: no env value", c.REPLY_CANARY not in out + err and c.files_holding(kit, c.REPLY_CANARY) == [], "")
    # the exact boundary (my first form of this case was a cent away from equality, so it had no teeth for ">=" against
    # ">"): one EXITED pod only, committed 0; a new pod of 2 h at $1.50 needs exactly 3.00; balance 9.00 leaves exactly 6.00
    for balance, want in ((9.0, 0), (8.99, 3), (9.01, 0)):
        kit, code, out, err, calls = drive("check", {"pods": [running[2]], "balance": balance}, "budget.py", "check", "2", "1.5")
        printed = json.loads(out) if out.strip() else {}
        cases.check(f"check 2 h x $1.50 at balance {balance} (free - need {'=' if balance == 9.0 else '!='} the $6 reserve): exit {want}",
                    code == want and printed.get("allowed") is (want == 0) and printed.get("committed_upper_usd") == 0
                    and printed.get("new_pod_upper_usd") == 3.0, f"exit {code}, out {out.strip()[:200]}")
    # ---- a listing that fails or is not complete: budget.py check, budget.py, account.py, host.py reconcile/create ----
    for label, scenario in LISTING_FAULTS.items():
        base = {"pods": running, "balance": 100000.0, **scenario}
        kit, code, out, err, calls = drive("fault", base, "budget.py", "check", "8.5", "1.85")
        cases.check(f"budget.py check, {label}: exit is not 0 and not 3; no log line; nothing 'allowed'",
                    code not in (0, 3) and not (kit / "budget-checks.jsonl").exists() and "allowed" not in out
                    and "cannot list pods" in err, f"exit {code}; out {out.strip()[:120]!r}; err {err.strip()[-160:]!r}")
        cases.check(f"budget.py check, {label}: no env value printed or saved", c.REPLY_CANARY not in out + err
                    and c.files_holding(kit, c.REPLY_CANARY) == [], (out + err)[-200:])
        kit, code, out, err, calls = drive("fault", base, "budget.py")
        cases.check(f"budget.py (projection), {label}: exit is not 0; no projection printed", code not in (0, 3) and "committed_upper_usd" not in out,
                    f"exit {code}; out {out.strip()[:120]!r}")
        kit, code, out, err, calls = drive("fault", base, "account.py")
        saved = json.loads((kit / "account-latest.json").read_text()) if (kit / "account-latest.json").exists() else None
        printed = json.loads(out) if out.strip().startswith("{") else None
        cases.check(f"account.py, {label}: exit not 0; the file and the summary say the pods are NOT known",
                    code != 0 and saved is not None and saved["pods"] is None and saved["pods_status"] != 200
                    and printed is not None and printed["pods"] is None and printed["running"] is None
                    and "NOT known" in err, f"exit {code}; saved {saved}; printed {printed}; err {err.strip()[-120:]!r}")
        cases.check(f"account.py, {label}: no env value printed or saved", c.REPLY_CANARY not in out + err
                    and c.files_holding(kit, c.REPLY_CANARY) == [], (out + err)[-200:])
        kit, code, out, err, calls = drive("fault", {**base, "subprocess": "ok"}, "host.py", "create", H)
        cases.check(f"host.py create, {label}: exit not 0, no create call, no intent", code != 0 and "create" not in calls["kinds"]
                    and not (kit / "hosts" / H / "create-intent.json").exists(), f"exit {code}; kinds {calls['kinds'][:6]}; err {err.strip()[-120:]!r}")
    # ---- the boundary: exactly 50 pages is a whole listing ------------------------------------------------------
    kit, code, out, err, calls = drive("pages50", {"pods": pods_many(49) + [c.pod("r", "last-pod-running", "RUNNING", cost=2.0)], "page_size": 1,
                                                  "balance": 1000.0}, "budget.py", "check", "1", "1.85")
    printed = json.loads(out) if out.strip() else {}
    cases.check("exactly 50 pages: a whole listing, the pod on the last page is counted", code == 0 and printed.get("committed_upper_usd") == 30.0
                and calls["kinds"].count("list") == 50, f"exit {code}; {out.strip()[:160]}")
    kit, code, out, err, calls = drive("pages51", {"pods": pods_many(50) + [c.pod("r", "last-pod-running", "RUNNING", cost=2.0)], "page_size": 1,
                                                  "balance": 1000.0}, "budget.py", "check", "1", "1.85")
    cases.check("51 pages: refused, never a shorter list", code not in (0, 3) and "allowed" not in out and calls["kinds"].count("list") == 50,
                f"exit {code}; {out.strip()[:160]}")
    # ---- the GraphQL balance fails --------------------------------------------------------------------------------
    for label, forced in GRAPHQL_FAULTS.items():
        kit, code, out, err, calls = drive("gql", {"pods": running, "script": {"graphql": [forced]}}, "budget.py", "check", "8.5", "1.85")
        cases.check(f"budget.py check, GraphQL {label}: exit is not 0 and not 3; no log line", code not in (0, 3)
                    and not (kit / "budget-checks.jsonl").exists() and "allowed" not in out, f"exit {code}; out {out.strip()[:100]!r}")
        cases.check(f"budget.py check, GraphQL {label}: no reply text printed", c.REPLY_CANARY not in out + err, (out + err)[-300:])
    # ---- no key --------------------------------------------------------------------------------------------------
    for script, args in (("budget.py", ["check", "8.5", "1.85"]), ("account.py", []), ("host.py", ["reconcile", H])):
        kit, code, out, err, calls = drive("nokey", {"pods": running, "no_key": True}, script, *args)
        cases.check(f"{script} without the key: exit not 0 and not 3, no call", code not in (0, 3) and calls["kinds"] == []
                    and "RUNPOD_OPERATOR_API_KEY is not set" in err, f"exit {code}")
    # ---- account.py on a whole listing -------------------------------------------------------------------------
    kit, code, out, err, calls = drive("account", {"pods": running + [c.pod("cl", "a-cluster-member", "STARTING", cost=3.0, cluster={"id": "c1"})],
                                                  "page_size": 2}, "account.py")
    saved = json.loads((kit / "account-latest.json").read_text())
    printed = json.loads(out)
    cases.check("account.py, a whole listing over 2 pages", code == 0 and saved["pods_status"] == 200 and len(saved["pods"]) == 4
                and printed["pods"] == 4 and printed["running"] == [["a-running-pod", 2.19], ["a-starting-pod", None], ["a-cluster-member", 3.0]]
                and all(set(r) == {"name", "status", "costPerHr", "volumeInGb"} for r in saved["pods"]), f"exit {code}; {out}")
    cases.check("account.py, a whole listing: no env value", c.REPLY_CANARY not in out + err and c.files_holding(kit, c.REPLY_CANARY) == [], "")
    kit, code, out, err, calls = drive("account", {"pods": []}, "account.py")
    saved, printed = json.loads((kit / "account-latest.json").read_text()), json.loads(out)
    cases.check("account.py, a whole listing that is empty", code == 0 and saved["pods"] == [] and saved["pods_status"] == 200
                and printed["pods"] == 0 and printed["running"] == [], out)
    # ---- host.py's exits as launch.py reads them -----------------------------------------------------------------
    kit, code, out, err, calls = drive("host", {"pods": running, "subprocess": "ok"}, "host.py", "create", H)
    cases.check("host.py create, the usual case: exit 0 and pod.json", code == 0 and (kit / "hosts" / H / "pod.json").exists()
                and c.REPLY_CANARY not in out + err and c.REQUEST_CANARY not in out + err, f"exit {code}; err {err[-200:]}")
    kit, code, out, err, calls = drive("host", {"pods": running + [c.pod("orph", NAME, "RUNNING")], "subprocess": "ok"}, "host.py", "reconcile", H)
    cases.check("host.py reconcile with an untracked pod: exit 1, the text on stderr", code == 1 and
                err.strip().endswith("a pod with this host's name existed without pod.json: it was stopped: stop confirmed for 1 of 1 (orphans.jsonl)"),
                f"exit {code}; {err.strip()[-200:]}")
    kit, code, out, err, calls = drive("host", {"pods": running + [c.pod("orph", NAME, "ERROR")], "subprocess": "ok"}, "host.py", "reconcile", H)
    cases.check("host.py reconcile with an untracked pod in ERROR: exit 1, 'NOT every stop is confirmed'", code == 1 and
                err.strip().endswith("NOT every stop is confirmed: stop confirmed for 0 of 1 (orphans.jsonl)")
                and calls["kinds"].count("action") == 5 and calls["kinds"].count("read") == 12
                and calls["slept"] == [5, 10, 20, 40, 60] + [10] * 12, f"exit {code}; {err.strip()[-200:]}; {calls['slept']}")
    kit, code, out, err, calls = drive("host", {"pods": running, "subprocess": "ok"}, "host.py", "reconcile", H)
    cases.check("host.py reconcile with no pod of the name: exit 0", code == 0 and calls["kinds"] == ["list"], f"exit {code}")

    def tracked(kit, pod_id="t1"):
        (kit / "hosts" / H).mkdir(parents=True)
        (kit / "hosts" / H / "pod.json").write_text(json.dumps({"id": pod_id, "name": NAME, "cap_stop_utc": "2099-01-01T00:00:00+00:00"}))
    for status, want in (("RUNNING", 0), ("PROVISIONING", 0), ("STARTING", 0), ("ERROR", 1), ("TERMINATED", 1), ("EXITED", 0)):
        kit, code, out, err, calls = drive("host", {"pods": [c.pod("t1", NAME, status)]}, "host.py", "stop", H, prepare=tracked)
        result = json.loads(out) if out.strip().startswith("{") else {}
        lines = (kit / "hosts" / H / "stops.jsonl").read_text().splitlines()
        cases.check(f"host.py stop of a {status} pod: exit {want}, confirmed {want == 0}, one stops.jsonl line",
                    code == want and result.get("confirmed") is (want == 0) and len(lines) == 1
                    and all(b == {"action": "stop"} for b in calls["bodies"] if b is not None), f"exit {code}; {out.strip()}")
    kit, code, out, err, calls = drive("host", {"pods": [c.pod("t1", NAME, "RUNNING")], "stop_to": "RUNNING"}, "host.py", "stop", H, prepare=tracked)
    cases.check("host.py stop when the pod stays RUNNING after an accepted action: exit 1, confirmed false", code == 1
                and json.loads(out)["confirmed"] is False and calls["kinds"].count("read") == 12, f"exit {code}; {out.strip()}")
    return cases.done(OUT)


if __name__ == "__main__":
    sys.exit(main())
