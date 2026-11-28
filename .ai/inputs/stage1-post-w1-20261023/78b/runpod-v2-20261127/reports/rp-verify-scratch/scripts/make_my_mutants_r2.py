"""The verifier's round-2 mutants: the 4 survivors of round 1 (the same text) and 15 new ones.

    PY -B make_my_mutants_r2.py KIT_DIR OUT_SPEC.json

Each find text must occur exactly once in its file (else this script refuses)."""
import json, pathlib, sys
KIT, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
PRICE_LINE = '        price = counted_price(p.get("costPerHr"))       # never $0: a pod without a price counts at MAX_PRICE\n'
EXCEPT_LINE = '    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:\n'
M = [
 # ---- round 1's four survivors, the same find and replace text ----
 ("X03-no-price-rule-not-for-running", "budget.py", "a RUNNING pod without a price counts at $0",
  PRICE_LINE,
  '        price = counted_price(p.get("costPerHr")) if p.get("desiredStatus") != "RUNNING" else (p.get("costPerHr") or 0.0)\n'),
 ("X04-no-price-rule-not-for-a-capped-pod", "budget.py", "a pod WITH a recorded cap and without a price counts at $0",
  PRICE_LINE,
  '        price = counted_price(p.get("costPerHr")) if p.get("id") not in caps else (p.get("costPerHr") or 0.0)\n'),
 ("Y03-only-incomplete-read-is-no-reply", "host.py", "of http.client's errors only IncompleteRead counts as no reply",
  EXCEPT_LINE, '    except (urllib.error.URLError, http.client.IncompleteRead, OSError, ValueError) as exc:\n'),
 ("Y07-pod-past-its-cap-counts-zero-hours", "budget.py", "a counted pod whose recorded cap has passed counts for zero hours",
  '    return hours if hours > 0 else CAP_FALLBACK_H\n', '    return hours if hours > 0 else 0.0\n'),
 # ---- new in round 2: budget.py (this kit's own file since R-91) ----
 ("Z01-cap-override-ignored", "budget.py", "a pod's cap-override.json (an extended cap) is ignored: the pod counts until its first cap only",
  '            if override.exists():\n', '            if False and override.exists():\n'),
 ("Z02-earlier-override-replaces-the-cap", "budget.py", "an override EARLIER than the recorded cap replaces it (the rule is the later of the two)",
  '                if later and dt.datetime.fromisoformat(later.replace("Z", "+00:00")) > dt.datetime.fromisoformat(cap):\n',
  '                if later and dt.datetime.fromisoformat(later.replace("Z", "+00:00")) != dt.datetime.fromisoformat(cap):\n'),
 ("Z03-caps-of-this-kit-only", "budget.py", "the recorded caps are read from this kit's hosts folder only, not from every kit beside it",
  '    for kit in kit_folders():\n        for p in (kit / "hosts").glob("*/pod.json"):\n',
  '    for kit in [HERE.resolve()]:\n        for p in (kit / "hosts").glob("*/pod.json"):\n'),
 ("Z04-intents-of-this-kit-only", "budget.py", "create intents are counted from this kit's hosts folder only, not from every kit beside it",
  '    for kit in kit_folders():\n        for intent in (kit / "hosts").glob("*/create-intent.json"):\n',
  '    for kit in [HERE.resolve()]:\n        for intent in (kit / "hosts").glob("*/create-intent.json"):\n'),
 ("Z05-no-intent-counted-beside-a-listed-pod", "budget.py", "the pending intents are left out whenever a listed pod is counted",
  '    running += pending_intents(now)\n', '    running += pending_intents(now) if not running else []\n'),
 ("Z06-cap-above-the-fallback-counts-fifteen-hours", "budget.py", "a recorded cap more than 15 h ahead counts for 15 h only",
  '    return hours if hours > 0 else CAP_FALLBACK_H\n', '    return min(hours, CAP_FALLBACK_H) if hours > 0 else CAP_FALLBACK_H\n'),
 ("Z07-no-status-and-no-price-counts-zero", "budget.py", "a pod whose status is not text (null, absent) and that has no price counts at $0",
  PRICE_LINE,
  '        price = counted_price(p.get("costPerHr")) if isinstance(p.get("desiredStatus"), str) else (p.get("costPerHr") or 0.0)\n'),
 # ---- new in round 2: host.py ----
 ("H09-only-the-first-orphan-is-stopped", "host.py", "of several untracked pods with this host's name only the first is stopped",
  '        for pod in pods:\n            handle.write(json.dumps({"utc": now(), "id": pod.get("id"), "name": pod.get("name"), "why": why,\n',
  '        for pod in pods[:1]:\n            handle.write(json.dumps({"utc": now(), "id": pod.get("id"), "name": pod.get("name"), "why": why,\n'),
 ("H27-intent-written-after-the-create-call", "host.py", "create-intent.json is written after the create call, not before it",
  '    save(root / "create-intent.json", {"utc": now(), "cap_stop_utc": settings["cap_stop_utc"], "cap_hours": cap_hours,\n'
  '                                        "request_without_env": {k: v for k, v in request.items() if k != "env"},\n'
  '                                        "env_names": sorted(env)})\n'
  '    status, pod = api("POST", "/pods", request)     # rp-migrate: ignore (a path under REST, the v2 base)\n',
  '    status, pod = api("POST", "/pods", request)     # rp-migrate: ignore (a path under REST, the v2 base)\n'
  '    save(root / "create-intent.json", {"utc": now(), "cap_stop_utc": settings["cap_stop_utc"], "cap_hours": cap_hours,\n'
  '                                        "request_without_env": {k: v for k, v in request.items() if k != "env"},\n'
  '                                        "env_names": sorted(env)})\n'),
 ("H31-last-page-dropped", "host.py", "the pods of the listing's last page are left out",
  '        records += [record_of(p) for p in pods]\n        if not page["hasNextPage"]:\n            return 200, records\n',
  '        if not page["hasNextPage"]:\n            return 200, records\n        records += [record_of(p) for p in pods]\n'),
 ("H45-a-200-reply-that-is-not-json-is-a-traceback", "host.py", "a reply whose body is not JSON is not 'no reply' (ValueError is not caught)",
  EXCEPT_LINE, '    except (urllib.error.URLError, http.client.HTTPException, OSError) as exc:\n'),
 ("H55-confirmation-ends-at-the-first-failed-read", "host.py", "the stop confirmation stops reading at the first read that fails",
  '        if seen == "EXITED":\n            break\n        SLEEP(10)\n',
  '        if seen == "EXITED" or code != 200:\n            break\n        SLEEP(10)\n'),
 ("H58-disk-and-volume-sizes-swapped", "host.py", "the create body's container disk and volume sizes are swapped",
  '            "disk": sizes["container_disk_gb"],\n            "mounts": {"persistent": {"size": sizes["volume_gb"], "path": "/workspace"}},\n',
  '            "disk": sizes["volume_gb"],\n            "mounts": {"persistent": {"size": sizes["container_disk_gb"], "path": "/workspace"}},\n'),
 ("H63-a-409-ends-the-stop-tries", "host.py", "a stop action refused with 409 counts as accepted (no further try)",
  '        if status in (200, 201, 204):\n            break\n', '        if status in (200, 201, 204, 409):\n            break\n'),
 # ---- new in round 2: account.py ----
 ("A07-incomplete-listing-prints-no-running-pod", "account.py", "for a listing that is not complete the summary prints \"running\": [] (not null)",
  'for r in running] if listed else None}, indent=1))\n', 'for r in running] if listed else []}, indent=1))\n'),
]
mutants = []
for mid, file, describes, find, replace in M:
    text = (KIT / file).read_text()
    if text.count(find) != 1:
        raise SystemExit(f"{mid}: find text occurs {text.count(find)} times in {file}")
    assert find != replace
    mutants.append({"id": mid, "file": file, "describes": describes, "find": find, "replace": replace})
assert len({m["id"] for m in mutants}) == len(mutants)
OUT.write_text(json.dumps({"kind": "rp-verify round 2", "mutants": mutants}, indent=1) + "\n")
print(len(mutants), "mutants written")
