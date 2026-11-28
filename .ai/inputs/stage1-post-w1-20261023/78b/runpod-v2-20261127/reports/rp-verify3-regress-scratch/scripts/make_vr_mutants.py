"""Verifier 3 (regressions lens): mutants on the lines of budget.py and account.py that R-91 did NOT change (before
R-91 a SHA-256 pin held them equal to the stage-1 kit's tested file), and on the test changes outside the first
brief's owned set. Writes mut/vr-mutants.json; checks each find text occurs exactly once and the mutated .py compiles."""
import json, pathlib, sys
kit = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
M = [
 ("VB01-lock-file-inside-the-kit", "budget.py", "the shared lock file is inside this kit's folder, not beside the kits (no exclusion between kits)",
  "    path = HERE.parent / LOCK_NAME\n", "    path = HERE / LOCK_NAME\n"),
 ("VB02-lock-is-shared-not-exclusive", "budget.py", "lock() takes a shared lock: two launches hold it at the same time",
  "        fcntl.flock(handle, fcntl.LOCK_EX)\n", "        fcntl.flock(handle, fcntl.LOCK_SH)\n"),
 ("VB03-lock-takes-no-lock", "budget.py", "lock() opens the file and takes no lock",
  "        fcntl.flock(handle, fcntl.LOCK_EX)\n", "        pass\n"),
 ("VB04-reserve-is-zero", "budget.py", "the check allows a pod that leaves less than the reserve",
  '        ok = proj["free_after_commitments_usd"] - need >= RESERVE_USD\n', '        ok = proj["free_after_commitments_usd"] - need >= 0\n'),
 ("VB05-refusal-exits-1", "budget.py", "a refused check exits 1, not 3 (GUARD_REFUSED_EXIT)",
  "        return 0 if ok else 3\n", "        return 0 if ok else 1\n"),
 ("VB06-check-writes-no-log-line", "budget.py", "budget.py check writes no line to budget-checks.jsonl",
  '            f.write(json.dumps(proj) + "\\n")\n', "            pass\n"),
 ("VB07-free-ignores-the-commitments", "budget.py", "free_after_commitments_usd is the balance (running pods are not taken off)",
  '"free_after_commitments_usd": round(me["clientBalance"] - committed, 2)', '"free_after_commitments_usd": round(me["clientBalance"], 2)'),
 ("VB08-kit-folders-without-this-kit", "budget.py", "kit_folders() leaves out this kit's own folder when its name matches no pattern",
  "    folders = {HERE.resolve()}\n", "    folders = set()\n"),
 ("VB09-glob-first-pattern-only", "budget.py", "only family-probe-* folders are read (Gate B's and stage 1's caps and intents are not)",
  "for pattern in KITS_GLOB for p in HERE.parent.glob(pattern)", "for pattern in KITS_GLOB[:1] for p in HERE.parent.glob(pattern)"),
 ("VB10-new-pod-need-is-zero", "budget.py", "the new pod's own cost is not taken off",
  "        need = hours * price\n", "        need = 0.0\n"),
 ("VB11-pod-record-without-cap-is-a-cap", "budget.py", "a pod.json without cap_stop_utc is not skipped (KeyError) ",
  '            if not (rec.get("id") and rec.get("cap_stop_utc")):\n', '            if not rec.get("id"):\n'),
 ("VB12-balance-rounded-up-a-dollar", "budget.py", "the projection's balance is one dollar above the account's",
  '"balance": round(me["clientBalance"], 2)', '"balance": round(me["clientBalance"] + 1, 2)'),
 ("VB13-committed-sum-drops-the-intents", "budget.py", "committed_upper_usd leaves out the last row",
  '    committed = sum(r["committed_usd"] for r in running)\n', '    committed = sum(r["committed_usd"] for r in running[:-1])\n'),
 ("VA01-account-balance-query-drops-spend-limit", "account.py", "account.py asks GraphQL for the balance without spendLimit",
  "clientBalance currentSpendPerHr spendLimit", "clientBalance currentSpendPerHr"),
 ("VA02-account-file-keeps-no-pod-rows", "account.py", "account-latest.json holds pods: [] for a whole listing with pods",
  '"pods_status": pods_status, "pods": rows}', '"pods_status": pods_status, "pods": [] if listed else None}'),
 ("VA03-account-volume-key-dropped", "account.py", "a pod row has no volumeInGb",
  '"volumeInGb": p.get("volumeInGb")} for p in pods]', '"volumeInGb": None} for p in pods]'),
 ("VT01-a-copied-file-differs", "compare_c1.py", "a copied file that no stage adapted differs from the stage-1 kit's bytes (one comment line added)",
  None, None),
 ("VT02-kits-glob-gains-a-pattern", "budget.py", "budget.py's KITS_GLOB line differs from the stage-1 kit's",
  'KITS_GLOB = ("family-probe-*", "gate-b-olmo*", "stage1-olmo*")', 'KITS_GLOB = ("family-probe-*", "gate-b-olmo*", "stage1-olmo*", "x*")'),
 ("VT03-lock-name-differs", "budget.py", "budget.py's LOCK_NAME differs from the stage-1 kit's",
  'LOCK_NAME = "family-probe-budget.lock"\n', 'LOCK_NAME = "family-probe-budget-78b.lock"\n'),
 ("VT04-secret-scan-differs", "secret_scan.py", "secret_scan.py (a byte-identical copy) differs from the stage-1 kit's bytes",
  None, None),
]
mutants = []
for mid, file, describes, find, replace in M:
    text = (kit / file).read_text()
    if find is None:                       # append one comment line: the first line is the find text (occurs once at the start)
        first = text.split("\n", 1)[0] + "\n"
        find, replace = first, first if False else first
        # use the whole first line; mutation = add a comment line at the end of the file
        last = text.rstrip("\n").rsplit("\n", 1)[-1] + "\n"
        find, replace = last, last + "# verifier 3: one line added\n"
    n = text.count(find)
    assert n == 1, (mid, n)
    new = text.replace(find, replace)
    if file.endswith(".py"):
        compile(new, file, "exec")
    mutants.append({"id": mid, "file": file, "describes": describes, "find": find, "replace": replace})
out.write_text(json.dumps({"mutants": mutants}, indent=1) + "\n")
print(len(mutants), "mutants written")
