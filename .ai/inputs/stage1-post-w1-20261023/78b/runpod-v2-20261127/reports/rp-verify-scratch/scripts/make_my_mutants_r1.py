"""Writes the verifier's round-1 mutation spec: the nine round-0 survivors again (the same find and replace text) and
new mutants of the fix round's code. Refuses a find text that is not exactly once in its file.

    PY -B make_my_mutants_r1.py KIT_DIR OUT_SPEC.json
"""
import json, pathlib, sys

KIT, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
PRICE_LINE = '        price = counted_price(p.get("costPerHr"))       # never $0: a pod without a price counts at MAX_PRICE\n'
M = [
 # ---- the nine round-0 survivors, unchanged ---------------------------------------------------------------------
 ("V01-record-status-falls-back-to-v1-key", "host.py", "a pod without status takes v1's desiredStatus",
  '"desiredStatus": pod.get("status"),\n', '"desiredStatus": pod.get("status") or pod.get("desiredStatus"),\n'),
 ("V03-stop-read-any-2xx", "host.py", "the stop confirmation reads a pod under any 2xx status",
  'seen = record_of(pod)["desiredStatus"] if code == 200 and isinstance(pod, dict) else seen\n',
  'seen = record_of(pod)["desiredStatus"] if 200 <= code < 300 and isinstance(pod, dict) else seen\n'),
 ("V04-stop-read-status-unchecked", "host.py", "the stop confirmation reads any object, whatever the status code",
  'seen = record_of(pod)["desiredStatus"] if code == 200 and isinstance(pod, dict) else seen\n',
  'seen = record_of(pod)["desiredStatus"] if isinstance(pod, dict) else seen\n'),
 ("V05-stop-confirms-case-folded", "host.py", "a status that is EXITED only after case folding confirms the stop",
  '"desiredStatus": seen, "confirmed": seen == "EXITED"}\n', '"desiredStatus": seen, "confirmed": str(seen).upper() == "EXITED"}\n'),
 ("V06-create-reply-without-id-is-created", "host.py", "a 201 reply whose object has no id is taken as a created pod",
  'if status not in (200, 201) or not isinstance(pod, dict) or not created["id"]:\n',
  'if status not in (200, 201) or not isinstance(pod, dict):\n'),
 ("V11-get-any-2xx", "host.py", "host.py get accepts a pod under any 2xx status",
  '    if status != 200 or not isinstance(pod, dict) or isinstance(pod, Failure):\n',
  '    if not 200 <= status < 300 or not isinstance(pod, dict) or isinstance(pod, Failure):\n'),
 ("V13-intent-saves-the-public-key", "host.py", "create-intent.json holds one value of the request's env (PUBLIC_KEY)",
  '"request_without_env": {k: v for k, v in request.items() if k != "env"},',
  '"request_without_env": {k: v for k, v in request.items() if k != "env"}, "public_key": env["PUBLIC_KEY"],'),
 ("V17-budget-status-stripped", "budget.py", "a status with spaces around EXITED is not counted",
  '    return not (isinstance(status, str) and status in NOT_RUNNING)\n',
  '    return not (isinstance(status, str) and status.strip() in NOT_RUNNING)\n'),
 ("V18-budget-skips-a-pod-without-id", "budget.py", "a listed pod without an id is left out of the committed spend",
  '        if not counts_as_running(p.get("desiredStatus")):\n',
  '        if not counts_as_running(p.get("desiredStatus")) or not p.get("id"):\n'),
 # ---- new: the price of a counted pod (RV-1's fix) --------------------------------------------------------------
 ("X01-price-capped-at-the-limit", "budget.py", "a counted pod priced above $10/h is counted at $10/h (the committed spend is too low)",
  '            return price\n', '            return min(price, MAX_PRICE)\n'),
 ("X02-no-price-rule-for-running-only", "budget.py", "only a RUNNING pod without a price counts at $10/h; a PROVISIONING, STARTING or ERROR pod without one counts at $0",
  PRICE_LINE, '        price = counted_price(p.get("costPerHr")) if p.get("desiredStatus") == "RUNNING" else (p.get("costPerHr") or 0.0)\n'),
 ("X03-no-price-rule-not-for-running", "budget.py", "a RUNNING pod without a price counts at $0",
  PRICE_LINE, '        price = counted_price(p.get("costPerHr")) if p.get("desiredStatus") != "RUNNING" else (p.get("costPerHr") or 0.0)\n'),
 ("X04-no-price-rule-not-for-a-capped-pod", "budget.py", "a pod WITH a recorded cap (a kit's own pod) and without a price counts at $0",
  PRICE_LINE, '        price = counted_price(p.get("costPerHr")) if p.get("id") not in caps else (p.get("costPerHr") or 0.0)\n'),
 ("X05-no-price-rule-only-for-a-capped-pod", "budget.py", "a pod without a recorded cap and without a price counts at $0",
  PRICE_LINE, '        price = counted_price(p.get("costPerHr")) if p.get("id") in caps else (p.get("costPerHr") or 0.0)\n'),
 ("X06-no-price-counts-one-hour", "budget.py", "a pod without a price is committed for one hour, not for its cap",
  '                        "committed_usd": round(hours * price, 2)})\n',
  '                        "committed_usd": round((hours if p.get("costPerHr") else 1.0) * price, 2)})\n'),
 ("X07-null-status-not-counted", "budget.py", "a pod whose status is null or absent is not counted",
  '    return not (isinstance(status, str) and status in NOT_RUNNING)\n',
  '    return status is not None and not (isinstance(status, str) and status in NOT_RUNNING)\n'),
 ("X08-text-price-is-parsed", "budget.py", "a price given as text is read as a number (v2's cost is a number; text is no price)",
  '    try:\n        if isinstance(price, (int, float)) and not isinstance(price, bool) and math.isfinite(price) and price > 0:\n',
  '    try:\n        price = float(price) if isinstance(price, str) and price.replace(".", "", 1).isdigit() else price\n'
  '        if isinstance(price, (int, float)) and not isinstance(price, bool) and math.isfinite(price) and price > 0:\n'),
 # ---- new: account.py (RV-2's fix) ------------------------------------------------------------------------------
 ("X09-account-exit-zero-when-incomplete-under-200", "account.py", "a listing that is not complete under status 200 exits 0",
  'if not listed:\n    raise SystemExit(', 'if not listed and s2 != 200:\n    raise SystemExit('),
 ("X10-account-failed-code-is-incomplete", "account.py", "a failed listing's status code is saved as the text incomplete",
  'pods_status = s2 if listed or s2 != 200 else "incomplete"\n', 'pods_status = s2 if listed else "incomplete"\n'),
 ("X11-account-file-not-written-when-incomplete", "account.py", "account-latest.json is written only for a whole listing (a stale file stays)",
  '(HERE / "account-latest.json").write_text(json.dumps(record, indent=1) + "\\n")\n',
  'listed and (HERE / "account-latest.json").write_text(json.dumps(record, indent=1) + "\\n")\n'),
 # ---- new: host.py transport and listing (RV-8, RV-9) and the rules beside them ---------------------------------
 ("X12-list-past-the-page-limit-is-a-shorter-list", "host.py", "past LIST_PAGES_MAX pages the listing returns the pods read so far",
  '        used.add(cursor)\n    return 200, None\n', '        used.add(cursor)\n    return 200, records\n'),
 ("X13-list-cursor-not-quoted", "host.py", "the cursor goes into the query as it is (a cursor with & or + changes the query)",
  '("" if cursor is None else "&cursor=" + urllib.parse.quote(cursor, safe=""))\n',
  '("" if cursor is None else "&cursor=" + cursor)\n'),
 ("X14-cut-reply-is-status-200", "host.py", "a reply cut short is reported as status 200 (a stop action counts as accepted)",
  '        return 0, Failure(error=type(exc).__name__)\n',
  '        return (200 if isinstance(exc, http.client.HTTPException) else 0), Failure(error=type(exc).__name__)\n'),
 ("X15-stop-no-reply-is-accepted", "host.py", "a stop action without any reply (status 0) is taken as accepted: no further try",
  '        if status in (200, 201, 204):\n            break\n        SLEEP(min(60, 5 * 2 ** attempt))\n',
  '        if status in (0, 200, 201, 204):\n            break\n        SLEEP(min(60, 5 * 2 ** attempt))\n'),
 ("X16-error-field-values-kept", "host.py", "a failed call keeps the TEXT of the v2 error fields (an error text can repeat env)",
  '    return [name for name in ERROR_FIELDS if isinstance(body, dict) and name in body]\n',
  '    return [f"{name}={body[name]}" for name in ERROR_FIELDS if isinstance(body, dict) and name in body]\n'),
 ("X17-list-skips-items-that-are-not-objects", "host.py", "a page with an item that is not an object is read without it",
  '        if (status != 200 or not isinstance(pods, list) or not all(isinstance(p, dict) for p in pods)\n',
  '        pods = [p for p in pods if isinstance(p, dict)] if isinstance(pods, list) else pods\n'
  '        if (status != 200 or not isinstance(pods, list)\n'),
 ("X18-ssh-port-of-any-protocol", "host.py", "a runtime port 22 that is not tcp gives the SSH address",
  '                and isinstance(item.get("type"), str) and item["type"].lower() == "tcp"\n', ''),
 ("X19-create-result-saves-a-reply-that-is-no-pod", "host.py", "create-result.json saves a reply under a status that is not 200 or 201 as it came (its env too)",
  '                                        (pod if isinstance(pod, Failure) else Failure(error="not a created pod"))})\n',
  '                                        pod})\n'),
 ("X20-list-page-size-on-the-cursor-pages-is-1000", "host.py", "a page after the first asks for 1000 pods (a cursor is valid only with its own parameters)",
  '        query = f"?includeClusterPods=true&limit={LIST_PAGE_SIZE}" + \\\n',
  '        query = f"?includeClusterPods=true&limit={LIST_PAGE_SIZE if cursor is None else 1000}" + \\\n'),
 ("X21-stop-confirmed-by-the-action-reply", "host.py", "a stop action accepted with 200 confirms the stop when no read gives a status",
  '    seen = None\n    # rp-migrate: ignore start (the kit\'s record keys, not API fields)\n    for _ in range(CONFIRM_TRIES):\n',
  '    seen = "EXITED" if status == 200 else None\n    # rp-migrate: ignore start (the kit\'s record keys, not API fields)\n    for _ in range(CONFIRM_TRIES):\n'),
]
mutants = []
for mid, file, describes, find, replace in M:
    text = (KIT / file).read_text()
    if text.count(find) != 1:
        raise SystemExit(f"{mid}: find text occurs {text.count(find)} times in {file}")
    assert find != replace
    mutants.append({"id": mid, "file": file, "describes": describes, "find": find, "replace": replace})
assert len({m["id"] for m in mutants}) == len(mutants)
OUT.write_text(json.dumps({"kind": "rp-verify round 1: the verifier's own mutants of the R-91 code after fix round 1",
                           "mutants": mutants}, indent=1) + "\n")
print(len(mutants), "mutants written")
