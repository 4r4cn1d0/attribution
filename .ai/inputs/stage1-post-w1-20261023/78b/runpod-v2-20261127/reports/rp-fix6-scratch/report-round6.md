
# Fix round 6

Status: **DONE.** Started 2026-11-28 14:39 UTC, written 2026-11-28 15:02 UTC. One fixer, no sub-agent. Writes only in
`B/ws-rp` and under `B/reports/` (`rp-fix3.md`, this section; scratch `F6` = `B/reports/rp-fix6-scratch`). No network
call, pod, spend, install, download, commit, git state change, message or session. No pod env and no token was printed
or saved. Nothing was written, run or created in the main checkout (`PY` is its venv's Python, as in every round; the
scanner is read from the plugin cache). Every pytest, mutation and scanner command ran under `sandbox-exec -p "$SB"`
with `PY -B` and `PYTHONDONTWRITEBYTECODE=1`, in the foreground; the longest took 3 min 33 s.

The findings are VY-1 to VY-7 of `rp-verify5.md` (1 minor, 6 nits). R-93 and R-94 (`B/lead/rp-fix3-brief.md`) bind
this round; the owned files are round 5's nine (F5.6). New mutant ids start with `R94-m-`.

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `T` =
`KIT/tests/test_gated_78b.py`, `S` = `B/reports/rp-verify5-scratch`. Line numbers are those of WS's final files
(SHA-256 in F6.6).

## F6.0 Summary

