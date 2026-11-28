"""Writes the verifier's own mutation spec (18 mutants of the R-91 code) and refuses a find text that is not exactly
once in its file.   PY -B make_my_mutants.py KIT_DIR OUT_SPEC.json"""
import json, pathlib, sys

KIT, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
M = [
 ("V01-record-status-falls-back-to-v1-key", "host.py", "a pod without status takes v1's desiredStatus (EXITED there: left out of the budget, a stop confirmed)",
  '"desiredStatus": pod.get("status"),\n', '"desiredStatus": pod.get("status") or pod.get("desiredStatus"),\n'),
 ("V02-record-cost-falls-back-to-v1-key", "host.py", "a pod without cost takes v1's costPerHr (the price guard reads a v1 price)",
  '"costPerHr": pod.get("cost"), "machineId": None,', '"costPerHr": pod.get("cost") or pod.get("costPerHr"), "machineId": None,'),
 ("V03-stop-read-any-2xx", "host.py", "the stop confirmation reads a pod under any 2xx status, not only 200",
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
 ("V07-list-repeated-cursor-accepted", "host.py", "a cursor the listing already used is followed again",
  'if not isinstance(cursor, str) or not cursor or cursor in used:\n', 'if not isinstance(cursor, str) or not cursor:\n'),
 ("V08-list-empty-page-ends-listing", "host.py", "an empty page with hasNextPage true ends the listing with the pods read so far",
  '        if not page["hasNextPage"]:\n            return 200, records\n',
  '        if not page["hasNextPage"] or not pods:\n            return 200, records\n'),
 ("V09-budget-not-running-at-zero-hours", "budget.py", "a counted pod that is not RUNNING is counted for zero hours",
  '        hours = hours_left(caps.get(p.get("id")), now)\n',
  '        hours = hours_left(caps.get(p.get("id")), now) if p.get("desiredStatus") == "RUNNING" else 0.0\n'),
 ("V10-list-incomplete-under-200-is-empty", "host.py", "a listing that is not complete under status 200 gives an empty list",
  '    if records is None:\n        raise SystemExit(f"cannot list pods ({status})")\n    return records\n',
  '    if records is None and status != 200:\n        raise SystemExit(f"cannot list pods ({status})")\n    return records or []\n'),
 ("V11-get-any-2xx", "host.py", "host.py get accepts a pod under any 2xx status",
  '    if status != 200 or not isinstance(pod, dict) or isinstance(pod, Failure):\n',
  '    if not 200 <= status < 300 or not isinstance(pod, dict) or isinstance(pod, Failure):\n'),
 ("V12-api-status-always-200", "host.py", "api() reports every reply that did not raise as status 200",
  '            return response.status, (json.loads(body) if body else None)\n',
  '            return 200, (json.loads(body) if body else None)\n'),
 ("V13-intent-saves-the-public-key", "host.py", "create-intent.json holds one value of the request's env (PUBLIC_KEY)",
  '"request_without_env": {k: v for k, v in request.items() if k != "env"},',
  '"request_without_env": {k: v for k, v in request.items() if k != "env"}, "public_key": env["PUBLIC_KEY"],'),
 ("V14-orphan-check-running-only", "host.py", "the orphan check sees only RUNNING pods of this host's name",
  '    return [p for p in list_pods() if p.get("name") == name_of(host)]\n',
  '    return [p for p in list_pods() if p.get("name") == name_of(host) and p.get("desiredStatus") == "RUNNING"]\n'),
 ("V15-list-cluster-pods-first-page-only", "host.py", "includeClusterPods=true is sent on the first page only",
  '        query = "?includeClusterPods=true" + ("" if cursor is None else "&cursor=" + urllib.parse.quote(cursor, safe=""))\n',
  '        query = "?includeClusterPods=true" if cursor is None else "?cursor=" + urllib.parse.quote(cursor, safe="")\n'),
 ("V16-missing-price-is-zero", "host.py", "a created pod without a price is priced at 0.0 (allowed)",
  '    price = created["costPerHr"]\n', '    price = created["costPerHr"] or 0.0\n'),
 ("V17-budget-status-stripped", "budget.py", "a status with spaces around EXITED is not counted",
  '    return not (isinstance(status, str) and status in NOT_RUNNING)\n',
  '    return not (isinstance(status, str) and status.strip() in NOT_RUNNING)\n'),
 ("V18-budget-skips-a-pod-without-id", "budget.py", "a listed pod without an id is left out of the committed spend",
  '        if not counts_as_running(p.get("desiredStatus")):\n',
  '        if not counts_as_running(p.get("desiredStatus")) or not p.get("id"):\n'),
]
mutants = []
for mid, file, describes, find, replace in M:
    text = (KIT / file).read_text()
    if text.count(find) != 1:
        raise SystemExit(f"{mid}: find text occurs {text.count(find)} times in {file}")
    assert find != replace
    mutants.append({"id": mid, "file": file, "describes": describes, "find": find, "replace": replace})
OUT.write_text(json.dumps({"kind": "rp-verify: the verifier's own mutants of the R-91 code", "mutants": mutants}, indent=1) + "\n")
print(len(mutants), "mutants written")
