
---

# Fix round 4

Status: **DONE.** Started 2026-11-28 11:28 UTC, written 2026-11-28 12:12 UTC. One fixer, no sub-agent. Writes only in
`B/ws-rp` and under `B/reports/` (`rp-fix3.md`, this section; scratch `F4` = `B/reports/rp-fix4-scratch`). No network
call, pod, spend, install, download, commit or git state change. No pod env and no token was printed or saved (the
tests use synthetic canaries only). Nothing was read or written in the main checkout, except that `PY` is its venv's
Python (as in every round).

The findings are those of `rp-verify3-money.md` (VM-*), `rp-verify3-tests.md` (VT-*) and `rp-verify3-regress.md`
(VR-*). **The lead's ruling R-93** (`B/lead/rp-fix3-brief.md`, section "Round 4") binds this round and says that it
overrides "fix every finding" where the two differ. So six findings got no change (section F4.2).

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`. Line numbers are those of WS's
final files (SHA-256 in F4.6).

## F4.0 Summary

- **Fixed: 25 findings.** VM-1, VM-4, VM-5, VM-7, VM-8; VT-1 to VT-12; VR-1, VR-4 to VR-10.
- **Not fixed, by R-93's decision (no code or document change): 6.** VM-2, VM-3, VM-6, VR-2, VR-3, VR-11.
- **Rejected as wrong: none.**
- **Suites (M):** 7-8B kit **848 before, 890 after** (42 new cases); stage-1 kit **762**, unchanged. Both under the
  network-deny sandbox.
- **Mutants (M):** 22 new gated mutants and 1 new rules mutant (`R93-m-*`): **23 killed, 0 survived, 0 invalid**, on
  the final files. Earlier mutants run again: 8 gated and 9 rules, all killed. No earlier mutant needed a new find
  text. Five earlier entries have a new `killed_by` (VT-11).
- **Scanner (M):** 0 REST v1 call sites in live code.
- **Kit code that changed behaviour (three places, each asked for by R-93):** `rules_78b.finite()` (an integer too
  large for a float is `Refused`), `host.orphan()` (a flush after each line), `budget.caps_by_pod_id()` (the later
  cap when one pod id is in two kit folders). Every other change is a comment, a docstring, a document, a test or a
  mutant. **No rule of R-92 was changed.**

## F4.1 Findings fixed

`T::` = `KIT/tests/test_gated_78b.py::`. Mutant ids are in `tests/mutation_spec_gated_78b.json` unless the rules spec
is named. "(the verifier's)" means the test or the mutation is the verifier's own text, read and adapted to the test
file's names.

| ID | Change (R) | Test | Mutant(s) |
|---|---|---|---|
| **VM-1** (= VR-10) | `KIT/rules_78b.py:717-727`: `finite()` catches `OverflowError` and raises `Refused`; `:978-979` (`price_allowed`'s docstring). `KIT/RULES-78B.md:171-172`, `:175` | `tests/test_rules_78b.py:785-803` in `test_10_zero_hold_guard`: `price_allowed(10**400)` and `(-10**400)` are False; `free_space_ok(10**400)` is False; `finite`, `launch_allowed(huge, 1)`, `launch_allowed(44.85, huge)` and `launch_allowed(…, price=huge)` raise `Refused`. An `OverflowError` that comes through is turned into a value, so the test fails on an assert | rules spec: `R93-m-rules-finite-overflow-not-caught` |
| **VM-4** (a) | no code change (the code was right) ; one README sentence, `KIT/README.md:205-207` | `T::test_r91_f4_a_price_guard_stop_that_is_not_confirmed_says_so_is_recorded_and_the_pod_stays_counted` (6 cases: cost 0, 12, null x the pod stays PROVISIONING or goes to RUNNING): the exit text ends "stop confirmed: False"; `price-guard-stop.json` has `confirmed` false, status 200, 1 attempt; 1 action and 12 reads; `pod.json` stays; the budget counts the pod (15 h at $10, or at 12) with the guard's decision | `R93-m-vm4-price-guard-exit-always-says-stop-confirmed` (VH1), `R93-m-vm4-price-guard-stop-recorded-only-when-confirmed` (VH2) |
| **VM-4** (b) | no code change | `T::test_r91_f4_an_orphan_stop_that_v2_accepts_but_never_confirms_is_not_counted_as_confirmed`: reconcile with a pod that stays RUNNING after an accepted action: "0 of 1"; two pods, both actions accepted, one reads EXITED: "1 of 2"; a create whose reply fails and whose pod stays RUNNING: "0 of 1" | `R93-m-vm4-an-accepted-stop-action-counts-as-confirmed` (VH30) |
| **VM-5** | `KIT/host.py:345` (`handle.flush()` after each line), `:335-337` (docstring); `KIT/README.md:217-218` | `T::test_r91_f4_each_orphans_line_is_on_disk_before_the_next_pods_stop_starts`: the fake's hook reads `orphans.jsonl` when each stop action arrives: no line at the first, pod-a's whole line at the second, pod-a's and pod-b's at the third; the final file has the same five keys per line, in the same order | `R93-m-vm5-orphans-jsonl-not-flushed-after-each-line` |
| **VM-7** (= VR-5) | `KIT/host.py:388-390`; `KIT/README.md:203-205`; the docstring at `T…:2298-2299`. VR-5's words | the documents test (below) does not hold this sentence; no rule changed | none (a sentence) |
| **VM-8** | `KIT/budget.py:95-97` (the later cap is kept), `:80-82` (docstring) | `T::test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap`: 7 pods; the later cap in the folder that sorts first, and in the one that sorts last; three folders; an override in either folder; equal caps; the projection's rows, 96.00 USD committed and the guard's decision | `R93-m-vm8-the-kit-folder-read-last-gives-the-cap` (the rule before), `R93-m-vm8-the-kit-folder-read-first-gives-the-cap` |
| **VT-1** | no code change | 6 forms added to `LISTING_FAULTS` (`T…:1227-1233`): no `pods` key, `pods` null, an empty text, another key, and the first two on page 2. The two tests that take `LISTING_FAULTS` hold them for the listing, the orphan check, `budget.py check` and `account.py` (12 new cases) | `R93-m-vt1-a-page-without-pods-is-an-empty-page` (b04) |
| **VT-2** | no code change | `T::test_r91_f4_a_created_pods_record_holds_the_stop_timers_cap_and_the_budget_counts_to_it`, `T::test_r91_f4_an_extension_written_by_extend_cap_is_the_cap_the_budget_counts` (the verifier's) | `R93-m-vt2-pod-json-cap-is-the-create-time` (a21), `R93-m-vt2-extend-cap-writes-the-new-stop-under-another-key` (a19) |
| **VT-3** | no code change | `T::test_r91_f4_a_pod_that_shows_only_at_a_later_look_after_a_failed_create_is_stopped` (2 cases; the verifier's) | `R93-m-vt3-create-finds-its-pod-at-the-first-look-only` (a09) |
| **VT-4** | no code change | `T::test_r91_f4_an_earlier_attempts_records_are_renamed_only_after_a_listing_without_the_pod` (the verifier's) | `R93-m-vt4-earlier-attempt-archived-before-the-listing` (a10), `R93-m-vt4-earlier-attempt-never-archived` (a11) |
| **VT-5** | no code change | `T::test_r91_f4_a_host_that_has_a_pod_record_is_refused_before_any_call` (the verifier's) | `R93-m-vt5-a-second-create-is-not-refused` (x01) |
| **VT-6** | no code change | `T::test_r91_f4_a_create_intent_counts_until_its_cap_also_above_fifteen_hours` (the verifier's) | `R93-m-vt6-intent-cap-above-fifteen-hours-counts-fifteen` (a12) |
| **VT-7** | no code change | `T::test_r91_f4_the_check_counts_the_new_pod_at_the_price_it_is_given` (6 cases; the verifier's) | `R93-m-vt7-check-ignores-its-price-argument` (a14) |
| **VT-8** | no code change | `T::test_r91_f4_accounts_running_list_is_the_budgets_rule_for_every_status` (the verifier's) | `R93-m-vt8-account-shows-a-deleted-pod-as-running` (b14) |
| **VT-9** | no code change | `T::test_r91_f4_a_kit_folder_whose_name_matches_no_pattern_still_reads_its_own_hosts` (the verifier's; it restores `sys.path` and `sys.modules`) | `R93-m-vt9-this-kits-folder-only-by-the-glob` (b15) |
| **VT-10** | no code change | `T::test_r91_the_budget_counts_every_pod_whose_status_is_not_exited_or_terminated` (`T…:1308-1312`): the EXITED pod is listed first and a TERMINATED pod lies between the two counted pods; the expected rows did not change. M: the mutant now fails 15 cases in two tests (1 line before) | `R93-m-vt10-a-stopped-pod-ends-the-count` (b01) |
| **VT-11** | tests only. (a) the one-line check left the 30-case test (was `:765`); the one-rule test holds the same three values (`T…:2308`). (b) the RX-3 block is its own test, `T::test_r91_f3_a_recorded_cap_more_than_fifteen_hours_ahead_counts_in_full_and_so_does_a_later_override` (`T…:2341`) | the five mutants ran again; `killed_by` is set from that run (F4.4) | five earlier entries: `killed_by` only |
| **VT-12** | `T…:1722` (`_or_raised` takes the error classes to catch); RX-6's test calls `host.api`, `host.get`, `host.stop`, `host.list_pods`, `budget.main` and `host.create` through it with `ValueError` (`T…:2249` and below) | M: under `R91F3-m-rx6-…` the 4 cases now fail at `assert reply == (0, {"error": error})` with `{'raised': 'JSONDecodeError'}` (or `UnicodeDecodeError`): an assert, not an exception through the test (`F4/teeth-f4-a.json`) | the earlier `R91F3-m-rx6-…`, run again: killed |
| **VR-1** | the six lines: `KIT/README.md:160-165`; `KIT/host.py:47-49`; `KIT/budget.py:16-19`, `:43`, `:155`; `KIT/account.py:42` (and its docstring, `:9-10`). The three markers say `rp-migrate: keep-v1 (GraphQL balance kept by R-91; REST v2's /billing/balance measured 28 Nov 2026 as the fallback)`. No code path changed | `T::test_r91_f4_the_documents_say_what_the_code_and_the_measurements_say`: no file says "no balance"; the three markers hold that reason; no code string of the three tools names `/billing` or `/account/limits`; the only RunPod URLs in code are the v2 base (`host.py`) and the GraphQL URL (`budget.py`, `account.py`) | none (no rule). The earlier `R91-m-budget-balance-not-graphql` (its line changed) ran again: killed |
| **VR-4** | reword only, as R-93 decided; `ssh_address()` is unchanged. `KIT/host.py:59-65`, `:195-198`; `KIT/README.md:184`, `:195-197` | 3 cases added to `SSH_CASES` (`T…:953-956`): a stopped pod and a pod in ERROR that still list port 22 give the address (the record keeps it); the test also holds `ConnectTimeout=15` in the ssh options | `R93-m-vr4-runtime-ports-read-only-while-running`: the change R-93 decided AGAINST. Remove it if the lead later takes that change |
| **VR-5** | see VM-7 | | |
| **VR-6** | `KIT/RULES-78B.md:89-90`, the verifier's words | the documents test holds the new sentence and the absence of the old one | none (a sentence) |
| **VR-7** | `KIT/COPY-MANIFEST.json:7` (`note`), the verifier's words; one line of the file changed (M); the file keeps its `json.dumps(indent=1)` form | the documents test: the note names `tests/test_stage1_runkit.py` as the check, not `test_kit_78b_shell.py`, and the four files of `ADAPTED_BY_R2_K2` and `ADAPTED_BY_R91` | none (a note) |
| **VR-8** | `KIT/README.md:126-130` (the heading and three lines under it), `:231`, `:416`, `:419-422` (the mutant lists, with `R91F2`, `R91F3`, `R92`, `R93`); `KIT/host.py:77-78` | the documents test: the README names every `R9x` id family that the gated and the rules spec hold; the old heading is gone; "sections 4b to 4d" | none (sentences) |
| **VR-9** | no code change | `T::test_r91_f4_the_budget_lock_is_exclusive_and_is_released`: while `budget.lock()` is held, a second open of the lock file can take neither an exclusive nor a shared lock; after the block, and after a block that raised, it can. The file is `tmp_path/tmp/family-probe-budget.lock`: under the test's own temporary folder, and the test asserts that it is not the real lock file. The account test now holds the query's three field names (`T…:1407-1408`) | `R93-m-vr9-budget-lock-is-shared-not-exclusive` (VB02), `R93-m-vr9-budget-lock-takes-no-lock` (VB03), `R93-m-vr9-account-query-drops-spend-limit` (VA01) |
| **VR-10** | see VM-1 | | |

Notes on single fixes:

- **VR-9, no child process.** The verifier proposed a child process that holds the lock. The kit's PP10 guard refuses
  every real process start in a test, so the test uses a second `open()` of the lock file in the same process. M
  (`PY`, a probe in `F4`, deleted): `flock` locks belong to the open file, so under `LOCK_EX` a second open gets
  `BlockingIOError` for `LOCK_EX` and for `LOCK_SH`; under `LOCK_SH` it gets `LOCK_SH`; with no lock it gets both.
  Each of the two mutants fails its own assert.
- **VR-4, the facts of 24 Nov.** The 201 reply that said RUNNING, the 33 s and the EXITED pod that still listed its
  port are the regress verifier's measurements (rp-verify3-regress.md, section 4). I did not open that folder (its
  name holds "heldout") and did not measure them again; the texts name the date and R-93.
