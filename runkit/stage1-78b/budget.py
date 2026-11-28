"""Budget guard for the 7-8B kit (administrative; reads the account, changes nothing). It is the stage-1 kit's
budget.py, which came from runkit/family-probe/budget.py ([D9] B-7), with the rule changes named below (R-91: which
pods count and at what price; R-93: a pod id recorded in two kit folders). The caps it reads come from this kit and
from every kit folder beside it (KITS_GLOB).

The user's rule (5 Oct 2026): do the most possible with the current balance, and lose nothing if the funding runs out.
So a pod may be created only if, after counting every running pod of this account at its full remaining stop-timer
cap (a conservative upper bound; a pod without a known cap, or still running after its cap, counts for
CAP_FALLBACK_H hours), plus the new pod at its
full cap, the balance stays at or above RESERVE_USD. Stopped pods' storage is small and covered by the reserve.

RunPod REST v2 (the lead's ruling R-91, 27 Nov 2026; this file is no longer the stage-1 kit's byte for byte, KITS_GLOB
and LOCK_NAME are unchanged). The pods come from host.list_pods(): GET https://api.runpod.io/v2/pods over every page,
each pod as the kit's record (host.record_of(): desiredStatus is v2's status, costPerHr is v2's cost). A pod counts as
running unless its status is one of NOT_RUNNING: EXITED (stopped) or TERMINATED (deleted), the two statuses the v2
specification defines as not running. PROVISIONING, STARTING, RUNNING, ERROR, a status this kit does not know and a
missing status all count, at the full remaining cap (or CAP_FALLBACK_H): a pod that is starting is never left out of
the committed spend. The balance stays on GraphQL (R-91: it works, and it is this guard's tested path). REST v2 has a
balance route too: GET /v2/billing/balance (balanceAmount) and GET /v2/account/limits (spendRate.current) answered 200
on 28 Nov 2026 (the lead's read-only calls). They are the fallback if GraphQL stops working; this file does not call
them.

A counted pod's price (counted_price(); R-91 fix round 1, RV-1): its record's costPerHr when that is a finite number
above 0. A pod without one (no cost, null, 0, a negative number, a boolean, text, NaN, an infinite or too large number)
counts at MAX_PRICE ($10/h, the create-time limit: host.py stops any pod of a kit priced above it), never at $0: a pod
that is in the list is in the money too.

    python3.11 budget.py                       print the projection
    python3.11 budget.py check HOURS PRICE     exit 0 if a new pod of HOURS at PRICE $/h is allowed, else 3

Review fix 12: a create-intent.json without a pod.json, in any kit, is a pod whose create may be in flight; it counts
at PLANNING_PRICE (stage1_rules.PLANNING_PRICE_USD, [D20]) until its cap. launch.py and host.py extend-cap hold lock() (one shared lock file beside the kits) from
the check through the create or the extension, so two launches can never both pass on the same free balance.
"""
import contextlib, datetime as dt, fcntl, json, math, os, pathlib, sys, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stage1_rules as rules  # noqa: E402  (the one constants block)

RESERVE_USD = rules.RESERVE_USD
CAP_FALLBACK_H = 15.0              # a counted pod with no known cap counts at 15 h
PLANNING_PRICE = rules.PLANNING_PRICE_USD   # [D20]: an intent without a pod counts at the planning price
LOCK_NAME = "family-probe-budget.lock"
GRAPHQL = "https://api.runpod.io/graphql"   # rp-migrate: keep-v1 (GraphQL balance kept by R-91; REST v2's /billing/balance measured 28 Nov 2026 as the fallback)
NOT_RUNNING = ("EXITED", "TERMINATED")      # v2 statuses that are not running; every other value counts (R-91 point 6)
MAX_PRICE = rules.MAX_PRICE_USD             # $10/h, the create-time limit: what a counted pod WITHOUT a price counts at


@contextlib.contextmanager
def lock():
    """An exclusive lock on the one lock file beside the kits (LOCK_NAME): every kit folder that KITS_GLOB matches
    takes the same file (blocks until it is free)."""
    path = HERE.parent / LOCK_NAME
    with open(path, "a") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)
