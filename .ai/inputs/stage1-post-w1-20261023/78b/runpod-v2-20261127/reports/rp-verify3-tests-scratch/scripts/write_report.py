import pathlib, sys
S = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
table = (S / "table-mutants.md").read_text()
survivors = (S / "table-survivors.md").read_text()
text = r'''# rp-verify3-tests: test adequacy of R-91 and R-92 (verifier 3; lens: do the tests hold every rule)

Status: **DONE.** Started 2026-11-28 09:43 UTC, written 2026-11-28 11:24 UTC. One verifier, no sub-agent. No write in
`B/ws-rp` or in the main checkout: every probe ran in my own copy `VS3/C` (`cp -pR`, its `.git` file removed) or in the
kit runner's own scratch copies. No network (each pytest and mutation run under `sandbox-exec -p "$SB"`), no pod, spend,
install, download, git state change, commit or message. No pod env and no token was printed or saved.

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `VS3` =
`B/reports/rp-verify3-tests-scratch`. Line numbers are those of WS's files (M: one hash over both kit folders of my copy
equals WS's; `host.py` 29bf1fe8…, `budget.py` 5b8a9a97…, `account.py` 9d03a3d1…, `tests/test_gated_78b.py` c40da0cb…,
the gated spec c59da91a… as in the fixer's table; `rules_78b.py` 6ab50f5a…, `tests/test_rules_78b.py` c8bdafb8…, the
rules spec f29aaf78… after the lead's last change).

## 0. Verdict

**VERIFIED_WITH_MINOR.** No major defect. In every finding the kit's code does the right thing (M: my probe file
passes on the kit's code and fails under each surviving mutant); each finding is a rule that no test holds, or a
kill whose record misleads.

- **The kit's 16 new mutants (item 3; M):** the 15 `R91F3-m-*` and `R92-m-rules-price-not-above-zero-allowed` each
  change what their `describes` says, and each is killed by an assertion on its own rule (exit 1, FAILED lines, no
  ERROR line; baselines exit 0). Three points on HOW the kill is recorded: VT-11 and VT-12.
- **My mutants (items 1 and 2; M):** 36 written (31 on `host.py`, `budget.py`, `account.py`; 5 on
  `rules_78b.price_allowed`), none equal to a mutant of the four kit specs (972 compared). **22 killed, 14 survived,
  0 invalid.** Each of the 14 survives the kit's WHOLE tests folder too (848 passed; each shard's baseline exit 0
  with the same command).
- **Of the 14 survivors, 3 are held already by another round-3 finding** that the lead has ruled on (R-93 points 5
  and 7: VM-4's VH1 and VH2, VR-9's shared lock). I give them no new id (section 5).
- **The other 11 survivors give 9 findings (VT-1 to VT-9): 5 minor, 4 nit.** Three more nits come from reading the
  kills (VT-10 to VT-12). Total **12 findings: 5 minor, 7 nit.**
- **What the tests DO hold of R-92 (M: my mutants killed):** `price > 0` at the function and at the create (a float
  zero, an int zero, the create-level guard without the function check); `stops_text` (identity of `True`, the
  empty list, "every one", the count); `orphan()`'s returned list and each line of `orphans.jsonl`; the override of
  a kit beside this one; a 200 body that is not JSON (also bytes that are not UTF-8; also "a 200 without a body");
  the intent's own cap; `pod.json` written before the price guard. Of R-91's money rules: the count goes on after a
  stopped pod (but see VT-10), a price above the limit counts in full, an unknown or missing status counts, the
  reserve, a stop action without a reply is tried again.
- **What they do not hold:** one refusal of `pods_listing()` (VT-1), the WRITER side of the two caps the budget
  reads (VT-2), the later looks after a failed create (VT-3), reconcile's archive and its order (VT-4), "refuses a
  second" (VT-5), and four smaller rules (VT-6 to VT-9).

Severity as I use it: **minor** = a rule on money or on a pod's life (counted, stopped, left running) that a later
change could break with all 848 tests passing; **nit** = a record or display rule, or a rule that cannot matter with
today's callers and caps.

## 1. My mutants (item 1)

Spec files in the kit's form: `VS3/vt-gated.json` (26), `VS3/vt-gated2.json` (5, a second batch written after the
first results), `VS3/vt-rules.json` (5). M (`VS3/scripts/make_vt_mutants.py`, `make_vt_mutants2.py`): each find text
occurs exactly once in its file; each mutated file compiles; no (find, replace) pair and no mutated file text
equals that of a mutant of `tests/mutation_spec_{gated,rules,runner,scorer}_78b.json` (275 + 254 + 151 + 292 = 972).
Group a: R-92's rules. Group b: R-91's money rules. `x01`: "refuses a second". Group c: the lead's last change.

''' + table + r'''
### The 14 survivors: exact mutant texts (JSON strings, as in the spec files)

''' + survivors + r'''
## 2. Runs (item 2)

Runner: the kit's own, unchanged. `VS3/scripts/run_vt.py` imports `tests/run_mutants_gated_78b.py` (or
`tests/run_mutants_78b.py` for group c) from my copy and replaces two module constants only: `SPEC` (my spec file)
and, for the whole-folder runs, `TESTS` (the kit's `tests` folder in place of the runner's three files). `prepare()`,
`run_suite()` (the same pytest command with `-x`) and `verdict()` are the kit's. Each run of the runner starts with
its baseline on the same command and stops if that is not exit 0. Every command under `sandbox-exec -p "$SB"` with
`PY -B`.

| Step | Runs | Baseline (M) | Result (M) |
|---|---|---|---|
| First pass, the gated runner's three files | 26 mutants in 4 shards (`runs/g0.json` to `g3.json`), then 5 (`runs/g4.json`) | 5 × exit 0, 372 passed (34 to 45 s) | 17 killed, 14 survived, 0 invalid |
| Group c, the rules runner | 5 mutants (`runs/r0.json`) | exit 0, 72 passed | 5 killed (each at `tests/test_rules_78b.py:782-784`) |
| The 14 survivors, the kit's WHOLE tests folder | one mutant a shard (`runs/k-<id>.json`, 14 files) | 14 × exit 0, 848 passed (113 to 246 s; the Mac was under the lead's check run) | **14 survived**, 0 invalid, no timeout |
| The whole folder alone | `runs/k-base.json` | exit 0, 848 passed in 144 s | |

A mutant killed in the first pass is killed by the whole folder too: its failing test is in the folder, and the
folder's baseline passes (I). I did not run the 22 killed mutants a second time against the whole folder.

**The probe (M; `VS3/probe/test_vt3_probe.py`, 10 test functions, 27 cases; `VS3/scripts/probe_run.py`):** one test
per survivor that no other finding holds, written with the kit's own fixtures and fake. On the kit's code: 27
passed. Under each of the 11 mutants: exit 1, only that mutant's test fails, no ERROR line (`VS3/probe/probe1.json`,
`probe-<id>.txt`). So no survivor is an equivalent mutant, and each test is the fix I propose. My first run of the
probe failed on my own test (I had not copied `rules_78b.py` beside the copied `budget.py`); corrected, then as above.

## 3. The kit's new mutants (item 3)

One run per mutant with the runner's command without `-x` and with `--tb=short` (`VS3/scripts/item3_run.py`; the
runner's `prepare()`; baselines exit 0: 372 passed three times, 72 passed for the rules file). Outputs:
`VS3/item3/<id>.txt`, the digest `VS3/item3/digest.txt`. Each run: exit 1, FAILED lines, 0 ERROR lines. "First" is the
first failing test in file order, which is what the runner's `-x` run records; it equals the spec's `killed_by` for
all 15 gated entries (M).

| Mutant | Where | Changes what `describes` says | The failing assertion (M) | All failing tests (M) | Right reason |
|---|---|---|---|---|---|
| `R91F3-m-rx1-cap-override-ignored` | budget.py:86 | yes (`if False and override.exists()`) | `test_gated_78b.py:1876`: after the override 40 h ahead is written, `hours_left_upper` 20.0 != 40.0 | RW-2's test (4 cases, the RX-3 block), RX-1's test (`:2109`, four caps differ) | yes; the recorded case id misleads (VT-11) |
| `R91F3-m-rx1-earlier-override-replaces-the-cap` | budget.py:88 | yes (`>` to `!=`) | `:2109`: `pod-earlier` 13:00 != 14:00 | RX-1's test | yes |
| `R91F3-m-rx1-caps-of-this-kit-only` | budget.py:79 | yes | `:2109`: `pod-gateb`, `pod-stage1`, `pod-probe-x` missing | RX-1's test | yes |
| `R91F3-m-rx2-intents-of-this-kit-only` | budget.py:97 | yes | `:2043`: the three other kits' intents missing | BW-1's test | yes |
| `R91F3-m-rx3-cap-above-the-fallback-counts-fifteen-hours` | budget.py:118 | yes | `:1870`: `hours_left` of a cap 15.5 h ahead is 15.0 | RW-2's test (4 cases), RX-1's test (`:2115`: `pod-far` 15.0 != 40.0) | yes; the recorded case id misleads (VT-11) |
| `R91F3-m-rx4-only-the-first-orphan-is-stopped` | host.py:327 | yes (`pods[:1]`) | `:2140`: the exit says "1 of 1", the test wants "3 of 3" | RX-4's test, RX-7's test (`:2179`) | yes (the text is the count of stops; the next line `:2143` holds the three stop actions) |
| `R91F3-m-rx5-intent-written-after-the-create-call` | host.py:409 | yes (the `api("POST", "/pods")` line moved above the `save`) | `:1049`: at the POST the intent is None and no intent is counted | the create-body test (both families) | yes |
| `R91F3-m-rx6-a-200-reply-that-is-not-json-is-a-traceback` | host.py:164 | yes (`ValueError` taken out) | `:2240`: `host.api(...)` raises `JSONDecodeError` (or `UnicodeDecodeError`) through the test | RX-6's test (4 cases) | yes, but by an exception, not an assertion (VT-12) |
| `R91F3-m-rx7-every-stop-counts-as-confirmed` | host.py:342 | yes | `:2172`: `stops_text([{"confirmed": False}])` says "it was stopped … 1 of 1" | RX-7's test | yes |
| `R91F3-m-rx7-it-was-stopped-whatever-was-confirmed` | host.py:343 | yes | `:2172`: "it was stopped … 0 of 1" | RX-7's test | yes |
| `R91F3-m-rx7-reconcile-exit-ignores-its-stops` | host.py:364 | yes | `:2179`: "it was stopped … 2 of 2", wanted "NOT … 1 of 2" | RX-7's test | yes |
| `R91F3-m-rx7-create-exit-ignores-its-stops` | host.py:423 | yes | `:2194`: "it was stopped … 1 of 1", wanted "NOT … 0 of 1" | RX-7's test | yes |
| `R91F3-m-rw5-a-price-not-above-zero-is-allowed` | host.py:378 | yes (`price > 0` dropped) | `:765`: `host.price_allowed(0) is False` | the guard's test (30 cases, all at `:765`), the one-rule test (`:2295`), the create test (`:2311` "DID NOT RAISE", 5 cases) | yes; the recorded case id misleads (VT-11) |
| `R91F3-m-rw5-a-price-of-zero-is-allowed` | host.py:378 | yes (`>= 0`) | `:765`: the same | 30 + 1 + 3 cases | yes; as above |
| `R91F3-m-rw5-a-negative-price-is-allowed` | host.py:378 | yes (`!= 0`) | `:765`: `host.price_allowed(-0.01) is False` | 30 + 1 + 2 cases | yes; as above |
| `R92-m-rules-price-not-above-zero-allowed` | rules_78b.py:974 | yes (`0 <` dropped) | `test_rules_78b.py:784`: `not R.price_allowed(0)` | `test_10_zero_hold_guard` | yes |

M: the rule behind the three `rw5` mutants is also held at the create itself, without the one-line check: my mutant
`a02` (the function right, the guard at the create skipping a price of 0 or below) is killed by
`test_create_refuses_…[olmo2-7b-0-False]`, and without `-x` it fails 8 cases of that test and the 5 cases of
`test_r91_f3_a_create_whose_reply_has_a_price_that_is_not_above_zero_…` (`VS3/teeth/summary-b01.json`).

## 4. Findings

`fix` names the test in `VS3/probe/test_vt3_probe.py` (M: passes on the kit's code, fails under the mutant) and the
mutant text in `VS3/vt-gated.json` or `VS3/vt-gated2.json`. Each probe test can go into section 4d of
`tests/test_gated_78b.py` as it is (it uses that file's helpers through the name `G`).

| ID | Severity | Where | What | Evidence | Fix |
|---|---|---|---|---|---|
| VT-1 | minor | KIT/host.py:233-237 (no test); KIT/tests/test_gated_78b.py:1204-1220 | Survivor `b04`. R-91 point 5: a page that is not v2's form is a refusal, never a shorter list. `LISTING_FAULTS` has eleven forms, but none where a 200 page has a `pagination` block and NO `pods` list (the key missing, or null). A change that reads such a page as a page without pods passes all 848 tests. The account is then read as empty: the budget counts no pod, the orphan check finds none, and `account.py` prints 0 pods (I: by its code). The kit's code refuses (M). | M: `b04` survived 372 and 848. M (probe, 12 cases: six forms, on page 1 and on page 2): the kit gives `(200, None)` and "cannot list pods (200)" for the listing, the orphan check and `budget.py check` (exit not 0 and not 3, no log line); under `b04` it gives `(200, [])`. | Add to `LISTING_FAULTS`: "no pods key" `{"list": [(200, {"pagination": {"nextCursor": None, "hasNextPage": False}})]}`, "pods is null", and "the second page has no pods key" (`[None, (200, {...})]`). The two tests that take `LISTING_FAULTS` (`:1225`, `:1624`) then hold it for the listing, the budget and `account.py`. Or take `test_vt3_b04_…`. Mutant: `b04`. |
| VT-2 | minor | KIT/host.py:425 and :628 (no test of the value); KIT/tests/test_gated_78b.py:1434, :489-515 | Survivors `a21` and `a19`. R-92's cap rules are held on the READER side only: every budget test writes `pod.json` and `cap-override.json` by hand. No test reads the cap that `host.py create` writes (`:1434` holds the key set, not the value), and the extend-cap test (`:489-515`) holds `budget_guard` only. So (a) a create that records another time as `cap_stop_utc`, or (b) an extend-cap that writes the pod timer's new stop under another key than `stop_at_utc`, passes all 848 tests. (a): the budget reads a cap that has passed and counts 15 h, which is under an `a1_pass` pod's 16.5 h cap (M: `rules_78b.e_cap_hours(f, "a1_pass")` is 16.5; R: KIT/RULES-78B.md:120). (b): the pod runs to its extended stop and the budget counts it to its first cap only, which is RX-1's own case. The kit's code is right (M). | M: both survived 372 and 848. M (probe): after `host.create` the kit's `pod.json` holds the settings' `2026-11-20T20:00:00+00:00` and `budget.caps_by_pod_id()` gives it; after `host.extend_cap` the override holds `stop_at_utc` and `caps_by_pod_id()` gives the new stop. Each test fails under its mutant. | `test_vt3_a21_a_created_pods_record_holds_the_stop_timers_cap_and_the_budget_counts_to_it` and `test_vt3_a19_an_extension_written_by_extend_cap_is_the_cap_the_budget_counts`. Mutants: `a21`, `a19`. |
| VT-3 | minor | KIT/host.py:418-423 (no test) | Survivor `a09`. After a create whose reply fails the kit looks for its pod three times, 20 s apart. In every test the pod is in the listing at the first look or never. So a change that lists three times and takes a pod from the first look only passes all 848 tests. A pod that shows 40 or 60 s after the reply would then run untracked: the exit says "pod creation failed", there is no `pod.json`, nothing stops it until the next reconcile. Whether v2 lists a new pod at once is not known (the earlier verifier's point 15). The money verifier's VH3 (one look) is killed only through the number of sleeps and listings (I: `:1148-1149`). The kit's code is right (M). | M: `a09` survived 372 and 848. M (probe, the pod hidden for the first 1 or 2 looks): the kit stops it ("it was stopped: stop confirmed for 1 of 1", sleeps `[20] * look`, one stop action, the line in `orphans.jsonl`); under `a09` the exit is "pod creation failed (500); see create-result.json". | `test_vt3_a09_a_pod_that_shows_only_at_a_later_look_is_stopped` (2 cases). Mutant: `a09`. |
| VT-4 | minor | KIT/host.py:347-352, :361-365 (no test) | Survivors `a10` and `a11`. No test of the kit names `archive_attempt` or a `…-failed-…` file (M: grep over `tests/`). host.py's own rule (its docstring, `:33-35`): an earlier attempt's intent is archived ONLY after the listing shows no pod of this host's name. If the archive runs before the listing (`a10`) and the listing then fails, the intent is gone from the committed spend while its pod may exist: BW-1's rule is lost on the retry path. `a11` (nothing is ever renamed) passes too: the next create then writes over the earlier attempt's records. The kit's code is right (M). | M: both survived 372 and 848. M (probe): with a stale intent, (a) a listing that fails leaves the three files and the intent stays counted (2.0 h, 3.70 USD); (b) an untracked pod is stopped and nothing is renamed; (c) a listing without the pod renames the three files to `…-failed-STAMP.json` with their bytes, and the intent is no longer counted. `a10` fails at (a), `a11` at (c). | `test_vt3_a10_a11_an_earlier_attempts_records_are_renamed_only_after_a_listing_without_the_pod`. Mutants: `a10`, `a11`. |
| VT-5 | minor | KIT/host.py:359-360 (no test) | Survivor `x01`. "host.py create … refuses a second" (host.py:9). No test holds that `reconcile` and `create` refuse a host that has `pod.json`; the tests remove `pod.json` by hand before a second create (`:1135`, `:1443`). Without the refusal, a second `create` or `reconcile` for a host whose pod runs takes that pod for an untracked one and STOPS it, writes it to `orphans.jsonl` and moves the name suffix (M). Older than R-91, but R-91 rewrote the listing this path now runs into. The kit's code is right (M). | M: `x01` survived 372 and 848. M (probe): the kit refuses both calls with "a pod was already created for this host; reconcile before creating another", sends no call, leaves the pod RUNNING and `pod.json` as it was; under `x01` the exit is "…existed without pod.json: it was stopped: stop confirmed for 1 of 1". | `test_vt3_x01_a_host_that_has_a_pod_record_is_refused_before_any_call`. Mutant: `x01`. |
| VT-6 | nit | KIT/budget.py:103-104 (no test); KIT/tests/test_gated_78b.py:1866-1880 | Survivor `a12`. RX-3's test holds "a cap above 15 h counts in full" for a LISTED pod. No test has a create INTENT whose cap is more than 15 h ahead (the intents in the tests: 2, 3, 4, 5 and 9 h, none, passed). A change that counts such an intent for 15 h passes all 848 tests. Today's largest cap is 16.5 h, so the under-count is 1.5 h × $1.85 = $2.78 while that create is in flight (E). | M: `a12` survived 372 and 848. M (probe): intents 20 h and 21 h ahead count 37.00 and 38.85 USD, with the guard's last allowed and first refused hour; under `a12` each counts 15 h. | `test_vt3_a12_a_create_intent_counts_until_its_cap_also_above_fifteen_hours`, or two more intents in BW-1's test. Mutant: `a12`. |
| VT-7 | nit | KIT/budget.py:172-173 (no test) | Survivor `a14`. Every `budget.py check` in the tests passes the price 1.85 (M: 7 call sites), which is `PLANNING_PRICE`. So a check that ignores its PRICE argument passes all 848 tests. No effect today: both callers pass the planning price (R: KIT/launch.py:292, KIT/host.py:616). It matters as soon as a caller passes another price (the lead has put the planning price to the user: R-93, VR-2). | M: `a14` survived 372 and 848. M (probe, 6 cases at $3.70, $1.00 and $10.00): the kit counts hours × the given price, exactly at the reserve and one cent below; under `a14` all 6 fail. | `test_vt3_a14_the_check_counts_the_new_pod_at_the_price_it_is_given`. Mutant: `a14`. |
| VT-8 | nit | KIT/account.py:54; KIT/tests/test_gated_78b.py:1369-1371 | Survivor `b14`. "running" in `account.py` is the budget's rule (R-91 point 6). The account tests list RUNNING, STARTING and EXITED pods only, so a list that leaves out EXITED alone (a TERMINATED pod shown as running) passes. A display rule; no money. | M: `b14` survived 372 and 848. M (probe): with TERMINATED, EXITED, ERROR, an unknown status, no status and PROVISIONING, the kit prints the last four; under `b14` it prints the deleted pod too. | `test_vt3_b14_accounts_running_list_is_the_budgets_rule_for_every_status`, or the three more pods in `:1369`. Mutant: `b14`. |
| VT-9 | nit | KIT/budget.py:71 (no test) | Survivor `b15`. `kit_folders()` is this kit's folder AND the folders that match `KITS_GLOB`. Both tests that call it run in a folder named `family-probe-s78-…`, which the glob finds anyway. Run from a folder that matches no pattern (`runkit/stage1-78b` itself), a `kit_folders()` without `HERE` would skip this kit's own caps and intents. Working copies have matching names, so no effect in a planned run. | M: `b15` survived 372 and 848. M (probe, `budget.py` loaded from a folder `runkit/stage1-78b` beside `stage1-olmo`): the kit reads both folders' caps and its own intent; under `b15` only `stage1-olmo`. | `test_vt3_b15_a_kit_folder_whose_name_matches_no_pattern_still_reads_its_own_hosts`. Mutant: `b15`. |
| VT-10 | nit | KIT/budget.py:155-156; KIT/tests/test_gated_78b.py:2024-2026 | My mutant `b01` (the first EXITED or TERMINATED pod of the listing ENDS the count, `continue` to `break`) is killed, but by ONE assertion of 372 tests, and that line is about another rule: BW-1's intent test appends a PROVISIONING pod behind an EXITED one (`:2024`). In every other budget test the stopped pods come last. The account holds one EXITED pod today (the canary), so "a pod listed after a stopped pod is counted" is the live case. | M: `b01` without `-x`: 1 failed (`:2026`), 371 passed (`VS3/teeth/summary-b01.json`). | In `test_r91_the_budget_counts_every_pod_…` (`:1288-1290`) list the EXITED pod FIRST and add a TERMINATED pod between the two counted pods (the expected rows do not change). Add `b01` to the spec. |
| VT-11 | nit | KIT/tests/mutation_spec_gated_78b.json (`killed_by` of 5 entries); KIT/tests/test_gated_78b.py:764-765, :1866-1880 | Five kills are recorded under a parametrized case that has nothing to do with the rule. (a) The three `rw5` mutants: `killed_by` is `…[olmo2-7b-1.79-True]`, the case of an ALLOWED price; the killer is the one-line check `:765`, which runs in each of the 30 cases. (b) `rx1-cap-override-ignored` and `rx3-cap-above-…`: `killed_by` is `…cap_has_passed…[at this very second]`; the RX-3 block (`:1866-1880`) sits inside a test with 4 cases on a PASSED cap and runs 4 times. The assertions are the right ones (section 3). | M: section 3. | Cheap, or leave it and say so in the spec's note. (a) Move `:765` into `test_r91_f3_the_price_guard_and_the_budget_share_one_rule_…` (`:2285`; it has the same values); the first kill is then the create case of a 0 or negative price. (b) Move `:1866-1880` into its own test. Then set the five `killed_by` again from a run. |
| VT-12 | nit | KIT/tests/test_gated_78b.py:2240 (also :2247, :2255) | `R91F3-m-rx6-…` is killed because `host.api(...)` raises `JSONDecodeError` THROUGH the test body, not because an assertion fails. It is a FAILED test with no ERROR line, so the runner's rule counts it, and a traceback is what the mutant is. But RV-8's and RW-3's tests take care that "a test fails on an assert" (`_or_raised`, `:1699-1704`); RX-6's test calls `host.api`, `host.stop` and `host.list_pods` bare, and `_or_raised` would not help: it catches `http.client.HTTPException` only. | M: `VS3/item3/R91F3-m-rx6-…txt`: 4 cases, each `E   json.decoder.JSONDecodeError` or `UnicodeDecodeError` at `:2240`. | In RX-6's test call through a helper that returns `{"raised": type(exc).__name__}` for a `ValueError` (as `_or_raised` does for http.client's errors), so the first failure is `assert reply == (0, {"error": error})`. |

## 5. Survivors that another round-3 finding holds already (no new id)

| My mutant | The same mutation as | The lead's ruling | Measured by me |
|---|---|---|---|
| `a03` the price guard's exit text always says "stop confirmed: True" (host.py:433) | VH1 (VM-4) | R-93 point 7 | survived 372 and 848 |
| `a26` `price-guard-stop.json` only when the stop is confirmed (host.py:431) | VH2 (VM-4) | R-93 point 7 | survived 372 and 848 |
| `a15` `budget.lock()` takes a shared lock (budget.py:50) | VB02 (VR-9) | R-93 point 5 | survived 372 and 848 |

Also M (`VS3/runs/probe-price.out`, 23 values): `rules_78b.price_allowed` and `host.price_allowed` agree on every
value but an integer too large for a float (10**400, -10**400), where `rules_78b.price_allowed` raises
`OverflowError`. That is VM-1 and VR-10 (R-93 point 6). After the lead's change the rules test holds 0, 0.0, -0.01
and 0.01 (`tests/test_rules_78b.py:784`), and my five mutants of that function are all killed there.

## 6. Commands run, with exit status

`PY`, `SB` as in the first brief. Each pytest, mutation and probe command ran under `sandbox-exec -p "$SB"` with
`PY -B`. A runner exit of 1 means "a survivor or an invalid run is in this shard" (the runner's own rule); no run was
invalid and none timed out.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the two briefs, the fixer's report, re-verification 2 read; `git -C WS status`, `diff`, `rev-parse` (read only) | 0 | HEAD 5469c6a, 13 changed files and 1 new |
| 2 | `cp -pR WS VS3/C`; `rm VS3/C/.git` | 0 | 224 MB |
| 3 | `python3 scripts/make_vt_mutants.py` | 0 | 26 + 5 mutants, 0 problems |
| 4 | `run_vt.py gated C … BASELINE`; `run_vt.py kit C … BASELINE` | 0, 0 | 372 passed (35 s); 848 passed (144 s) |
| 5 | `run_vt.py gated` shards g0 and g1 (at the same time) and `run_vt.py rules … ALL` | 1, 1, 0 | 8 killed, 5 survived; rules 5 killed |
| 6 | `run_vt.py gated` shards g2 and g3 | 1, 1 | 7 killed, 6 survived |
| 7 | `run_vt.py kit`, one mutant a shard: `a03`, `a09`, `a10` at the same time | 1 ×3 | 3 survived; baselines 0; 8 min 29 s |
| 8 | the same: `a11`, `a12` at the same time | 1 ×2 | 2 survived; baselines 0; 8 min 59 s (the longest command) |
| 9 | the same, one at a time: `a14`, `a15`, `b04`, `b14`, `b15`, `x01` | 1 ×6 | 6 survived; baselines 0 |
| 10 | `item3_run.py gated` (three shards of 5, each beside one run of command 9) and `item3_run.py rules` | 0 ×4 | section 3 |
| 11 | a price probe (inline: `rules_78b.price_allowed` and `host.price_allowed` on 23 values) | 0 | section 5 |
| 12 | `python3 scripts/make_vt_mutants2.py`; `run_vt.py gated … ALL` (g4) | 0, 1 | 2 killed, 3 survived |
| 13 | `run_vt.py kit`: `a19`, `a21` at the same time; later `a26` | 1 ×3 | 3 survived; baselines 0 |
| 14 | `probe_run.py` | 0 (first run: the baseline failed on my own test; corrected) | baseline 27 passed; 11 mutants, each fails its own test |
| 15 | `item3_run_vt.py gated` on `b01`, `a02`, `a18` without `-x` | 0 | VT-10; section 3's note |
| 16 | WS checked again: `git status`, `rev-parse HEAD`, one hash over both kit folders against my copy, 8 file hashes | 0 | unchanged; my copy equal |

Every command was started in the foreground and ended in under 10 minutes (M: `date -u` before and after).

## 7. Not done, and limits

- The 22 mutants killed in the first pass were not run again against the whole folder (section 2).
- I ran none of the kit's other mutants (the lead's full run does).
- My mutants are single changes of right code. They show what the tests would let pass; they do not show a defect.
- The probe's tests are mine and unreviewed. The fixer should read each before it goes into the kit.
- Nothing here was checked against the live API.
'''
out.write_text(text)
print(len(text.splitlines()))