- **VR-7, checked again before the edit (M).** `grep` over WS (without `.git` and `tmp/`) for the first 16 hex digits
  of the SHA-256 of `COPY-MANIFEST.json`, `RULES-78B.md`, `README.md`, `rules_78b.py`, `host.py`, `budget.py`,
  `account.py` and the two test files: no hit. No test or code holds a hash of a file this round changed.
- **VM-8, one limit.** The comparison reads both caps as times. A pod id in two kit folders with one cap WITHOUT a
  time zone and one with it now raises `TypeError` in `caps_by_pod_id()` (the guard then exits non-zero: a refusal).
  Before, that case failed later, in `hours_left`, and only for a counted pod. I: every kit writes its cap with
  `+00:00` (the stop timer's settings), so this is not a planned case. No test holds it.
- **The fake has one new hook**, `at_action` (`T…:648`, `:684-685`): called with the pod id when a stop action
  arrives, before the action is done. VM-4 (b) and VM-5 use it.
- **The documents test is strict on purpose**: it fails when the three markers' reason, the README's mutant
  families or the manifest's note change. That is its job (VR-1, VR-7 and VR-8 were stale sentences).

## F4.2 Findings with no change, and why

R-93 lists these under "Do not fix in this round (the lead records each as a known limit; no code or doc change)".
The fixer's prompt names VM-3, VM-6, VR-2 and VR-3 among the findings to fix; R-93 says it overrides that. I made no
change for them and I do not judge them wrong.

| ID | Severity | R-93's reason | Evidence that nothing changed (M) |
|---|---|---|---|
| VM-3, VR-2 | minor | the planning price ($1.85/h), the plan rate ($1.79/h) and README.md:128 (now `:132`, the same text) are money rules the user set; the lead has put the change to the user | `PLANNING_PRICE_USD`, `RATE_USD` and that README sentence are byte-equal to before (`F4/round4.diff` has no line of them) |
| VM-6, VR-3 | minor | R-91 point 3 (the same env, the same start command) holds for this round; a v2 route for the in-pod timer is the next round | `host.create`'s env and start command lines are unchanged; no file of `experiments/durability/` is touched (outside the owned set) |
| VR-11 | nit | `launch.py` is outside the owned set; the README already says to read `orphans.jsonl` | `launch.py` unchanged |
| VM-2 | nit | no real reply has a price under about $0.00034/h, and the three rules agree | the three price rules are unchanged for a positive number |

## F4.3 Suites (M)

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, from WS, `PY -B`.

| Suite | Before | After |
|---|---|---|
| `runkit/stage1-78b/tests` | 848 passed (112 s; `F4/suite-78b-before.out`) | **890 passed** (119 s; `F4/suite-78b-final.out`) |
| `runkit/stage1-olmo/tests` | 762 | **762 passed** (77 s; `F4/suite-stage1-final.out`) |

The 42 new cases: 12 (6 listing faults in 2 tests), 3 (SSH cases), 1 (RX-3's own test), 6 and 1 (VM-4), 1 (VM-5),
1 (VM-8), 1 (the lock), 2 (VT-3), 1 (VT-4), 1 (VT-5), 2 (VT-2), 1 (VT-6), 6 (VT-7), 1 (VT-8), 1 (VT-9), 1 (the
documents). `git diff --quiet 5469c6a -- runkit/stage1-olmo`: exit 0.

## F4.4 Mutants (M)

Runner: the kit's own (`tests/run_mutants_gated_78b.py`, `tests/run_mutants_78b.py`) through `F4/run_ids.py` (round
3's script, unchanged): each shard under the sandbox, the baseline first with the same command. A kill is exit 1 with
a FAILED line and no ERROR line. Every report below ran on the final files: its tree hashes and its spec hash equal
the final bytes (M: a check over the 13 reports). No run was invalid; none timed out.

**New gated mutants: 22 of 22 killed** (`F4/mf4-1-00.json` to `-04.json`, `F4/mf4-2-00.json` to `-04.json`; 10
baselines, each exit 0, 414 passed):

| Id (`R93-m-…`) | File | First failing test (the runner's `-x` run) |
|---|---|---|
| `vm4-price-guard-exit-always-says-stop-confirmed` | host.py | `test_r91_f4_a_price_guard_stop_…[PROVISIONING-0]` |
| `vm4-price-guard-stop-recorded-only-when-confirmed` | host.py | `test_r91_f4_a_price_guard_stop_…[PROVISIONING-0]` |
| `vm4-an-accepted-stop-action-counts-as-confirmed` | host.py | `test_r91_f4_an_orphan_stop_that_v2_accepts_but_never_confirms_…` |
| `vm5-orphans-jsonl-not-flushed-after-each-line` | host.py | `test_r91_f4_each_orphans_line_is_on_disk_…` |
| `vm8-the-kit-folder-read-last-gives-the-cap` | budget.py | `test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap` |
| `vm8-the-kit-folder-read-first-gives-the-cap` | budget.py | the same |
| `vr9-budget-lock-is-shared-not-exclusive` | budget.py | `test_r91_f4_the_budget_lock_is_exclusive_and_is_released` |
| `vr9-budget-lock-takes-no-lock` | budget.py | the same |
| `vr9-account-query-drops-spend-limit` | account.py | `test_r91_account_lists_the_pods_the_same_way_…` |
| `vr4-runtime-ports-read-only-while-running` | host.py | `test_r91_record_of_gives_the_kits_record_keys_each_from_its_v2_field` (a status change moved the address keys too); the SSH cases fail as well |
| `vt1-a-page-without-pods-is-an-empty-page` | host.py | `test_r91_a_listing_that_is_not_complete_…[no pods key]` |
| `vt2-pod-json-cap-is-the-create-time` | host.py | `test_r91_f4_a_created_pods_record_holds_the_stop_timers_cap_…` |
| `vt2-extend-cap-writes-the-new-stop-under-another-key` | host.py | `test_r91_f4_an_extension_written_by_extend_cap_…` |
| `vt3-create-finds-its-pod-at-the-first-look-only` | host.py | `test_r91_f4_a_pod_that_shows_only_at_a_later_look_…[2]` |
| `vt4-earlier-attempt-archived-before-the-listing` | host.py | `test_r91_f4_an_earlier_attempts_records_are_renamed_…` |
| `vt4-earlier-attempt-never-archived` | host.py | the same |
| `vt5-a-second-create-is-not-refused` | host.py | `test_r91_f4_a_host_that_has_a_pod_record_is_refused_before_any_call` |
| `vt6-intent-cap-above-fifteen-hours-counts-fifteen` | budget.py | `test_r91_f4_a_create_intent_counts_until_its_cap_…` |
| `vt7-check-ignores-its-price-argument` | budget.py | `test_r91_f4_the_check_counts_the_new_pod_at_the_price_it_is_given[3.7-43.0-0]` |
| `vt8-account-shows-a-deleted-pod-as-running` | account.py | `test_r91_f4_accounts_running_list_is_the_budgets_rule_for_every_status` |
| `vt9-this-kits-folder-only-by-the-glob` | budget.py | `test_r91_f4_a_kit_folder_whose_name_matches_no_pattern_…` |
| `vt10-a-stopped-pod-ends-the-count` | budget.py | `test_r91_the_budget_counts_every_pod_…[PROVISIONING-True]` |

Each entry's `killed_by` is the test the runner reported.

**New rules mutant: 1 of 1 killed.** `R93-m-rules-finite-overflow-not-caught` (rules_78b.py), by
`test_10_zero_hold_guard` (`F4/rules4-00.json`; baseline exit 0, 72 passed).

**Earlier mutants run again: 17 of 17 killed.**

- Gated, 8 (in the two `mf4` runs):
  - the one earlier mutant whose find text lies in a line this round changed (M: `rp-fix3-scratch/touched_mutants.py`
    over the four specs): `R91-m-budget-balance-not-graphql` (`budget.py:43`; the line's comment changed, its find
    text did not);
  - VT-11's five. New `killed_by` from this run: the three `R91F3-m-rw5-*` are first killed by the create case of
    that price (`…[olmo2-7b-0-False]` twice, `…[olmo2-7b--1-False]`); `R91F3-m-rx1-cap-override-ignored` and
    `R91F3-m-rx3-cap-above-the-fallback-counts-fifteen-hours` by RX-1's own test;
  - `R91F3-m-rx4-only-the-first-orphan-is-stopped` (the loop the flush is in) and
    `R91F3-m-rx6-a-200-reply-that-is-not-json-is-a-traceback` (its test changed for VT-12).
- Rules, 9 (`F4/rules4-00.json` to `-02.json`): `R92-m-rules-price-not-above-zero-allowed`; the seven whose find
  text calls `finite` (`T2-m-req-no-floor`, `T2-m-s-pod-only`, `T2-m-free-space-strict`, `T2-m-launch-no-finite`,
  `T2-m-preflight-untuned-fallback`, `T2-m-preflight-one-preflight-off`, `K1R-m-oext-measured-ignored`); and
  `K1R-m-n-units-path-loose` (round 3's rule for a change to `tests/test_rules_78b.py`).

**No earlier mutant was re-targeted.** M (`F4/check_specs.py`): every find text of the four specs occurs exactly
once in its file and no id is twice (gated 297, rules 255, runner 151, scorer 292). The 275 earlier gated entries
are unchanged but for the five `killed_by` fields; the 254 earlier rules entries are unchanged (M: the script
compares them with the files as they were).

**Teeth without `-x`** (`F4/teeth-f4-a.json`; baseline 251 passed): `rx6` fails 4 cases on an assert (VT-12);
`vt10` 15 cases in 2 tests; `vr4` 5 cases in 2 tests; `vm5` 1; `vt2-pod-json…` 7 cases (its own test and the six
VM-4 cases); `vm8-…read-last…` 1. No ERROR line.

**Not run in this round:** the other 267 gated mutants, the other 245 rules mutants, and the runner and scorer
specs (R-93: the lead runs the whole specs after the merge).

**The lead's full-run commands** are those of F2.6; only the counts changed (gated 297, in shards of 14: shards 0 to
21; rules 255):

```
sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/run_mutants_gated_78b.py $ROOT $OUT/gated $OUT/gated.json ALL
sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/run_mutants_78b.py $ROOT $OUT/rules $OUT/rules.json ALL
$PY -B B/reports/rp-build-scratch/run_shards.py $ROOT $OUT gated 14 FIRST LAST
```

## F4.5 Scanner (M)

`PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` on WS, under the sandbox: exit
0 for the markdown and the `--json` form (`F4/scanner-fix4.md`, `F4/scanner-fix4.json`).

- **REST v1 hits in live code without a marker: 0. With a marker, outside tests: 0.**
- Kept on purpose: 3, the same three GraphQL sites (`account.py:43`, `budget.py:43`, `budget.py:156`), each now
  under the new reason text (VR-1).
- REST v1 hits in comments or documents without a marker: 12, in the same four files as in round 3 (`README.md` 4,
  `host.py` 5, `seal.py` 2, `tests/test_round33.py` 1).
- `ignore` markers in `host.py`, `budget.py`, `account.py`: 12, 4, 7 marked hits, as in round 3. No marker was added
  or removed.
- Field-name hits outside the files with a marker: the same 13 lines in 8 files; the two in
  `tests/test_rules_78b.py` are now at lines 1227 and 1229 (19 lines were added above them).

## F4.6 Files changed in this round, with SHA-256 (M: after the last run)

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/host.py | 6b73f3f345d133cb9bdb3883727cf2c7cf39f250c2eba16b5d9e97fdf4fef5df |
| runkit/stage1-78b/budget.py | 1aa6e4296d4f26a2ea3a7c33b37ca64b895a6b2a004e3ed87712e8b7823a4ae8 |
| runkit/stage1-78b/account.py | d3d89c28b6b3fc8f3c4e321ff6c9f9e7c8257974f87700c13d1bbf5c58700370 |
| runkit/stage1-78b/rules_78b.py | 1ac58e7a69ad06f0ed67e07f80758ec4c7d8e9b9d922029adb629e11bcf52ff4 |
| runkit/stage1-78b/README.md | 63d5da711dc5ee3baabe54fec790f49acca20078ec9cb251255d6c5ad648da42 |
| runkit/stage1-78b/RULES-78B.md | 24f8ec7b0935046ec6ea5e02973a6f6fe80ed0abde5baa7fdd75952d39a1eded |
| runkit/stage1-78b/COPY-MANIFEST.json | c7a1f74568960bcb94b417ce93389a2042c4f1e6954115f3cf5d72745c2df354 |
| runkit/stage1-78b/tests/test_gated_78b.py | 85a8335be42174d0410b78e7e188a4d36b04905c3428be53b09758f393120a64 |
| runkit/stage1-78b/tests/test_rules_78b.py | b6ca57ab2f2b8481923853ed76a2f692d5de5adf45d807bfecf54b4c0ae1be96 |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | cc7bc2a896b501dbd529cadfb05e84646846379520eb57414311cc59e39341de |
| runkit/stage1-78b/tests/mutation_spec_rules_78b.json | a2a212a42be03c19f7421f6a58d64f7650acbfcf946f37a45b9baad3e44dac3b |

Not changed in this round:

| File | SHA-256 |
|---|---|
| runkit/stage1-78b/tests/test_pp10_guard.py | 9b9fab83d94426d681e91907ac73af6ded339653a15091fd6c241e49b126dc60 |
| runkit/stage1-78b/tests/test_stage1_runkit.py | 3b2f5d6c0ec8215ad031e52cd370eaf6184128b4536832cdfcbb9aa2c9ae1926 |
| runkit/stage1-78b/tests/fixtures/runpod_v2_pods_openapi_extract.json | 68f6a67e0295917048dd126379721a96c35533fe5b2b240461c0d00fb49b3462 |

`F4/sha-before.txt` and `F4/sha-final.txt` hold both lists; `F4/before/` holds the files as they were;
`F4/round4.diff` is this round's change to the nine code, document and test files (635 changed lines; in the four
code files 31, 17, 5 and 13). `git status` in WS: the same 13 modified files and 1 new file as before this round,
HEAD 5469c6a, no commit; `runkit/stage1-olmo/` unchanged; no `__pycache__` outside `tmp/`.

All 11 changed files are in the owned sets of the three briefs: round 3's set, `budget.py` and `account.py` (R-93
points 1 and 9), and `rules_78b.py`, `RULES-78B.md` and the rules spec (the round-4 prompt and R-93 point 6).

## F4.7 Commands run, with exit status

`PY`, `SB` as in the first brief. Each pytest, mutation and scanner command ran under `sandbox-exec -p "$SB"`, from WS,
in the foreground. The longest took 3 min 41 s. No command was moved to the background.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the two briefs, the three verifier reports, round 3's report and the verifiers' probe and mutant files read; `git status`; 14 hashes | 0 | equal to the verifiers' tables |
| 2 | the whole 7-8B suite, before any edit | 0 | 848 passed, 112 s |
| 3 | a look at the four specs for find texts near the lines to change; `grep` for the nine files' hashes | 0 | VR-7's check |
| 4 | `python3 F4/edit_code_4.py KIT` (16 replacements, each exactly once), with `diff` of the four files | 0 (the command line ended 1: `diff`'s status for files that differ) | `F4/round4.diff` |
| 5 | `python3 F4/edit_docs_4.py KIT` (13 replacements and the manifest's note); `grep "no balance"` over five files | 0; grep 1 (no hit, as wanted) | |
| 6 | a `flock` probe with `PY` (two opens in one process) | 0 | VR-9's note |
| 7 | `python3 F4/edit_tests_4.py KIT F4` (19 + 1 replacements; inserts `F4/new_tests_f4.py.txt`) | 0 | |
| 8 | `PY -m pytest …` on `test_gated_78b.py` and `test_rules_78b.py` | 1 | 1 failed, 424 passed: my documents test wants the `R93` ids, which the spec did not hold yet |
| 9 | `python3 F4/check_specs.py KIT`; `python3 F4/add_fix4_mutants.py KIT F4`; the check again | 0, 0, 0 | gated 275 + 22, rules 254 + 1 |
| 10 | `PY -m pytest …` on five test files | 0 | 508 passed |
| 11 | `python3 rp-fix3-scratch/touched_mutants.py KIT F4/before <spec> R93-m-` for the four specs | 0 | one earlier mutant in a changed line |
| 12 | `PY F4/run_ids.py WS F4 m4a gated 4 @ids-gated-a.txt`; the same for `m4b` | 0, 0 | 11 + 11 killed; 8 baselines 0 (now in `F4/first-run/`) |
| 13 | `python3 F4/edit_tests_4b.py KIT` (the two VT-2 tests moved above the VM-4 tests, so that `vt2-pod-json…` is first killed by its own test; one README phrase); one inline replacement in `host.py`'s docstring | 0 | |
| 14 | `PY F4/run_ids.py WS F4 m4c gated 3 @ids-gated-c.txt` (the 8 earlier mutants and `vt2-pod-json…`) | 0 | 9 killed |
| 15 | `python3 F4/add_fix4_mutants.py KIT F4 F4/observed-killed-by.json` (sets `killed_by` from the runs) | 0 | 5 earlier entries' `killed_by` changed |
| 16 | `PY F4/teeth_f4.py WS F4/teeth.scratch F4/teeth-f4-a.json <6 ids>` | 0 | F4.4 |
| 17 | `PY F4/run_ids.py WS F4 rules4 rules 3 <10 ids>` | 0 | **10 killed**; 3 baselines 0; 9 s |
| 18 | **final** 7-8B suite | 0 | **890 passed**, 119 s |
| 19 | the stage-1 kit suite; `git diff --quiet 5469c6a -- runkit/stage1-olmo` | 0, 0 | 762 passed, 77 s |
| 20 | the scanner, markdown and `--json` | 0, 0 | F4.5 |
| 21 | `PY F4/run_ids.py WS F4 mf4-1 gated 5 @ids-final-1.txt`; the same for `mf4-2` | 0, 0 | **15 + 15 killed**; 10 baselines 0; 186 s and 213 s |
| 22 | final hashes; a check over the 13 final mutation reports (tree and spec hashes); `git status`, `git rev-parse HEAD`; `find … __pycache__` | 0 | F4.6 |

After command 15 no file of WS changed: commands 16 to 22 ran on the final bytes (M: `F4/sha-after.txt`, taken
before command 18, equals `F4/sha-final.txt`). `F4/new_tests_f4.py.txt` is the text as inserted at command 7; command
13 then moved two of its tests.

## F4.8 Open points and disagreements

No disagreement with a decision of R-93. Points for the lead:

1. **The README now holds the account's balance of 28 Nov** (`KIT/README.md:162-164`: `balanceAmount` 9.367155366,
   GraphQL 9.37, spend rate 0.021, limit 80), because R-93 point 1 says to give "the values above". The repository
   is public. If the lead does not want these figures in a public file, the sentence works without them; the
   documents test does not hold them.
2. **VR-4's mutant** holds a change that the lead decided against. It is useful only while that decision stands.
3. **VM-8's limit** (F4.1's note): two records of one pod id, one cap without a time zone.
4. **The 24 Nov facts in the documents** are the verifier's measurements, not mine (F4.1's note).
5. **VT-11's five `killed_by` fields** are the only change to earlier spec entries.
6. **Not provable here, as before:** a real create, stop and SSH; `cost` in a live 201 reply of THIS kit; that a
   live pod in ERROR answers 409 to `stop`; a real second page; the in-pod stop on a v2-created pod (VM-6, VR-3).