KITS_GLOB = ("family-probe-*", "gate-b-olmo*", "stage1-olmo*")   # every family-probe, Gate B and stage-1 working copy beside this kit


def call(method, url, payload=None):
    key = os.environ.get("RUNPOD_OPERATOR_API_KEY", "").strip()
    if not key:
        raise SystemExit("RUNPOD_OPERATOR_API_KEY is not set (source the secrets file)")
    req = urllib.request.Request(url, method=method, data=None if payload is None else json.dumps(payload).encode(),
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                          "Accept": "application/json", "User-Agent": "attribution-gate-b"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"null")


def kit_folders() -> list[pathlib.Path]:
    """This kit's folder and every folder beside it that one of KITS_GLOB's patterns matches: family-probe-* (this
    kit's own working copies are among them), gate-b-olmo* and stage1-olmo*."""
    folders = {HERE.resolve()}
    folders.update(p.resolve() for pattern in KITS_GLOB for p in HERE.parent.glob(pattern) if p.is_dir())
    return sorted(folders)


def caps_by_pod_id() -> dict:
    """pod id -> the later of its recorded cap and its host's cap-override.json, over every kit. A pod id that is
    recorded in more than one kit folder (a copied hosts folder) keeps the LATEST of those caps, whichever folder
    sorts last (R-93, VM-8). The caps are compared as times, in two places: a recorded cap with the stop time of the
    cap-override.json in its host folder, and the caps of one pod id in two kit folders (each after its override).
    A comparison raises TypeError when exactly one of its two times has a zone, and ValueError when one of them is
    a text that is not a time: budget.py then ends non-zero (not the guard's own exit 3), which every caller takes
    as a refusal, for a stopped pod too, because the records are compared before any pod's status is looked at
    (R-94, VX-4: the safe side, kept on purpose). Two times that both have no zone compare as written, with no
    error. So, for a cap without a zone (fix round 6, VY-4; fix round 7, VZ-5):
    (a) exactly one of the two caps of one pod id has no zone, or one of them is not a time: this function raises,
        and the guard refuses for a counted pod and for a stopped one;
    (b) both caps of one pod id have no zone, and no cap-override.json with a zone lies beside either: they compare
        as written, the later one is kept, and the guard refuses only for a counted pod (hours_left() raises
        TypeError for a cap without a zone), not for a stopped one;
    (c) a cap without a zone in a host folder that also holds a cap-override.json (host.py extend-cap saves the pod
        timer's stop time there; the timer writes it with a zone): the override's comparison raises, with one record
        of the pod id or with two, and the guard refuses for a stopped pod too.
    A cap that meets no comparison (one record, no override) is not read as a time here: hours_left() reads it, for
    a counted pod only."""
    out = {}
    for kit in kit_folders():
        for p in (kit / "hosts").glob("*/pod.json"):
            rec = json.loads(p.read_text())
            if not (rec.get("id") and rec.get("cap_stop_utc")):
                continue
            cap = rec["cap_stop_utc"]
            override = p.parent / "cap-override.json"
            if override.exists():
                later = json.loads(override.read_text()).get("stop_at_utc")
                if later and dt.datetime.fromisoformat(later.replace("Z", "+00:00")) > dt.datetime.fromisoformat(cap):
                    cap = later.replace("Z", "+00:00")
            earlier = out.get(rec["id"])                # R-93 (VM-8): the same pod id in another kit folder
            if earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier):
                out[rec["id"]] = cap
    return out


def pending_intents(now: dt.datetime) -> list[dict]:
    """create-intent.json files without a pod.json, over every kit: each at PLANNING_PRICE until its cap."""
    out = []
    for kit in kit_folders():
        for intent in (kit / "hosts").glob("*/create-intent.json"):
            if (intent.parent / "pod.json").exists():
                continue
            record = json.loads(intent.read_text())
            cap = record.get("cap_stop_utc")
            hours = (dt.datetime.fromisoformat(cap) - now).total_seconds() / 3600 if cap else CAP_FALLBACK_H
            hours = hours if hours > 0 else 0.0
            # rp-migrate: ignore start (the kit's record keys, not API fields)
            out.append({"name": f"intent:{kit.name}/{intent.parent.name}", "costPerHr": PLANNING_PRICE,
                        "hours_left_upper": round(hours, 2), "committed_usd": round(hours * PLANNING_PRICE, 2)})
            # rp-migrate: ignore end
    return out


