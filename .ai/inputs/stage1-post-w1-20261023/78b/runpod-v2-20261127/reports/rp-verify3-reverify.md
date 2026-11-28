# rp-verify3-reverify: re-verification of fix round 4 (ruling R-93) on the R-91/R-92 change

Status: **DONE.** Started 2026-11-28 12:16 UTC, written 2026-11-28 13:15 UTC. One verifier, no sub-agent. Writes only
in this file and under `S` = `B/reports/rp-verify3-reverify-scratch`. No write in `B/ws-rp` or in the main checkout. No
network call, pod, spend, install, download, git state change, commit or message. No pod env and no token was printed
or saved. Every pytest, mutation, probe and scanner command ran under `sandbox-exec -p "$SB"` with `PY -B`, in the
foreground, each under 10 minutes (the longest: 6 min 29 s).

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `WS` = `B/ws-rp`, `MAIN` = the
main checkout, `C` = my `cp -pR` copy of WS without its `.git` file (deleted at the end, with the mutation copies).
Line numbers are those of WS's final files. Finding ids: VX-n.

## 0. Verdict

**VERIFIED_WITH_MINOR.** Round 4 fixed every finding that R-93 told the fixer to fix. I found no defect in the three
code changes, and no finding is major.

- **The 31 findings of the three reports (M, R):** 25 fixed (each rule with a test and a mutant that I ran again:
  killed); 6 not fixed by R-93's own decision, and nothing of them changed; 0 rejected by the fixer.
- **Suites (M, my copy, under the sandbox):** 7-8B kit **890 passed**; stage-1 kit **762 passed**. Also the two other
  suites that read the kit's rules: `scripts/scale78b/tests` 734 passed, 58 skipped; the engine family tests 95 passed.
- **The fixer's mutants, run again by me (M):** 30 gated (the 22 `R93-m-*` and the 8 earlier ones) and 10 rules:
  **40 killed, 0 survived, 0 invalid**; every baseline exit 0 with the same command.
