"""Fix round 4 (R-93): the document edits (README.md, RULES-78B.md, COPY-MANIFEST.json's note, one budget.py docstring
sentence). Each replacement must occur exactly once.   python3 edit_docs_4.py KIT"""
import json, pathlib, sys
kit = pathlib.Path(sys.argv[1])


def edit(name, pairs):
    path = kit / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old[:70])
        text = text.replace(old, new)
    path.write_text(text)
    print(name, len(pairs))


edit("budget.py", [
    ("on 28 Nov 2026 (the lead's read-only calls: 9.367155366 beside GraphQL's 9.37). They are the fallback if GraphQL stops\n"
     "working; this file does not call them.\n",
     "on 28 Nov 2026 (the lead's read-only calls; README.md, \"The RunPod API\", has the values). They are the fallback if\n"
     "GraphQL stops working; this file does not call them.\n")])
edit("README.md", [
    # VR-8 (row 9): the heading
    ("## Money (unchanged from the stage-1 kit)\n\n",
     "## Money (the stage-1 kit's rules; two changed by R-91 and R-92)\n\n"
     "The two changed rules are in \"The RunPod API\" below: which pods the budget guard counts and at what price (R-91:\n"
     "by v2's status; a counted pod without a price counts at $10/h), and the create-time price guard (R-92: a price that\n"
     "is not above 0 is refused too). Everything else in this section is the stage-1 kit's.\n\n"),
    # VR-1
    ("(`RUNPOD_OPERATOR_API_KEY`). There is no switch back to v1. The balance (`clientBalance`, `currentSpendPerHr`) stays\n"
     "on the GraphQL call: v2 has no balance field. The stage-1 kit (`runkit/stage1-olmo/`, frozen) still names REST v1.\n",
     "(`RUNPOD_OPERATOR_API_KEY`). There is no switch back to v1. The balance (`clientBalance`, `currentSpendPerHr`) stays\n"
     "on the GraphQL call (R-91: it works, and it is the tested path of the guard). REST v2 has a balance route too, and\n"
     "the kit does not call it. Measured on 28 Nov 2026 11:02 UTC (the lead's read-only calls): `GET /v2/billing/balance`\n"
     "answered 200 with `{\"balanceAmount\": 9.367155366, \"billingMode\": \"PREPAID\"}` while the GraphQL balance was 9.37,\n"
     "and `GET /v2/account/limits` answered 200 with `spendRate {current: 0.021, limit: 80}`. These two routes are the\n"
     "fallback if GraphQL stops working. The stage-1 kit (`runkit/stage1-olmo/`, frozen) still names REST v1.\n"),
    # VR-4 (the record table's row)
    ("without one, and only while the status is `RUNNING`, `ssh.direct`'s `host` and `port`; else `None` (then `host.py ssh` refuses: no SSH address yet) |\n",
     "without one, and only while the status is `RUNNING`, `ssh.direct`'s `host` and `port`; else `None` (then `host.py ssh` refuses: no SSH address yet). "
     "The v2 file says `ssh.direct` can stay on a stopped pod, so it is read only while `RUNNING`; the `runtime.ports[]` item is read in every status. "
     "A live trace of 24 Nov 2026 showed a stopped pod (`EXITED`) that still listed its runtime port for some seconds, so a stopped pod's record can keep its last address, "
     "as the v1 records did; `host.py ssh` to it then ends in ssh's 15 s connection timeout, not in a refusal |\n"),
    # VR-4 (the statuses sentence)
    ("**Statuses.** A created pod starts as `PROVISIONING`, then `STARTING`, then `RUNNING`. Only the exact status `EXITED`\n"
     "confirms a stop.",
     "**Statuses.** The v2 file says that a created pod starts as `PROVISIONING`, then `STARTING`, then `RUNNING`; a live\n"
     "create of 24 Nov 2026 (another kit of this project, over REST v2) answered `RUNNING` in its 201 reply, and its SSH\n"
     "port came about 33 s later. So the kit reads no order of statuses into a reply. Only the exact status `EXITED`\n"
     "confirms a stop."),
    # VR-5, VM-7
    ("for what a price is). Measured on 28 Nov 2026 with read-only calls: v2's `cost` is the pod's hourly price in every\n"
     "status (2.19 on a stopped A100 pod, the catalog's secure price), so a pod that has a price never shows 0.\n",
     "for what a price is). Measured: `cost` 2.19 on a stopped pod (28 Nov) and in a 201 create reply and `RUNNING` reads\n"
     "(24 Nov); 2.19 is the catalog's secure price of this GPU. The v2 file says it is returned in every status\n"
     "(`PROVISIONING`, `STARTING` and `ERROR` are not measured). When the price guard's stop is NOT confirmed, its exit\n"
     "text ends \"stop confirmed: False\" and `price-guard-stop.json` holds `\"confirmed\": false`: the pod may still be up,\n"
     "`pod.json` stays, and the budget guard goes on counting the pod.\n"),
    # VM-5 (one sentence where orphans.jsonl is described)
    ("every one). Read `confirmed` in `orphans.jsonl`, not the exit text alone.\n",
     "every one). Read `confirmed` in `orphans.jsonl`, not the exit text alone. Each pod's line is on disk when its stop\n"
     "ends, before the next pod's stop starts (R-93).\n"),
    # VR-8 (row 8, and the tests paragraph)
    ("Tests: `tests/test_gated_78b.py` sections 4b, 4c and 4d (the `test_r91_*` tests; 4c holds fix round 1's and 4d fix\n"
     "rounds 2's and 3's, the `test_r91_f3_*` tests), against",
     "Tests: `tests/test_gated_78b.py` sections 4b, 4c and 4d (the `test_r91_*` tests; 4c holds fix round 1's and 4d fix\n"
     "rounds 2's, 3's and 4's, the `test_r91_f3_*` and `test_r91_f4_*` tests), against"),
    ("create body, stop action, paged listing, the budget's count by status and account.py, section 4b). The 1B\n",
     "create body, stop action, paged listing, the budget's count by status and account.py, sections 4b to 4d). The 1B\n"),
    # VR-8 (row 7)
    ("in the foreground when under 10 minutes): `tests/run_mutants_78b.py` (T2 and K1), `tests/run_mutants_runner_78b.py`\n"
     "(K2), `tests/run_mutants_gated_78b.py` (K3's 34 mutants, fix-K-gated's 15 `FG-m-*` and 11 `FX-m-*`, R-91's\n"
     "`R91-m-*` and its fix round 1's `R91F1-m-*`).\n",
     "in the foreground when under 10 minutes): `tests/run_mutants_78b.py` (T2 and K1; R-92's `R92-m-*` and R-93's\n"
     "`R93-m-rules-*` for `price_allowed` and `finite`), `tests/run_mutants_runner_78b.py`\n"
     "(K2), `tests/run_mutants_gated_78b.py` (K3's 34 mutants, fix-K-gated's 15 `FG-m-*` and 11 `FX-m-*`, R-91's\n"
     "`R91-m-*`, its fix rounds 1 to 3's `R91F1-m-*`, `R91F2-m-*` and `R91F3-m-*`, and fix round 4's `R93-m-*`).\n"),
])
edit("RULES-78B.md", [
    # VR-6
    ("  lock `tmp/family-probe-budget.lock` (test 11 exercises the stage-1 `budget.py` unchanged inside such a copy).\n",
     "  lock `tmp/family-probe-budget.lock` (test 11 runs this kit's `budget.py` inside such a copy and the stage-1 kit's,\n"
     "  unchanged, in its own folder: each finds the other's pods).\n"),
    # VR-10, VM-1
    ("- `price_allowed(price) -> bool`: a finite price above 0 and at or below `MAX_PRICE_USD` ($10/h); never raises\n"
     "  (R-92, 28 Nov 2026: 0 or a negative number is not a price, as in `host.price_allowed` and `budget.counted_price`).\n",
     "- `price_allowed(price) -> bool`: a finite price above 0 and at or below `MAX_PRICE_USD` ($10/h); never raises\n"
     "  (R-92, 28 Nov 2026: 0 or a negative number is not a price, as in `host.price_allowed` and `budget.counted_price`;\n"
     "  R-93: an integer too large for a float, such as `10**400`, is not a price either: `finite()` refuses it).\n"),
    ("  guard, decided in cents: free − cap × price ≥ $6 + the hold ($0). Refuses (raises) a balance, cap or price that is\n"
     "  not a finite number (A-V4).\n",
     "  guard, decided in cents: free − cap × price ≥ $6 + the hold ($0). Refuses (raises) a balance, cap or price that is\n"
     "  not a finite number (A-V4), an integer too large for a float included (R-93).\n"),
])
# VR-7: COPY-MANIFEST.json's note (one line of the file; the file keeps its form: json.dumps(indent=1))
path = kit / "COPY-MANIFEST.json"
before = path.read_text()
manifest = json.loads(before)
assert json.dumps(manifest, indent=1) + "\n" == before, "the manifest is not in json.dumps(indent=1) form"
old = ("the rest stay byte-identical (tests/test_kit_78b_shell.py checks), except budget.py and account.py (R-91, 27 Nov "
       "2026: RunPod REST v2; ADAPTED_BY_R91 in tests/test_stage1_runkit.py).")
new = ("the rest stay byte-identical (tests/test_stage1_runkit.py checks), except judge_units_stage1.py and seal.py (R2 K2: "
       "ADAPTED_BY_R2_K2 there) and budget.py and account.py (R-91, 27 Nov 2026: RunPod REST v2; ADAPTED_BY_R91 there).")
assert manifest["note"].count(old) == 1
manifest["note"] = manifest["note"].replace(old, new)
after = json.dumps(manifest, indent=1) + "\n"
path.write_text(after)
changed = [i for i, (a, b) in enumerate(zip(before.splitlines(), after.splitlines()), 1) if a != b]
assert changed == [7] and len(before.splitlines()) == len(after.splitlines()), changed
print("COPY-MANIFEST.json note; changed lines:", changed)