7. **The whole specs on the final files** are the lead's run: 30 of 297 gated and 10 of 255 rules mutants ran here.

## F4.9 Short summary

**Each finding:**

| Fixed (25) | Not fixed, R-93's decision (6) | Rejected | Not done |
|---|---|---|---|
| VM-1, VM-4, VM-5, VM-7, VM-8; VT-1, VT-2, VT-3, VT-4, VT-5, VT-6, VT-7, VT-8, VT-9, VT-10, VT-11, VT-12; VR-1, VR-4 (reword only, as decided), VR-5, VR-6, VR-7, VR-8, VR-9, VR-10 | VM-3 and VR-2 (the planning price: the user's money rule, put to the user); VM-6 and VR-3 (the in-pod timer's routes: R-91 point 3 holds, next round); VR-11 (`launch.py` is outside the owned set); VM-2 (no real reply has that form) | none | none |

**Suites (M):** 7-8B kit 890 passed (848 before); stage-1 kit 762 passed. Both under the network-deny sandbox.

**Mutants added (M), all killed, none invalid, each baseline exit 0 with the same command:**
`R93-m-vm4-price-guard-exit-always-says-stop-confirmed`, `R93-m-vm4-price-guard-stop-recorded-only-when-confirmed`,
`R93-m-vm4-an-accepted-stop-action-counts-as-confirmed`, `R93-m-vm5-orphans-jsonl-not-flushed-after-each-line`,
`R93-m-vm8-the-kit-folder-read-last-gives-the-cap`, `R93-m-vm8-the-kit-folder-read-first-gives-the-cap`,
`R93-m-vr9-budget-lock-is-shared-not-exclusive`, `R93-m-vr9-budget-lock-takes-no-lock`,
`R93-m-vr9-account-query-drops-spend-limit`, `R93-m-vr4-runtime-ports-read-only-while-running`,
`R93-m-vt1-a-page-without-pods-is-an-empty-page`, `R93-m-vt2-pod-json-cap-is-the-create-time`,
`R93-m-vt2-extend-cap-writes-the-new-stop-under-another-key`, `R93-m-vt3-create-finds-its-pod-at-the-first-look-only`,
`R93-m-vt4-earlier-attempt-archived-before-the-listing`, `R93-m-vt4-earlier-attempt-never-archived`,
`R93-m-vt5-a-second-create-is-not-refused`, `R93-m-vt6-intent-cap-above-fifteen-hours-counts-fifteen`,
`R93-m-vt7-check-ignores-its-price-argument`, `R93-m-vt8-account-shows-a-deleted-pod-as-running`,
`R93-m-vt9-this-kits-folder-only-by-the-glob`, `R93-m-vt10-a-stopped-pod-ends-the-count` (gated spec, 22) and
`R93-m-rules-finite-overflow-not-caught` (rules spec, 1). Earlier mutants run again: 8 gated, 9 rules, all killed.

**Changed files with SHA-256:** the table in F4.6 (11 files).