- **Fixed: VY-1 (minor) and all six nits, VY-2 to VY-7.** Rejected: none. No fix conflicts with R-93 or R-94 (F6.2).
- **No code line changed.** `budget.py` differs in docstrings only (M: its syntax tree without docstrings and its
  comment tokens equal round 5's); `host.py`, `rules_78b.py` and `account.py` are unchanged.
- **Suites (M, under the network-deny sandbox):** 7-8B kit **908 passed** (900 before; 8 new cases); stage-1 kit
  **762 passed**.
- **Mutants (M):** 5 new (`R94-m-vy2` to `-vy5` gated, 1 rules) and 31 earlier ones run again: **36 killed,
  0 survived, 0 invalid**; every baseline exit 0 with the same command (432 passed gated, 72 passed rules). The
  round-5 re-verifier's five survivors (`VY-m-h2`, `-d2`, `-d3`, `-r6`; `-h3` was killed by an exception) are now
  all killed on an assert.
- **Find texts (M):** every find text of the four specs occurs exactly once; no earlier mutant's find text lies in a
  line this round changed; no mutant was re-targeted.
- **Files changed: 6**, all in the owned set (F6.6).

## F6.1 Each finding

| Id | Severity | Change (R) | Test (M: passes) | Mutant (M: killed) |
|---|---|---|---|---|
| VY-1 | minor | `T:1401`, `:1416`, `:1632`, `:1671`: the fake GraphQL reply's `spendLimit` and the two asserts on it are now 55, a made-up number (the verifier's fix). `_run_account`'s docstring says the reply's three values are made up (`T:1626-1628`). `KIT/README.md:167` "(R-94: no kit file holds a figure of the account)" is now true for the four figures R-94 names (M: the grep of F6.5) | the two tests that use the reply pass with the new value: `test_r91_account_lists_the_pods_the_same_way_…` and `test_r91_f1_account_never_shows_a_listing_that_is_not_complete_…` (19 cases). No test can hold "this number is not the account's" without holding the account's number, so the check stays the merge grep (F6.5 gives the pattern) | no rule. The 10 `account.py` mutants were run again on the changed lines: 10 killed, `R93-m-vr9-account-query-drops-spend-limit` among them |
| VY-2 | nit | no code change | new: `T:2556` `test_r91_f6_the_line_of_a_stop_whose_action_v2_refused_is_on_disk_before_the_next_pods_stop_starts` (the verifier's probe test, with 6 more asserts): a pod in `ERROR` listed FIRST, five 409 replies to its stop action, sleeps `[5, 10, 20, 40, 60] + [10] * 12` (255 s). When the next pod's stop action arrives the file holds one whole line: `pod-failed`, status 409, 5 attempts, `ERROR`, `confirmed` false. The 409 reply's text is in no line | `R94-m-vy2-orphans-line-flushed-only-when-its-stop-action-was-accepted` (host.py; the verifier's `VY-m-h2`, the same texts): an assert, `T:2579` (the file is empty when the next pod's action arrives) |
| VY-3 | nit | `T:780` and `T:2330`: `assert (… / "price-guard-stop.json").exists()` before each of the two other reads. Every read of that file now has the assert before it (M: `grep`: reads at `T:781`, `:2331`, `:2425`) | the two tests: `test_create_refuses_a_missing_non_finite_or_over_ten_dollar_price_…` (30 cases) and `test_r91_f3_a_create_whose_reply_has_a_price_that_is_not_above_zero_…` (5 cases) | `R94-m-vy3-price-guard-stop-recorded-only-for-a-numeric-price` (host.py; the verifier's `VY-m-h3`): now an assert, `T:780` (`assert False` + `where False = exists()`), no `FileNotFoundError` |
| VY-4 | nit | docstrings and one README sentence; no code change. `KIT/budget.py:85-89` (`caps_by_pod_id`): "If exactly one of the two has no zone, or one is not a time, the comparison raises … Two caps that both have no zone compare as written, with no error here …: the guard then refuses only for a counted pod (hours_left() raises TypeError for a cap without a zone), not for a stopped one." `KIT/budget.py:127-130` (`hours_left`) says the same from its side. `KIT/README.md:131-132`: one sentence in brackets AFTER R-94's sentence, which stays word for word (F6.2) | new: `T:2696` `test_r91_f6_caps_without_a_zone_compare_and_the_guard_refuses_only_for_a_counted_pod`, 6 cases: `RUNNING` and `EXITED` × both caps without a zone in two folders (both orders) and one record alone. `caps_by_pod_id()` does not raise and keeps the later cap; `hours_left()` raises `TypeError`; for `RUNNING` the error leaves `budget.main()` (never 0, never 3), nothing is printed and no `budget-checks.jsonl` line is written; for `EXITED` the check answers 0, allowed, $0 committed. Control: with `+00:00` written into the same records the counted pod counts 10 h ($20) and the check answers 0 | `R94-m-vy4-a-cap-without-a-zone-is-read-as-utc` (budget.py, `hours_left`): an assert, `T:2729` (`10.0 == {'raised': 'TypeError'}`). It holds the money side of the sentence (a counted pod refuses). The other side (a stopped pod is allowed) has no mutant: F6.8 point 1 |
| VY-5 | nit | the round-5 documents test `T:2985`. (1) `T:3022-3034`: the "no digit but the date, the route's version and the status code" rule now also holds for the three docstring sentences on the two routes (`KIT/budget.py:18-21`, `KIT/host.py:47-49`, `KIT/account.py:8-10`), with the "no JSON form, no word in capitals but REST and GET" rule. (2) `T:3036`, `:3044`: no kit text file holds the words that R-94's point 7 removed (built from two parts, so the test file does not hold them). (3) `T:2994-2999`: the docstring says what the test does NOT hold (a figure outside these sentences and outside a field name's place; a pointer in other words) and that the merge grep holds those | the same test | (1) `R94-m-vy5-a-made-up-figure-in-budget-pys-sentence-on-the-two-routes` (budget.py's docstring; the verifier's `VY-m-d2`): an assert, `T:3032` (`('budget.py', ['12.34'])`). (2) the verifier's `VY-m-d3`, run from ITS spec file `S/vy-gated.json` with the kit's runner command: killed on an assert, `T:3044`. It is not in the kit's spec: its text would put the removed words into a kit file (F6.2) |
| VY-6 | nit | `KIT/tests/test_rules_78b.py:823-827` (test 10): 9.99e25 and 9.999999999999999e25 answer, as the balance (both signs) and as cap × price (through the cap and through the price); 1e26 is refused (the lines above) | test 10 | `R94-m-rules-launch-too-large-from-5e25-not-from-1e26` (rules spec; the verifier's `VY-m-r6`): an assert, `test_rules_78b.py:825` |
| VY-7 | nit | `KIT/budget.py`, docstrings only: `:1-4` the header ("for the 7-8B kit … the stage-1 kit's budget.py, which came from runkit/family-probe/budget.py ([D9] B-7), with the rule changes named below (R-91 …; R-93 …)"); `:32` `stage1_rules.PLANNING_PRICE_USD`; `:75-76` `kit_folders()` names the three patterns of `KITS_GLOB`; `:127-130` `hours_left()` says "a counted pod's" and lists the statuses | new: `T:3052` `test_r91_f6_budget_pys_docstrings_and_the_readme_say_what_this_kits_code_does`: the header's first sentence, no "Gate B kit", no "its rule unchanged"; no `gateb_rules` in the file and no such file in the kit; `KITS_GLOB`'s value (read with `ast`) and each pattern in `kit_folders()`'s docstring; `hours_left()`'s docstring; VY-4's two docstring sentences and the README sentence; the README names `test_r91_f6_*` | a sentence; no rule |

Notes on single fixes:

- **VY-1, the number (M).** `grep -rnIiE 'limit[^a-z0-9]{0,12}80\b'` over the kit: 0 lines (4 before). Every
  `spendLimit` value in the kit is 55, in those four lines. The balance (12.5) and the rate (1.79) of the fake reply
  were made up before; 1.79 is also the kit's own `RATE_USD`.
- **VY-2, why the round-5 test did not hold it (R).** `T:2516` (VX-2) has a stop that v2 ACCEPTS (200) and never
  confirms; the flush mutant that asks for an accepted action passes it. The new test's first pod gets 409 five
  times, so nothing was accepted.
- **VY-4, the three arrangements (M).** One record alone with a cap without a zone gives the same two outcomes as
  two such records (`RUNNING`: `TypeError` out of `main()`; `EXITED`: 0). So the sentence "only a counted pod
  refuses" is `hours_left()`'s rule for every cap without a zone; the two-folder case only fails to refuse EARLIER.
- **VY-5 (1), what the rule allows in the three sentences (R: `T:3030`).** "28 Nov 2026", "/v2/", "REST v2",
  "answered 200" and "R-91". Each sentence is cut by its first and last words, which must occur exactly once in
  the file (`T:3027`), and must be under 400 characters, so a sentence that grows a clause is still inside the cut.
- **README lines of this round (R).** `KIT/README.md:235-236` names the `test_r91_f6_*` tests ("fix rounds 2's to
  6's"); `:428` says "fix rounds 5's and 6's `R94-m-*`". `test_r91_f6_budget_pys_…` holds both.

## F6.2 R-93 and R-94: no conflict; findings with no change

No fix was left out. Checked against the two rulings:

- **VY-4 and R-94's point 6 (the README sentence is the lead's wording).** R-94's sentence stays word for word
  (`KIT/README.md:130-131`; the round-5 documents test still asserts it, `T:3003-3004`). The new sentence stands
  after it, in brackets: "(Fix round 6: two caps that BOTH have no zone compare as written; the guard then
  refuses only when that pod is counted, not when it is stopped.)". The verifier offered "leave it, or add"; I
  added, because without it the README says more than the code does. If the lead wants R-94's sentence alone, drop
  the bracket and the one assert at `T:3082-3084`.
- **VY-4 and R-94's point 3 (keep the refusal; no code change).** No code changed. The new test and
  `R94-m-vy4-…` hold what the code does today.
- **VY-5 (2) and the rule "no pointer in a kit file".** The verifier's `VY-m-d3` is not in the kit's spec, because
  its `replace` text is the removed words. It was run from the verifier's own file (F6.4).
- **VY-7 and R-93's "do not fix" list.** The four sentences are docstrings of `budget.py`; none is about the
  planning price's value, the in-pod timer, `launch.py` or `ssh_address()`. `PLANNING_PRICE_USD`, `RATE_USD` and
  `KIT/README.md:135` are unchanged (M: `F6/round6.diff`).

Unchanged, as R-93 and R-94 say (M: `git status` lists the same 14 paths; `git diff --quiet 5469c6a --
runkit/stage1-olmo scripts experiments`: exit 0): `host.create`'s env and start command, `ssh_address()`,
`launch.py`, `cents()`, `rules_78b.py` as a whole.

Two points of `rp-verify5.md` that are NOT findings, left as they are: `KIT/README.md:175` "and with `limit=1`"
(section 5's last paragraph: the lead's call whether that is a figure), and `KIT/RULES-78B.md:23` "103" mutants
(section 6: older than this change; the rules spec holds 257 now).

## F6.3 Suites (M)

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, from WS, `PY -B`,
`PYTHONDONTWRITEBYTECODE=1`.

| Suite | Before | After |
|---|---|---|
| `runkit/stage1-78b/tests` | 900 passed (round 5) | **908 passed** (62 s; `F6/suite-78b-final.out`) |
| `runkit/stage1-olmo/tests` | 762 | **762 passed** (39 s; `F6/suite-stage1-final.out`) |

The 8 new cases: 1 (VY-2), 6 (VY-4), 1 (VY-7's documents test). VY-1, VY-3, VY-5 and VY-6 are in existing tests.
Each new or changed test also passes alone (M: 7 single `-k` runs, each exit 0).

## F6.4 Mutants (M)

Runner: the kit's own (`tests/run_mutants_gated_78b.py`, `tests/run_mutants_78b.py`) through
`rp-fix4-scratch/run_ids.py` (unchanged): each shard under the sandbox, the baseline first with the same command. A
kill is exit 1 with a FAILED line and no ERROR line. The reports below ran on the final files (M: each report's
`spec_sha256` and its tree hashes of `budget.py`, `host.py`, `rules_78b.py`, `README.md` and the two test files equal
the final bytes). No
run was invalid; none timed out.

**New: 5 of 5 killed.**

| Id | Spec, file | First failing test (the runner's `-x` run) | How (M: `F6/teeth-*.json`) |
|---|---|---|---|
| `R94-m-vy2-orphans-line-flushed-only-when-its-stop-action-was-accepted` | gated, host.py | `test_r91_f6_the_line_of_a_stop_whose_action_v2_refused_…` | an assert, `T:2579` |
| `R94-m-vy3-price-guard-stop-recorded-only-for-a-numeric-price` | gated, host.py | `test_create_refuses_a_missing_non_finite_or_over_ten_dollar_price_…[olmo2-7b-None-False]` | an assert, `T:780` (`exists()`) |
| `R94-m-vy4-a-cap-without-a-zone-is-read-as-utc` | gated, budget.py | `test_r91_f6_caps_without_a_zone_…[RUNNING-both folders, later cap read first]` | an assert, `T:2729` |
| `R94-m-vy5-a-made-up-figure-in-budget-pys-sentence-on-the-two-routes` | gated, budget.py (docstring) | `test_r91_f5_the_kit_holds_no_figure_of_the_account_…` | an assert, `T:3032` |
| `R94-m-rules-launch-too-large-from-5e25-not-from-1e26` | rules, rules_78b.py | `test_10_zero_hold_guard` | an assert, `test_rules_78b.py:825` |

Each `killed_by` in the gated spec is the first failing test of a real run (`F6/first-run/g6a-killed-by.json`), and
the final run gave the same (`F6/gf6-killed-by.json`). M: `vy2`, `vy3`, `vy5` and the rules mutant have the same
`file`, `find` and `replace` as the verifier's `VY-m-h2`, `-h3`, `-d2` and `-r6`.

**The verifier's five mutants on the final bytes (M: `F6/teeth-vy-gated.json`, `F6/teeth-rules.json`; the kit
runner's command with `--tb=short`, baseline 432 and 72 passed):** `VY-m-h2`, `-h3`, `-d2`, `-d3` from
`S/vy-gated.json` and `-r6` (as the kit's rules mutant): 5 killed, each on an assert (`T:2579`, `T:780`, `T:3032`,
`T:3044`, `test_rules_78b.py:825`). Before this round: 4 survived and `-h3` was killed by `FileNotFoundError`.

**Earlier mutants run again: 31 of 31 killed.**

- **Find text in a changed line: none.** M (`rp-fix3-scratch/touched_mutants.py` over the four specs against
  `F6/before`; `F6/touched.txt`): no earlier mutant has its find text in a line this round changed (the only kit
  file with changed lines that a spec mutates is `budget.py`, and its changed lines are docstring lines).
- Gated, 26, because their tests changed or stand next to the new ones (`F6/ids-gated.txt`):
  - the fake GraphQL reply (VY-1): all 10 `account.py` mutants (`R91-m-account-*` ×3, `R91F1-m-rv2-*` ×5,
    `R93-m-vr9-account-query-drops-spend-limit`, `R93-m-vt8-…`);
  - the flush (VY-2): `R93-m-vm5-…`, `R94-m-vx2-…`, `R91F3-m-rx4-only-the-first-orphan-is-stopped`;
  - `price-guard-stop.json` (VY-3): the three `R93-m-vm4-*`;
  - the caps and `hours_left` (VY-4, VY-7): the two `R93-m-vm8-…`, `R94-m-vx3-…`, `R94-m-vx4-…`, the three
    `R91F2-m-rw2-*`, `R91F3-m-rx3-…`, `R91F3-m-rx1-caps-of-this-kit-only`, `R93-m-vt9-this-kits-folder-only-by-the-glob`.
- Rules, 5, because test 10 changed (`F6/ids-rules.txt`): `R94-m-rules-launch-invalid-operation-not-caught`,
  `T2-m-launch-no-finite`, `T2-m-hold-floor`, `R93-m-rules-finite-overflow-not-caught`,
  `R92-m-rules-price-not-above-zero-allowed`.

| Run (final bytes) | Command (from `B`) | Baseline | Result |
|---|---|---|---|
| gated, 30 ids, 6 shards | `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F6 gf6 gated 6 @F6/ids-gated.txt` | 6 × exit 0, 432 passed | 30 killed; 213 s; exit 0 |
| rules, 6 ids, 2 shards | `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F6 rf6 rules 2 @F6/ids-rules.txt` | 2 × exit 0, 72 passed | 6 killed; 3 s; exit 0 |

The same two commands ran once before the `killed_by` fields were set from a real run (`F6/first-run/`): 30 and 6
killed too.

**The find-text check (M: `rp-fix4-scratch/check_specs.py KIT`, exit 0):** every find text occurs exactly once in
its file, no id is twice, no mutant is a no-op: gated **304** (300 + 4), rules **257** (256 + 1), runner 151,
scorer 292. The 300 and 256 earlier entries are equal and in order (M: compared with `F6/before` as parsed); each
of the two specs' `note` got one round-6 sentence group at its end. Three gated mutants now share the flush line as
their find text (`R93-m-vm5-…`, `R94-m-vx2-…`, `R94-m-vy2-…`), each with another mutation.

**Not run in this round:** the other 274 gated and 251 rules mutants, and the runner and scorer specs (R-94: the
lead runs the whole specs after the merge). The lead's full-run commands are those of F4.4; the counts are now
gated 304 (shards of 14: 0 to 21) and rules 257.

## F6.5 Scanner and greps (M)

- **Scanner.** `PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` on a
  `cp -pR` copy of the kit (deleted after), under the sandbox: exit 0 for the markdown and the `--json` form
  (`F6/scanner-fix6.md`, `F6/scanner-fix6.json`). **REST v1 hits in live code without a marker: 0; with a marker,
  outside tests: 0.** Kept on purpose: the same 3 GraphQL sites, two at new line numbers (`account.py:43`,
  `budget.py:45`, `:165`). REST v1 hits in comments or documents without a marker: 12, in the same four files as in
  round 5. Field-name hits without a marker: 49 in the same 14 files (M: the same count from round 5's JSON). Three
  more MARKED field-name hits: 2 in the gated spec (`R94-m-vy3-…`'s two texts hold the record key of the price) and
  1 in `tests/test_gated_78b.py`.
- **The account's figures.** `grep -rnIE` over the kit's 64 files for the balance in its three forms, the spend
  rate and the billing mode's value: 0 account values (the 10 matching lines are the same other numbers as in
  round 5: `$19.41` in `RULES-78B.md:62`, `:127` and `tests/test_rules_78b.py:57`; seconds and milliseconds in
  `measured-basis-78b.json`, 7 lines). **The spend limit:** `grep -rnIiE 'limit[^a-z0-9]{0,12}80\b'`: 0 lines. That
  pattern is the one to add to the merge grep.
- **Pointers to the 24 Nov create.** `grep -rnIi` over the kit for the name parts of that create's folder and host,
  the other worktree's name parts, the trace's and the proof's file names and "side project" in three spellings:
  0 lines. The words R-94's point 7 removed: 0 lines (and the documents test now holds that). Every "24 Nov" in the
  kit (9 lines: `host.py:61`, `:390`; `README.md:187`, `:199`, `:207`; `T:984`, `T:2300`, `T:2991`, `T:3034`) is
  inside the phrase; the date in other forms: 0 lines.

## F6.6 Files changed in this round, with SHA-256 (M: after the last run)

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/README.md | 03983554b974394409e56a6d6f6765ac30a8979c980ed2b7c86585451cf6265b |
| runkit/stage1-78b/budget.py | 67e96944eb5f9d3c50dd79db23dccd5f16fcad31cc44e0b42fdcf09e25f92b62 |
| runkit/stage1-78b/tests/test_gated_78b.py | 5429c0154ac415f5df1a6c482f378ec1299f1d1ee9486a6a78830f73ceda1274 |
| runkit/stage1-78b/tests/test_rules_78b.py | ac662d2b19b519bfbae9e7eb0cccecdfae41f9b8bdd1fd4aa4d5072feff7bbfa |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | 3573fbc8c430ef3da0c07c835b4ed9b5494b21fb3961b718794d33ec8d7e3279 |
| runkit/stage1-78b/tests/mutation_spec_rules_78b.json | 3ca2834725cb819b84cc5b5859cc752362c3e9d1bb5f73c4e513a053a07d8912 |

Not changed in this round (M: equal to F5.6 and F4.6): `host.py` cccc32a2…, `rules_78b.py` a1add998…,
`RULES-78B.md` 0d8c54bb…, `account.py` d3d89c28…, `COPY-MANIFEST.json` c7a1f745…, `tests/test_pp10_guard.py`
9b9fab83…, `tests/test_stage1_runkit.py` 3b2f5d6c…, and the fixture.

`F6/sha-before.txt`, `F6/sha-after.txt` (taken before the final suites) and `F6/sha-final.txt` (after the last run)
hold the lists; after equals final. `F6/before/` holds the files as they were; `F6/round6.diff` is this round's
change to the four code, document and test files (194 changed lines: `tests/test_gated_78b.py` 163, `budget.py` 25
in docstrings only, `README.md` 9, `tests/test_rules_78b.py` 7). `git status` in WS: the same 13 modified files and
1 new file, HEAD 5469c6a, no commit; ignored: `tmp/` only; no `__pycache__` and no `.pytest_cache` under `runkit/`.

## F6.7 Commands run, with exit status

`PY`, `SB` as in the first brief. `date -u` ran in its own command before each time written here. No command was
moved to the background.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the two briefs (with R-93 and R-94), `rp-verify5.md`, the "Fix round 5" section, the verifier's probe test and mutant texts, round 4's and 5's scripts read; `git status`; 10 hashes | 0 | WS equals F5.6 |
| 2 | 13 files copied to `F6/before`; `shasum` to `F6/sha-before.txt`; the four specs' target files counted; greps for the lines to change | 0 | |
| 3 | `python3 -B F6/edit_6.py KIT` (21 replacements; each find text is checked for its count before anything is written) | 0 | `budget.py` 5, `README.md` 3, `test_rules_78b.py` 1, `test_gated_78b.py` 12 |
| 4 | `python3 -B F6/add_fix6_mutants.py KIT`; `python3 -B rp-fix4-scratch/check_specs.py KIT` | 0, 0 | gated 304, rules 257 |
| 5 | `python3 -B rp-fix3-scratch/touched_mutants.py KIT F6/before <spec>` × 4 | 0 × 4 | no earlier mutant in a changed line |
| 6 | `SB PY -B -m pytest … test_gated_78b.py test_rules_78b.py -k "r91 or test_10 or create_refuses"` | 0 | 255 passed |
| 7 | `SB PY -B -m pytest … runkit/stage1-78b/tests` (first) | 0 | 908 passed |
| 8 | first mutation runs: `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F6 r6a rules 2 @…`; `… g6a gated 6 @…` | 0, 0 | 6 + 30 killed (now in `F6/first-run/`) |
| 9 | `python3 -B F6/add_fix6_mutants.py KIT F6/first-run/g6a-killed-by.json` (one `killed_by` got its family id); `check_specs.py`; the earlier entries compared with `F6/before`; my four mutants' texts compared with the verifier's | 0 | earlier entries equal and in order |
| 10 | hashes to `F6/sha-after.txt`; **final** 7-8B suite; the stage-1 kit suite; `git diff --quiet 5469c6a -- runkit/stage1-olmo scripts experiments` | 0, 0, 0 | **908 passed**; **762 passed** |
| 11 | **final** `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F6 rf6 rules 2 @F6/ids-rules.txt`; `… gf6 gated 6 @F6/ids-gated.txt` | 0, 0 | **6 + 30 killed**; 8 baselines 0; 3 s and 213 s |
| 12 | `SB PY -B S/scripts/teeth_y.py gated B/ws-rp … S/vy-gated.json <4 ids>`; `… gated … KIT <2 ids>`; `… rules … KIT <1 id>` (three jobs of one foreground command; the scratch copies deleted) | 0 × 3 | F6.4's last column |
| 13 | the scanner on a copy, markdown and `--json` (the copy deleted); its counts against round 5's JSON | 0, 0 | F6.5 |
| 14 | the greps of F6.5 (the first pointer pattern was too wide: it also took the October scale probes' folder names in HEAD's files; run again with the create's own name parts) | 0 | F6.5 |
| 15 | final hashes; `F6/round6.diff`; an `ast` and comment-token comparison of `budget.py` against `F6/before`; a check of the 8 final mutation reports (spec and tree hashes); `git status`, `git rev-parse HEAD`; `find … __pycache__` | 0 | F6.6 |
| 16 | 7 single `-k` pytest runs of the new and changed tests; `shasum -c F6/sha-final.txt` | 0 × 7; 14 OK | each passes alone; no file changed after command 9 |

After command 9 no file of WS changed: commands 10 to 16 ran on the final bytes.

## F6.8 Open points and disagreements

No disagreement with R-93 or R-94, and none with a finding. Points for the lead:

1. **VY-4 holds what the code does, and one half of it is not the safe side.** Two caps without a zone for one pod
   id, and the pod stopped: the guard answers. R-94 point 3 calls the refusal "the safe side". The stricter rule
   (refuse in `caps_by_pod_id()` for any cap without a zone) is a code change that R-94 did not decide, so I did not
   make it; the new test's `EXITED` cases would then change (6 lines). No money effect either way (a stopped pod is
   not counted), and no record of today has a cap without a zone (the round-4 re-verifier's scan). That half has no
   mutant, on purpose: a mutant there would hold a behaviour nobody chose.
2. **The README bracket of VY-4** stands after the lead's sentence (F6.2). Drop it if R-94's sentence should stand
   alone.
3. **`R94-m-vy5-…`'s text holds "12.34 USD"**, a made-up amount in the gated spec (as the tests' fake balance 12.5
   is). The merge grep for the account's figures does not match it.
4. **What no test can hold (VY-1, VY-5):** that a number in a kit file is not a figure of the account, and that no
   kit file points to the 24 Nov create in other words. The documents test's docstring now says so; the merge grep
   is the check. Add the spend limit's pattern to it (F6.5).
5. **`README.md:175` "and with `limit=1`"** and **`RULES-78B.md:23` "103"**: not findings of `rp-verify5.md`; left
   (F6.2). Each is a one-line edit if the lead wants it.
6. **Still open from round 5 (F5.8):** VX-1 (the main checkout must get the bytes before the whole check run
   counts; here 30 of 304 gated and 6 of 257 rules mutants ran on the final bytes, and no runner or scorer mutant),
   the import inside `launch_allowed`, and what cannot be proved without a live pod (a real create, stop and SSH;
   `cost` in a live 201 reply of this kit; a real second page; the in-pod stop on a v2-created pod).

## F6.9 Short summary

| Id | State |
|---|---|
| VY-1 (minor) | fixed: the fake reply's spend limit is a made-up 55 in the four lines; the limit grep gives 0 lines |
| VY-2 | fixed: a new test with the `ERROR` pod first (five 409 replies); `R94-m-vy2-…` killed |
| VY-3 | fixed: the assert before the two other reads; `R94-m-vy3-…` killed on that assert |
| VY-4 | fixed: two docstrings and one README sentence say what holds for caps without a zone; a new test (6 cases); `R94-m-vy4-…` killed |
| VY-5 | fixed: the no-digit rule for the three docstring sentences; the removed words held out of every kit text file; the docstring says what is not held; `R94-m-vy5-…` and the verifier's `VY-m-d3` killed |
| VY-6 | fixed: test 10 has the edge just under 1e26; `R94-m-rules-launch-too-large-from-5e25-not-from-1e26` killed |
| VY-7 | fixed: four stale docstring sentences of `budget.py` reworded; a new documents test holds them |

**Suites (M):** 7-8B kit 908 passed (900 before); stage-1 kit 762 passed. Both under the network-deny sandbox.

**Mutants (M), all killed, none invalid, each baseline exit 0 with the same command:** new:
`R94-m-vy2-orphans-line-flushed-only-when-its-stop-action-was-accepted`,
`R94-m-vy3-price-guard-stop-recorded-only-for-a-numeric-price`, `R94-m-vy4-a-cap-without-a-zone-is-read-as-utc`,
`R94-m-vy5-a-made-up-figure-in-budget-pys-sentence-on-the-two-routes` (gated) and
`R94-m-rules-launch-too-large-from-5e25-not-from-1e26` (rules). Run again: 26 gated and 5 rules (F6.4). No earlier
mutant's find text lies in a changed line; none was re-targeted; every find text of the four specs occurs once.

**Changed files with SHA-256:** the table in F6.6 (6 files).
