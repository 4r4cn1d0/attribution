"""The verifier's round-1 mutants, second batch (7).   PY -B make_my_mutants_r1b.py KIT_DIR OUT_SPEC.json"""
import json, pathlib, sys
KIT, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
M = [
 ("Y01-error-status-not-counted", "budget.py", "a pod in ERROR is not counted",
  'NOT_RUNNING = ("EXITED", "TERMINATED") ', 'NOT_RUNNING = ("EXITED", "TERMINATED", "ERROR") '),
 ("Y02-budget-incomplete-listing-is-no-pods", "budget.py", "the budget reads a listing that failed or is not complete as an account without pods",
  '    import host\n    return host.list_pods()\n', '    import host\n    return host.pods_listing()[1] or []\n'),
 ("Y03-only-incomplete-read-is-no-reply", "host.py", "of http.client's errors only IncompleteRead counts as no reply (a status line that is no HTTP is a traceback)",
  '    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:\n',
  '    except (urllib.error.URLError, http.client.IncompleteRead, OSError, ValueError) as exc:\n'),
 ("Y04-ssh-direct-on-any-status", "host.py", "ssh.direct gives the SSH address on a pod that is not RUNNING (the specification: it can stay on a stopped pod)",
  '    if (pod.get("status") == "RUNNING" and isinstance(direct, dict) and isinstance(direct.get("host"), str)\n',
  '    if (isinstance(direct, dict) and isinstance(direct.get("host"), str)\n'),
 ("Y05-list-next-page-without-cursor-is-the-end", "host.py", "hasNextPage true without a cursor ends the listing with the pods read so far",
  '        if not page["hasNextPage"]:\n            return 200, records\n',
  '        if not page["hasNextPage"] or not page.get("nextCursor"):\n            return 200, records\n'),
 ("Y06-account-status-from-a-key-the-record-lacks", "account.py", "account.py reads the status from a key the kit's record does not have",
  '"status": p.get("desiredStatus"),', '"status": p.get("status"),'),
 ("Y07-pod-past-its-cap-counts-zero-hours", "budget.py", "a counted pod whose recorded cap has passed counts for zero hours",
  '    return hours if hours > 0 else CAP_FALLBACK_H\n', '    return hours if hours > 0 else 0.0\n'),
]
mutants = []
for mid, file, describes, find, replace in M:
    text = (KIT / file).read_text()
    if text.count(find) != 1:
        raise SystemExit(f"{mid}: find text occurs {text.count(find)} times in {file}")
    mutants.append({"id": mid, "file": file, "describes": describes, "find": find, "replace": replace})
OUT.write_text(json.dumps({"kind": "rp-verify round 1, second batch", "mutants": mutants}, indent=1) + "\n")
print(len(mutants), "mutants written")