- **My own mutants (M):** 18 (14 on the lines the fixer changed, 4 on rules the new tests say they hold):
  **16 killed, 2 survived, 0 invalid.** The 2 survivors survive the kit's whole tests folder too (890 passed). For
  both the code is right (my probe test passes on the kit's code and fails under the mutant): VX-2, VX-3.
- **One point is not about the code, and the lead must act on it (VX-1, minor):** the main checkout holds round 3's
  bytes, not round 4's, for the 11 files that round 4 changed (M, 13:04 UTC). The lead's full check run, which was
  running then, started at 09:48 UTC on round 3's bytes. So no whole-spec run exists on round 4's bytes.

8 findings: 1 minor (VX-1), 7 nit (VX-2 to VX-8). Section 5.

## 1. Each finding of the three reports: fixed, with a test and a killed mutant?

"Killed (M)" means: I ran the mutant with the kit's own runner in a prepared copy; the baseline ran first with the
same command and exited 0 (414 passed for the gated command, 72 for the rules file); the mutant gave exit 1 with a
FAILED line and no ERROR line. For each one I also read HOW it is killed (`S/out/teeth-*.json`: the failing line and
its first error line). `T` = `KIT/tests/test_gated_78b.py`.

| Finding | R-93 | State (R) | Test (M: passes; also alone) | Mutant(s), killed (M) |
|---|---|---|---|---|
| VM-1 = VR-10 | point 6 | fixed: `KIT/rules_78b.py:717-727`, `:976-983`; `KIT/RULES-78B.md:170-175` | `tests/test_rules_78b.py:785-803` | `R93-m-rules-finite-overflow-not-caught` (an assert: `'OverflowError' is False`) |
| VM-4 (a) | point 7 | fixed, no code change | `T:2401` (6 cases) | `R93-m-vm4-price-guard-exit-always-says-stop-confirmed` (assert); `…-stop-recorded-only-when-confirmed` (killed, but by `FileNotFoundError`: VX-5) |
| VM-4 (b) | point 7 | fixed, no code change | `T:2435` | `R93-m-vm4-an-accepted-stop-action-counts-as-confirmed` (assert) |
| VM-5 | point 8 | fixed: `KIT/host.py:345` | `T:2485` | `R93-m-vm5-orphans-jsonl-not-flushed-after-each-line` (assert). Gap: VX-2 |
| VM-7 = VR-5 | point 3 | fixed: `KIT/host.py:388-390`, `KIT/README.md:203-205`: VR-5's words | a sentence; no rule | none needed |
| VM-8 | point 9 | fixed: `KIT/budget.py:95-97` | `T:2514` | `R93-m-vm8-…read-last…`, `…read-first…` (asserts). Gaps: VX-3, VX-4 |
| VT-1 | point 10 | fixed, no code change | 6 forms in `LISTING_FAULTS` (`T:1228-1233`), 12 cases | `R93-m-vt1-a-page-without-pods-is-an-empty-page` |
| VT-2 | point 10 | fixed, no code change | `T:2364`, `T:2381` | `R93-m-vt2-pod-json-cap-is-the-create-time`, `…-extend-cap-writes-the-new-stop-under-another-key` |
| VT-3 | point 10 | fixed, no code change | `T:2596` (2 cases) | `R93-m-vt3-create-finds-its-pod-at-the-first-look-only` |
| VT-4 | point 10 | fixed, no code change | `T:2616` | `R93-m-vt4-…archived-before-the-listing`, `…-never-archived` |
| VT-5 | point 10 | fixed, no code change | `T:2655` | `R93-m-vt5-a-second-create-is-not-refused` |
| VT-6 | point 10 | fixed, no code change | `T:2675` | `R93-m-vt6-intent-cap-above-fifteen-hours-counts-fifteen` |
| VT-7 | point 10 | fixed, no code change | `T:2694` (6 cases) | `R93-m-vt7-check-ignores-its-price-argument` |
| VT-8 | point 10 | fixed, no code change | `T:2706` | `R93-m-vt8-account-shows-a-deleted-pod-as-running` |
| VT-9 | point 10 | fixed, no code change | `T:2723` | `R93-m-vt9-this-kits-folder-only-by-the-glob` |
| VT-10 | point 10 | fixed: `T:1308-1312` (the stopped pod first, a deleted pod between) | the same test | `R93-m-vt10-a-stopped-pod-ends-the-count` |
| VT-11 | point 10 | fixed: the one-line check is at `T:2308`; RX-3's block is its own test, `T:2341` | - | the five earlier mutants: killed; each spec `killed_by` equals my run's first failing test |
| VT-12 | point 10 | fixed: `_or_raised(call, errors)` at `T:1722`; RX-6's test calls through it | - | `R91F3-m-rx6-…`: killed at `T:2250` by `assert ({'raised': 'JSONDecodeError'} == (0, …))`: an assert now |
| VR-1 | point 1 | fixed: the six places (`KIT/README.md:160-165`; `KIT/host.py:47-49`; `KIT/budget.py:16-19`, `:43`, `:155`; `KIT/account.py:9-10`, `:42`); the three markers hold R-93's reason; no code path changed | `T:2751` (the documents test) | no rule. `R91-m-budget-balance-not-graphql` (the one earlier mutant in a changed line): killed |
| VR-4 | point 2 | reword only, as decided: `KIT/host.py:59-65`, `:195-198`; `KIT/README.md:184`, `:195-197`. `ssh_address()` is unchanged (M: diff) | 3 cases in `SSH_CASES` (`T:953-956`) | `R93-m-vr4-runtime-ports-read-only-while-running` (it holds today's behaviour) |
| VR-6 | point 4 | fixed: `KIT/RULES-78B.md:89-90`, the verifier's words | the documents test | no rule |
| VR-7 | point 4 | fixed: `KIT/COPY-MANIFEST.json:7` | the documents test | no rule |
| VR-8 | point 4 | fixed: `KIT/README.md:126-130`, `:231`, `:416`, `:419-422`; `KIT/host.py:77-78`. One new stale sentence: VX-6 | the documents test | no rule |
| VR-9 | point 5 | fixed, no code change | `T:2560` (the lock, under `tmp_path`); `T:1407-1408` (the query) | `R93-m-vr9-budget-lock-is-shared-not-exclusive`, `…-takes-no-lock`, `…-account-query-drops-spend-limit` |

More checks on single fixes (M unless tagged):

- **The lead's values in the README** (`KIT/README.md:162-164`) equal `B/lead/live-billing-v2.out` (VX-7 is about
  their place, not their value).
- **VR-7's note is right now:** of the manifest's 36 files, 28 differ from their source hash; the ones in no
  `adapted_by_*` list are exactly `account.py`, `budget.py`, `judge_units_stage1.py` and `seal.py`; no listed file
  is byte-identical. No file of my copy (without `tmp/`) holds the old or the new SHA-256 of any of the 11 changed
  files. The hashes of the HEAD versions occur only in run reports under `.ai/` and
  `research/experiments/2026-10-24-stage1-runkit/`, in the manifest and in `STAGE1_PINS` (the stage-1 kit's own
  `budget.py`). `scripts/stage1/settings/commitments.json` does not name the 7-8B kit.
- **The two specs against round 3's** (`B/lead/round3-snapshot`): gated 275 + 22, rules 254 + 1; no entry removed,
  the order kept; the only changed earlier entries are the five `killed_by` fields (and each file's top `note`).
  Every find text of the four specs occurs exactly once; no id is twice (297, 255, 151, 292).
- **Earlier mutants in a changed line:** my own check with `difflib` over the nine changed files finds one,
  `R91-m-budget-balance-not-graphql` (`KIT/budget.py:43`), as the fixer said. It is killed.
- **Each new test alone:** the 27 new test cases of section 4d (the `test_r91_f4_*` tests and RX-3's own test), each
  as its own pytest run: 27 × exit 0. No new test needs another test to run first.
- **No duplicate test name and no duplicate key in a dict display** in the two changed test files (`ast`), so no
  case of `LISTING_FAULTS` or `SSH_CASES` is silently replaced. 100 and 72 test functions.
- **Scanner:** `rp_api_inventory.py runkit/stage1-78b --scope rest --json` on my copy: exit 0; REST v1 hits in
  live code without a marker 0; with a marker outside tests 0; kept on purpose 3 (`account.py:43`, `budget.py:43`,
  `:156`); v1 hits in prose without a marker 12; field-name lines without a marker 13, the fixer's list.
- **VR-4's words (I):** "a stopped pod's record can keep its last address" is an inference. The 24 Nov trace showed
  the port item with its public port; the regress verifier could not see whether the item's `ip` was still set.
  The sentence says "can", so I do not make it a finding.

## 2. Not fixed, and rejections

The fixer rejected nothing. Six findings got no change because R-93 says so ("Do not fix in this round"). For each
the decision is the lead's, with a stated reason, and I measured that nothing changed.

| Finding | R-93's reason | Nothing changed (M) |
|---|---|---|
| VM-3, VR-2 (the planning price) | money rules the user set; put to the user | `git -C WS diff 5469c6a -- KIT/rules_78b.py` holds `finite()` and `price_allowed()` only; `KIT/README.md:132` is the same sentence |
| VM-6, VR-3 (the in-pod timer's routes) | R-91 point 3 holds for this round; next round | `host.create`'s env and start command lines are not in the diff against round 3; `git status` in WS lists no file of `experiments/durability/` |
| VR-11 (`launch.py`'s log line) | outside the owned set | `launch.py` is not in `git status` |
| VM-2 (a price under about $0.00034/h) | no real reply has that form | the three price rules are unchanged for a positive number (the diff) |

`git -C WS status`: the same 13 modified files and 1 new file; HEAD 5469c6a; `runkit/stage1-olmo/` has no diff. The
11 files of round 4 are all in the owned sets that the three briefs and R-93 give.

## 3. The lines the fixer changed: probes and my own mutants

Round 4 changed behaviour in three places (M: my own diff of the four code files against `B/lead/round3-snapshot`;
every other code line that differs is a comment or a docstring):
`rules_78b.finite()` (`KIT/rules_78b.py:721-726`), `host.orphan()`'s flush (`KIT/host.py:345`) and
`budget.caps_by_pod_id()`'s later cap (`KIT/budget.py:95-97`).

**My 18 mutants** (`S/vx-gated.json`, `S/vx-rules.json`, `S/vx-rules2.json`; `S/scripts/make_x_mutants.py` checks that
each find text occurs once, each mutated file compiles and none equals a mutant of the four kit specs). Runner: the
kit's own (`S/scripts/run_x.py` replaces the module constant `SPEC` only, and `TESTS` for the whole-folder runs).

| Mutant (`VX-m-…`) | Line | What it does | Verdict (M) |
|---|---|---|---|
| `h1-flush-before-the-write` | host.py:343-345 | the flush comes before the line is written | killed |
| `h2-flush-only-a-confirmed-stops-line` | host.py:345 | only the line of a confirmed stop is flushed | **survived** (414; whole folder 890): VX-2 |
| `h3-flush-only-the-first-line` | host.py:345 | only the first pod's line is flushed | killed |
| `h4-flush-only-an-unconfirmed-stops-line` | host.py:345 | only the line of a stop that is not confirmed is flushed | killed |
| `b1-the-earliest-cap-is-kept` | budget.py:96 | `>` to `<` | killed |
| `b2-caps-compared-as-text` | budget.py:96 | the two caps are compared as text | **survived** (414; whole folder 890): VX-3 |
| `b3-the-recorded-cap-is-compared-not-the-override` | budget.py:96 | the comparison reads `pod.json`'s own cap | killed |
| `b4-the-recorded-cap-is-stored-not-the-override` | budget.py:97 | the stored cap is `pod.json`'s own | killed |
| `r1-too-large-integer-is-plus-infinity` | rules_78b.py:724 | `finite()` answers +inf for it | killed |
| `r2-too-large-integer-is-zero` | rules_78b.py:724 | `finite()` answers 0.0 for it | killed |
| `r3-only-a-negative-too-large-integer-is-refused` | rules_78b.py:724 | a positive one raises `OverflowError` again | killed |
| `r4-a-boolean-is-a-finite-number` | rules_78b.py:722 | the rewritten line without its bool check | killed |
| `r5-nan-and-infinity-are-finite` | rules_78b.py:722 | the rewritten line without `math.isfinite` | killed |
| `r6-a-bad-value-is-not-refused` | rules_78b.py:725 | `if bad:` to `if False:` | killed |
| `y1-price-guard-exit-says-confirmed-when-the-action-was-accepted` | host.py:448 | the text reads the action's status, not `confirmed` | killed |
| `y3-two-looks-after-a-failed-create` | host.py:433 | two looks, not three | killed |
| `y4-earlier-attempt-archived-when-an-untracked-pod-is-found` | host.py:378 | the archive also runs when a pod is found | killed |
| `y5-a-page-without-a-pods-key-is-an-empty-page` | host.py:245 | `body.get("pods", [])` | killed |

Baselines: 3 × 414 passed (gated), 2 × 72 passed (rules), 2 × 890 passed (whole folder); each exit 0.

**The probe for the two survivors** (`S/probe/test_vx_probe.py`, run by `S/scripts/probe_x.py` in a prepared copy; M,
`S/out/probe-x.json`): 2 tests, written with the kit's own fixtures and fake. On the kit's code: 2 passed. Under
`h2`: its test fails (`[[], []] == [[], [('pod-a', False)]]`). Under `b2`: its test fails. So neither survivor is an
equivalent mutant, the kit's code is right, and each test is the fix I propose.

**The later-cap rule before and after** (`S/scripts/probe_caps.py`: `budget.py` of round 3 and of round 4, each loaded
from its own synthetic set of kit folders, `list_pods` and `call` replaced; M, `S/out/probe-caps.json`):

| Two records of one pod id | Round 3 | Round 4 |
|---|---|---|
| two caps with a zone, the later in the folder that sorts first | the cap read last (a 9 h cap counted as 2 h) | the later cap |
| the `Z` form and the `+00:00` form | the cap read last | the later cap |
| another UTC offset (the later text is the earlier time) | the cap read last | the later time |
| one cap without a zone | the cap read last; no error | `TypeError` in `caps_by_pod_id()`, for a pod that is EXITED too: VX-4 |
| one cap that is not a time | the cap read last; no error | `ValueError`, for a pod that is EXITED too: VX-4 |
| (one record only, a cap without a zone) | `TypeError` for a counted pod only | the same |

**The real records** (`S/scripts/scan_real_caps.py`, read only, counts only; it reads `id` and `cap_stop_utc` of
`pod.json` and whether `cap-override.json` exists, in the kit folders of `MAIN/tmp` that `KITS_GLOB` matches; it skips
`stage1-olmo*` and the two folders whose name holds "heldout"; M): 39 kit folders, 64 `pod.json`, 43 with an
override. Pod ids in more than one kit folder: **0**. Caps without a zone: 0. Caps that are not ISO: 0. So the new
comparison does not run on today's records, and VX-4's case is not reachable today.

**`finite()` and its callers** (M, inline probe): `price_allowed` gives False for 10**400, -10**400, 10**308,
10**309, NaN, inf, True, None, text and 0, and never raises on these; `finite`, `launch_allowed` (each of its three
arguments) and `free_space_ok` refuse 10**400 and -10**400. One older fault next to this fix is left: VX-8.

**Other suites that read the kit's rules** (`rules_78b.py` changed; M, my copy, under the sandbox):
`scripts/scale78b/tests`: 734 passed, 58 skipped, exit 0 (the lead's run in MAIN on round 3's bytes: 790 passed,
2 skipped; the 56 more skips in my copy name data that only MAIN's `tmp/kt-prepared/` holds, or "not a git
checkout"). `experiments/safety_selection/tests/test_ss_family_codec.py` and `test_ss_family_recipes.py`: 95 passed.

**No stray file:** after all runs the file list of my copy equals WS's (11,824 files), no `__pycache__`, and one hash
over the 100 files of both kits equals WS's (1684a77d…).

## 4. Suites and the fixer's mutants

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, from my copy, `PY -B`:

| Suite | Result (M) | Seconds |
|---|---|---|
| `runkit/stage1-78b/tests` | **890 passed**, exit 0 | 116 |
| `runkit/stage1-olmo/tests` | **762 passed**, exit 0 | 74 |

The fixer's mutants, run again with the kit's own runners (`S/out/mut-f-0.json` to `-5.json`, `mut-fr-0.json`):

- Gated: 22 `R93-m-*` and the 8 earlier ones: **30 killed**, 0 survived, 0 invalid; 6 baselines exit 0, 414 passed
  each. The reports' `spec_sha256` is the final spec's (cc7bc2a8…).
- Rules: `R93-m-rules-finite-overflow-not-caught`, `R92-m-rules-price-not-above-zero-allowed` and the 8 earlier
  ones: **10 killed**; baseline exit 0, 72 passed.
- Each `killed_by` of the 22 new entries and of VT-11's five equals the first failing test of my run.
- The SHA-256 of the 11 changed files in WS equal the fixer's table F4.6 (before and after my runs).

## 5. Findings

| ID | Severity | Where | What | Evidence | Fix |
|---|---|---|---|---|---|
| VX-1 | minor (not a defect of the code; the lead's step) | `B/lead/checks-merge/summary.txt:1`; MAIN `runkit/stage1-78b/` (11 files) | My task text says that the same bytes are merged into the main checkout, where the lead's full check run is running. That is not so for round 4. The 11 files that round 4 changed are round 3's bytes in MAIN. The check run started at 09:48 UTC, before round 4 (11:28 to 12:12 UTC). So its results are for round 3: suite 848, rules spec 254, runner 151, scorer 292, and the gated spec (275) still running. On round 4's bytes only 30 of 297 gated and 10 of 255 rules mutants have run (by the fixer and again by me), no runner or scorer mutant has run against the new `rules_78b.py` (5 and 41 mutants of those specs are in that file), and 56 tests of `scripts/scale78b/tests` cannot run outside MAIN. | M (13:04 UTC, read only): for the 11 files the SHA-256 in MAIN equals `B/lead/round3-snapshot` and differs from WS (`host.py` 29bf1fe8… against 6b73f3f3…; `rules_78b.py` 6ab50f5a… against 1ac58e7a…); the other 3 changed files are equal. M: `summary.txt` line 1 "start 09:48:04 456e991 (+ the R-91/R-92 working-tree copies)"; the three finished reports' `tree` holds `rules_78b.py` 6ab50f5a… and `host.py` 29bf1fe8…; the process list showed `run_mutants_gated_78b.py MAIN … ALL`. | After the running check ends: copy WS's 11 files into MAIN (hashes in F4.6), then run `checks.sh` again. At least: the four suites, and the rules, runner, scorer and gated specs. Do not record the 09:48 run as the check of round 4. |
| VX-2 | nit | `KIT/tests/test_gated_78b.py:2485-2511` (code: `KIT/host.py:345`) | VM-5's test holds the flush only for stops that ARE confirmed: its three pods all read EXITED. A change that flushes only a confirmed stop's line passes all 890 tests. The docstring's own reason is the other case: a stop that v2 does not confirm is the slow one (up to 255 s), and its line (`confirmed` false) is the one the operator needs. R-93 point 8 asked for the test as it is; this is one case more. | M: `VX-m-h2` survived the gated command (414) and the whole folder (890). M: my probe test passes on the kit's code and fails under the mutant. | In that test make the first pod's stop not confirmed (the `at_action` hook can set `after_stop`), and assert that its line with `confirmed` false is in the file when the second action arrives. Or take `test_vx_h2_…` from `S/probe/test_vx_probe.py`. Mutant: `VX-m-h2` (`S/vx-gated.json`). |
| VX-3 | nit | `KIT/tests/test_gated_78b.py:2514-2557` (code: `KIT/budget.py:96`) | VM-8's test does not hold that the two caps are compared as TIMES. All its caps have the form `+00:00` (the one `Z` override is rewritten before the comparison), so a comparison of the two texts passes all 890 tests. For the caps that the kits write, text order and time order agree; they differ for a cap with another UTC offset. | M: `VX-m-b2` survived 414 and 890. M: my probe test (one pod id with `…T09:00:00+00:00` and `…T10:30:00+05:00`, in both folder orders) passes on the kit's code and fails under the mutant. | One more pod in the test with a cap of another offset, or `test_vx_b2_…`; mutant `VX-m-b2`. Or leave it and say in the spec's note that the comparison's kind is not held. |
| VX-4 | nit (the fixer said it: F4.1's note and open point 3; no test and no document sentence) | `KIT/budget.py:95-97` | The new comparison adds one refusal. When one pod id is recorded in two kit folders and one of the two caps has no time zone or is not a time, `caps_by_pod_id()` raises (`TypeError`, `ValueError`). `budget.py` then ends with a traceback and exit 1, which every caller takes as a refusal: for every launch and every extend-cap, also when that pod is EXITED. Before round 4 such records of a stopped pod did nothing. It is the safe side, and it is not reachable with today's records. | M: `S/out/probe-caps.json` (rows 2 and 3 of the table in section 3). M: `S/scripts/scan_real_caps.py`: 64 real `pod.json` in 39 kit folders, 0 ids in two folders, 0 caps without a zone, 0 not ISO. | The lead decides: keep the refusal and hold it (one test; one sentence in `caps_by_pod_id()`'s docstring that says a cap that cannot be compared refuses), or catch the two errors and keep the cap that can be read. |
| VX-5 | nit | `KIT/tests/test_gated_78b.py:2420` | `R93-m-vm4-price-guard-stop-recorded-only-when-confirmed` is killed because `read_text()` raises `FileNotFoundError` through the test body, not because an assert fails. It is a FAILED test without an ERROR line, so the runner's rule counts it. It is VT-12's kind, which this round corrected for `rx6`. The other 29 gated kills and the 2 rules kills that I read fail on an assert or on `pytest.raises`. | M: `S/out/teeth-0.json`: `where` `…:2420`, `E   FileNotFoundError: [Errno 2] No such file or directory`. | `assert (folder / "price-guard-stop.json").exists()` on the line before the read. |
| VX-6 | nit | `KIT/README.md:126-130` | The new heading and its three lines say that two money rules changed (R-91 and R-92) and "Everything else in this section is the stage-1 kit's". This same round changed a third rule of the budget: one pod id recorded in two kit folders counts to the LATER cap (R-93, VM-8); the stage-1 kit's `budget.py` takes the folder read last. The README does not name that rule in any place; only `budget.py`'s docstring does. The documents test holds that the old heading is gone, not what the new one says. | M: `grep -n "VM-8\|two kit folders\|later cap\|LATEST" README.md RULES-78B.md`: no line. R: `KIT/budget.py:80-82`, `:95-97`; `runkit/stage1-olmo/budget.py` (unchanged). | "…; three changed by R-91, R-92 and R-93", and one clause: "R-93: a pod id recorded in two kit folders counts to the later of its caps". |
| VX-7 | nit (the lead's decision; the fixer's open point 1) | `KIT/README.md:162-164` | The README now holds figures of the account of 28 Nov: the balance (twice), the billing mode, the spend rate and the spend limit. The repository is public. R-93 point 1 says "(the values above)", which can be read as a pointer to the brief, not as text for the file. No test holds the figures: the documents test holds the two route names only (`T:2765`). | R: the three lines. M: they equal `B/lead/live-billing-v2.out`. M: `grep` finds these figures in no other file of the kit. | Keep the two route names, the 200 and the date; drop the figures (they stay in `B/lead/live-billing-v2.out` and the lead's records). |
| VX-8 | nit (older than round 4; not a changed line; next to VM-1's fix) | `KIT/rules_78b.py:966-973` (`cents()`, `:421-423`); `KIT/tests/test_rules_78b.py:806-808` | `launch_allowed` still raises `decimal.InvalidOperation` for a FINITE number of 1e26 or more as the balance, the cap or the price. Its docstring says "never a decimal or type error", and so does test 10b's. VM-1 quoted that docstring; round 4 closed it for an integer too large for a float (now `Refused`) and not for a large number that a float can hold (10**308, 1e30). No kit code calls `launch_allowed` (M: grep; only tests do), so nothing fails at run time. | M: `launch_allowed(1e26, 1)`, `launch_allowed(100.0, 1e26)`, `launch_allowed(10**308, 1)` → `InvalidOperation`; 1e25 and below answer. The same on round 3's file. | In `launch_allowed` (or `cents()`), catch `decimal.InvalidOperation` and raise `Refused`; add 1e26 and 10**308 to test 10's new lines. Or correct the two docstrings. |

## 6. Commands run, with exit status

`PY`, `SB` as in the first brief. `date -u` ran in its own command before each time written here.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the two briefs (with R-93's section), the three verifier reports, the fixer's "Fix round 4" read; `git -C WS rev-parse HEAD`, `status --short`, `diff --stat`; 14 hashes | 0 | HEAD 5469c6a; 13 modified, 1 new; equal to F4.6 |
| 2 | `cp -pR WS S/C`; `rm S/C/.git`; my own `diff -u` of the 9 changed text files against `B/lead/round3-snapshot` (`S/out/*.diff`) | 0 (`diff` 1: the files differ) | 1,035 diff lines read |
| 3 | `SB PY -B -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short runkit/stage1-78b/tests` (in C) | 0 | 890 passed, 116 s |
| 4 | the same on `runkit/stage1-olmo/tests` | 0 | 762 passed, 74 s |
| 5 | an inline check of the four specs (find texts once, ids once) and a list of the `R93-m-*` entries | 0 | 297, 255, 151, 292 |
| 6 | `SB PY -B scripts/run_x.py gated C … KIT <5 ids>` × 3, one after the other | 0 ×3 | 15 killed; baselines 0 |
| 7 | the same × 3 at the same time, and `run_x.py rules C … KIT <10 ids>` | 0 ×4 | 15 + 10 killed; baselines 0; 4 min 20 s |
| 8 | `python3 scripts/make_x_mutants.py` | 0 | 12 + 3 mutants, 0 problems |
| 9 | `SB PY -B scripts/run_x.py gated C … vx-gated.json <4 ids>` × 3 at the same time, and `run_x.py rules C … vx-rules.json ALL` | 1, 1, 0, 0 (the runner's 1: a survivor is in the shard) | 13 killed, 2 survived, 0 invalid; baselines 0 |
| 10 | `SB PY -B scripts/run_x.py kit C … vx-gated.json <one id>` × 2 at the same time (the whole tests folder), and 27 single-test pytest runs | 1, 1; 27 × 0 | 2 survived (baselines 890 passed); each new test passes alone; 5 min 18 s |
| 11 | `python3 -I scripts/scan_real_caps.py MAIN/tmp` (read only; counts only) | 0 | section 3 |
| 12 | `SB PY -B -I scripts/probe_caps.py …` | 0 | section 3 |
| 13 | inline probes: `finite()` and its callers on 14 values; the threshold of `InvalidOperation`; the same on round 3's `rules_78b.py` | 0 | section 3, VX-8 |
| 14 | inline checks: duplicate test names and dict keys (`ast`); the manifest's 36 hashes against the lists; `B/lead/live-billing-v2.out` read | 0 | section 1 |
| 15 | `SB PY -B -I …/rp_api_inventory.py runkit/stage1-78b --scope rest --json` (in C) | 0 | section 1 |
| 16 | `grep -rIlF` over C without `tmp/` for the first 16 hex digits of 22 new and old hashes, then of the 13 HEAD hashes | 0 | section 1 |
| 17 | `SB PY -B scripts/teeth_x.py gated C … KIT <5 ids>` × 6 at the same time, and `… rules … <2 ids>` (the runner's command with `--tb=short`) | 0 ×7 | how each of 32 mutants is killed; 6 min 29 s |
| 18 | `SB PY -B scripts/probe_x.py C … probe/test_vx_probe.py … <2 ids>` | 0 | 2 passed; each mutant fails its own test |
| 19 | `SB PY -B scripts/run_x.py rules C … vx-rules2.json ALL` | 0 | 3 killed; baseline 0 |
| 20 | inline: the two specs against round 3's; earlier mutants in changed lines (`difflib`) | 0 | section 1 |
| 21 | file lists of WS and C compared; `cmp` of the 14 changed files, WS against MAIN (read only); `shasum` of the 11 files in MAIN, round 3's snapshot and WS; `B/lead/checks-merge/summary.txt`, `checks.sh` and three report headers read; `ps` for the check run | 0 | VX-1 |
| 22 | `SB PY -B -m pytest … scripts/scale78b/tests` and the two engine family test files (in C); the first again with `-rs` | 0 ×3 | 734 passed, 58 skipped (twice); 95 passed |
| 23 | WS checked again (`git status`: 14 lines; HEAD; one hash over both kits equal to C's; no `__pycache__`; the 11 hashes); `S/C` and `S/mut` deleted | 0 | `S` keeps `scripts/`, `probe/`, `ids/`, `out/` and the three spec files (2.6 MB) |

Mutation rule used: a kill is pytest exit 1 with a FAILED line and no ERROR line; exit 0 is survived; anything else
is invalid. No run was invalid and none timed out. Tool calls that I sent together ran one after the other; where
the table says "at the same time" the shards ran as jobs of one foreground command that waited for all of them.

## 7. Not done, and limits

- The whole specs on round 4's bytes: not run by me (R-93: the lead's run after the merge; VX-1). I ran 30 of 297
  gated and 10 of 255 rules mutants of the kit, and none of the runner and scorer specs.
- 56 tests of `scripts/scale78b/tests` skip in my copy (data that only MAIN holds).
- `scan_real_caps.py` did not read `stage1-olmo*` (the first brief forbids `tmp/stage1-olmo/`) and the two folders
  whose name holds "heldout": 3 of 42 kit folders.
- My mutants are single changes of right code. The two survivors show what the tests would let pass; they do not
  show a defect.
- Nothing here was checked against the live API. Not provable here, as before: a real create, stop and SSH; `cost`
  in a live 201 reply of this kit; a real second page; the in-pod stop on a v2-created pod.
