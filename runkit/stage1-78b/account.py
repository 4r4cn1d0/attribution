"""Read-only account check: balance, spend rate and pods (administrative; changes nothing).

    python3.11 account.py

Uses RUNPOD_OPERATOR_API_KEY (the user's secrets file) only in the Authorization header. Writes
account-latest.json (no secrets) and prints a short summary.

RunPod REST v2 (the lead's ruling R-91, 27 Nov 2026; this file is no longer the stage-1 kit's byte for byte). The
balance stays on GraphQL (R-91; REST v2's GET /v2/billing/balance, measured on 28 Nov 2026, is the fallback and is
not called). The pods come from host.pods_listing(), as budget.py's do: GET https://api.runpod.io/v2/pods
over every page, each pod as the kit's record (status is v2's status, costPerHr is v2's cost, volumeInGb is
mounts.persistent.size). "running" in the summary is the budget guard's rule (budget.counts_as_running: every status
but EXITED and TERMINATED), so a pod that is starting is shown.

A listing that failed or is not complete is NOT an account without pods (R-91 fix round 1, RV-2): the file then holds
"pods": null and a pods_status that is not 200 (the failing status code, or "incomplete" when the replies came under
200 but not in v2's form or without an end), the summary prints "pods": null and "running": null, and the exit is
non-zero. "pods": [] and "pods": 0 are written only when the whole listing was read and is empty.
"""
import datetime as dt, json, os, pathlib, sys, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import budget, host  # noqa: E402  (the one pod listing and the one rule for "running")

KEY = os.environ.get("RUNPOD_OPERATOR_API_KEY", "").strip()
if not KEY:
    raise SystemExit("RUNPOD_OPERATOR_API_KEY is not set (source the secrets file)")


def call(method, url, payload=None):
    req = urllib.request.Request(url, method=method, data=None if payload is None else json.dumps(payload).encode(),
                                 headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json",
                                          "Accept": "application/json", "User-Agent": "attribution-family-probe"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"null")
    except urllib.error.HTTPError as exc:
        return exc.code, {"error": exc.read().decode("utf-8", "replace")[:300]}


# rp-migrate: keep-v1 start (GraphQL balance kept by R-91; REST v2's /billing/balance measured 28 Nov 2026 as the fallback)
s1, me = call("POST", "https://api.runpod.io/graphql", {"query": "query { myself { clientBalance currentSpendPerHr spendLimit } }"})
# rp-migrate: keep-v1 end
s2, pods = host.pods_listing()
listed = isinstance(pods, list)            # False: the listing failed or is not complete, so the pods are NOT known
pods_status = s2 if listed or s2 != 200 else "incomplete"
# rp-migrate: ignore start (the keys of the kit's records and of account-latest.json, not API fields)
rows = [{"name": p.get("name"), "status": p.get("desiredStatus"), "costPerHr": p.get("costPerHr"),
         "volumeInGb": p.get("volumeInGb")} for p in pods] if listed else None
record = {"utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "graphql_status": s1,
          "myself": (me or {}).get("data", {}).get("myself") if isinstance(me, dict) else None,
          "pods_status": pods_status, "pods": rows}
(HERE / "account-latest.json").write_text(json.dumps(record, indent=1) + "\n")
running = [r for r in rows if budget.counts_as_running(r["status"])] if listed else None
print(json.dumps({"myself": record["myself"], "pods": len(rows) if listed else None,
                  "running": [(r["name"], r["costPerHr"]) for r in running] if listed else None}, indent=1))
# rp-migrate: ignore end
if not listed:
    raise SystemExit(f"cannot list pods ({pods_status}): the account's pods are NOT known (this is not 'no pods')")