def hours_left(cap: str | None, now: dt.datetime) -> float:
    """Upper bound of a counted pod's remaining hours (since R-91 every pod that counts_as_running(): RUNNING,
    PROVISIONING, STARTING, ERROR, an unknown or a missing status): until its recorded cap, or CAP_FALLBACK_H when no
    cap is recorded OR the recorded cap has passed (a pod still up after its cap means its stop timer failed). A cap
    without a zone raises TypeError (the clock has one): the guard then ends non-zero, a refusal."""
    if not cap:
        return CAP_FALLBACK_H
    hours = (dt.datetime.fromisoformat(cap) - now).total_seconds() / 3600
    return hours if hours > 0 else CAP_FALLBACK_H


def counts_as_running(status) -> bool:
    """Whether a pod of this status is counted in the committed spend: every status but EXITED and TERMINATED (a
    missing or unknown status counts; so do PROVISIONING, STARTING and ERROR)."""
    return not (isinstance(status, str) and status in NOT_RUNNING)


def counted_price(price) -> float:
    """The hourly price a counted pod adds to the committed spend: ``price`` (the record's costPerHr, v2's cost) when
    it is a finite number above 0, else MAX_PRICE. So a pod without a price never counts at $0, and a negative price
    never lowers the committed spend."""
    try:
        if isinstance(price, (int, float)) and not isinstance(price, bool) and math.isfinite(price) and price > 0:
            return price
    except OverflowError:                   # an integer too large for a float is not a price either
        pass
    return MAX_PRICE


def list_pods() -> list:
    """Every pod of the account as the kit's record, over every page (host.list_pods(); a listing that failed or is
    not complete exits non-zero, which every caller of this guard takes as a refusal). host.py imports this module, so
    it is imported here at the call."""
    import host
    return host.list_pods()


def projection() -> dict:
    # rp-migrate: keep-v1 start (GraphQL balance kept by R-91; REST v2's /billing/balance measured 28 Nov 2026 as the fallback)
    me = call("POST", GRAPHQL, {"query": "query { myself { clientBalance currentSpendPerHr } }"})["data"]["myself"]
    # rp-migrate: keep-v1 end
    pods = list_pods()
    # rp-migrate: ignore start (the kit's record keys, not API fields)
    now = dt.datetime.now(dt.timezone.utc); caps = caps_by_pod_id(); running = []
    for p in pods:
        if not counts_as_running(p.get("desiredStatus")):
            continue
        hours = hours_left(caps.get(p.get("id")), now)
        price = counted_price(p.get("costPerHr"))       # never $0: a pod without a price counts at MAX_PRICE
        running.append({"name": p.get("name"), "costPerHr": price, "hours_left_upper": round(hours, 2),
                        "committed_usd": round(hours * price, 2)})
    # rp-migrate: ignore end
    running += pending_intents(now)
    committed = sum(r["committed_usd"] for r in running)
    return {"utc": now.isoformat(timespec="seconds"), "balance": round(me["clientBalance"], 2), "spend_per_hr": me["currentSpendPerHr"],
            "running": running, "committed_upper_usd": round(committed, 2),
            "free_after_commitments_usd": round(me["clientBalance"] - committed, 2), "reserve_usd": RESERVE_USD}


def main() -> int:
    proj = projection()
    if len(sys.argv) >= 4 and sys.argv[1] == "check":
        hours, price = float(sys.argv[2]), float(sys.argv[3])
        need = hours * price
        ok = proj["free_after_commitments_usd"] - need >= RESERVE_USD
        proj.update(new_pod_upper_usd=round(need, 2), allowed=ok)
        with open(HERE / "budget-checks.jsonl", "a") as f:
            f.write(json.dumps(proj) + "\n")
        print(json.dumps({k: proj[k] for k in ("balance", "committed_upper_usd", "new_pod_upper_usd", "reserve_usd", "allowed")}))
        return 0 if ok else 3
    print(json.dumps(proj, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
