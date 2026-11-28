# rp-verify6: re-verification of fix round 6 (VY-1 to VY-7) on the R-91/R-92/R-93/R-94 change

Status: **DONE.** Started 2026-11-28 15:03 UTC, written 2026-11-28 15:40 UTC. One verifier, no sub-agent. Writes only
in this file and under `S` = `B/reports/rp-verify6-scratch`. No write in `B/ws-rp` or in the main checkout (the main
checkout was read for `PY`, for the kit folder's file list and, by the kit's own tests, for the 17 measured kits). No
network call, pod, spend, install, download, git state change, commit, message, subagent or session. No pod env and no
token was printed or saved. Every pytest, mutation, probe and scanner command ran under `sandbox-exec -p "$SB"` with
`PY -B` and `PYTHONDONTWRITEBYTECODE=1`, in the foreground, each under 10 minutes (the longest: 4 min 8 s).

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `WS` = `B/ws-rp`, `C` = my
`cp -pR` copy of WS without its `.git` file (deleted at the end, with the mutation copies), `T` =
`KIT/tests/test_gated_78b.py`, `F5`, `F6` = `B/reports/rp-fix5-scratch`, `rp-fix6-scratch`. Line numbers are those of
WS's final files. Finding ids: VZ-n.

## 0. Verdict

**VERIFIED_WITH_MINOR.** Round 6 fixed VY-1 to VY-7 as the round-5 re-verifier wrote them, and every point of R-94
still stands. Round 6 changed no code line (M). I found no defect in code and no finding above a nit.

- **VY-1 to VY-7 (M, R):** all seven fixed. Each rule has a test, and each new `R94-m-` mutant is killed on an assert.
- **VX-2 to VX-8 and R-94's point 7 (M, R):** still done as decided after round 6. All 9 `R94-m-` mutants of the two
  specs are killed on an assert or on `pytest.raises`; none by an exception through a test body.
- **Files (M):** 9 files differ from F4.6, all in the nine that "Fix round 5" names (F5.6). `host.py` and
  `budget.py` differ from round 4 in docstrings only; `rules_78b.py` differs in `launch_allowed` only.
- **Suites (M, my copy, under the sandbox):** 7-8B kit **908 passed**; stage-1 kit **762 passed**.
- **The four specs (M):** every find text occurs exactly once; no id twice; no no-op (304, 257, 151, 292).
- **Kit mutants run again by me (M):** the whole rules spec, **257 of 257 killed**; 67 gated (all 52 of `budget.py`,
  all 10 of `account.py`, 5 of `host.py`): **67 killed**; 0 invalid; every baseline exit 0 with the same command.
- **My own mutants (M):** 13 (none equal to a kit-spec mutant or to an earlier re-verifier's): **12 killed, each on
  an assert; 1 survived**, also against the kit's whole tests folder (908 passed). The kit's code is right for it
  (my probe test passes on the kit and fails under the mutant): VZ-1.
- **Account figures and pointers to the 24 Nov create (M):** none in any of the kit's 64 files.

5 findings, all nits: VZ-1 (one more case the flush tests do not hold), VZ-2 to VZ-5 (four sentences). None needs a
code change. Section 7.

## 1. VX-2 to VX-8, R-94's point 7 and VY-1 to VY-7

"Killed (M)" means: the kit's own runner in a prepared copy (`S/scripts/run_z.py` replaces the module constant `SPEC`
only when the spec is mine); the baseline first with the same command, exit 0 (432 passed for the gated command, 72
for the rules file); the mutant exit 1 with a FAILED line and no ERROR line. For each one I also read HOW it is
killed (`S/scripts/teeth_z.py`: the runner's command plus `--tb=short`; `S/out/teeth-kit-*.json`).

### R-94's points after round 6

| Item | R-94 | Still done as decided? (R, M) | Test | `R94-m-` mutant, and how it is killed (M) |
|---|---|---|---|---|
| VX-2 | point 1 | yes | `T:2519` | `R94-m-vx2-…-only-when-its-stop-is-confirmed`: an assert, `T:2544` (`[[], [], …] == [[], [('pod-a', False)], …]`) |
| VX-3 | point 2 | yes | `T:2592` (VM-8's test, two pods with a +05:00 cap) | `R94-m-vx3-two-caps-of-one-pod-id-compared-as-text`: an assert, `T:2641` (the caps' dict) |
| VX-4 | point 3 | yes: the refusal is kept, no code change; docstring `KIT/budget.py:85-87`; README clause `KIT/README.md:130-131` | `T:2654` (8 cases) | `R94-m-vx4-a-cap-that-cannot-be-compared-is-skipped`: `pytest.raises`, `T:2677` (`DID NOT RAISE <class 'TypeError'>`) |
| VX-5 | point 4 | yes: `T:2424` | the same test (6 cases) | the earlier `R93-m-vm4-price-guard-stop-recorded-only-when-confirmed`: an assert, `T:2424` (`assert False` + `where False = exists()`) |
| VX-8 | point 5 | yes: `KIT/rules_78b.py:973-978`; no other code line of the file differs from round 4 (M: syntax tree) | `KIT/tests/test_rules_78b.py:804-829` | `R94-m-rules-launch-invalid-operation-not-caught`: an assert, `:818` (`'InvalidOperation' == 'Refused: …'`) |
| VX-6 | point 6 | yes: heading `KIT/README.md:126`; R-94's sentence word for word at `:130-131` | `T:2985` | a sentence; no rule |
| VX-7 | point 6 | yes, and now for the whole kit (VY-1 closed): no figure of the account in any kit file (section 5); `budget.py` does not name the README | `T:2985` | `R94-m-vy5-…` holds the no-digit rule for `budget.py`'s sentence (below) |
| point 7 | point 7 | yes: the phrase at `KIT/README.md:187`, `:199`, `:207`, `KIT/host.py:61-62`, `:390`, `T:983-984`, `T:2300`; no other wording for that create (section 5) | `T:2985` (`T:3034-3048`) | a sentence; no rule. The removed words are now held out of every kit text file (`T:3036`, `:3044`) |

### The round-5 re-verifier's findings

| Id | Fixed? (R, M) | Test (M: passes; also alone) | Mutant, and how it is killed (M) |
|---|---|---|---|
| VY-1 (minor) | yes: `T:1401`, `:1416`, `:1632`, `:1671` hold 55, a made-up number; `grep -rnIiE 'limit[^a-z0-9]{0,12}80\b'` over the kit: 0 lines; every `spendLimit` value in the kit is 55 (4 lines). `KIT/README.md:167` "(R-94: no kit file holds a figure of the account)" is now true for the four figures R-94 names | the two account tests (1 + 19 cases) | no rule. All 10 `account.py` mutants: killed (M) |
| VY-2 | yes; no code change | `T:2556`: the `ERROR` pod listed first, five 409 replies, sleeps `[5, 10, 20, 40, 60] + [10] * 12`; its whole line (409, 5 attempts, `ERROR`, `confirmed` false) is in the file when the next pod's action arrives | `R94-m-vy2-…-only-when-its-stop-action-was-accepted`: an assert, `T:2579` (the file is `''` then). One more case of the same kind is still not held: VZ-1 |
| VY-3 | yes: `T:780`, `T:2330`. M (`grep`): the three reads of `price-guard-stop.json` in the tests (`T:781`, `:2331`, `:2425`) each have the `exists()` assert on the line before | 30 + 5 cases | `R94-m-vy3-price-guard-stop-recorded-only-for-a-numeric-price`: an assert, `T:780` (`assert False` + `where False = exists()`); no `FileNotFoundError` |
| VY-4 | yes: `KIT/budget.py:85-89`, `:127-130`; `KIT/README.md:131-132` (a sentence in brackets after R-94's own, which stays word for word) | `T:2696` (6 cases) | `R94-m-vy4-a-cap-without-a-zone-is-read-as-utc`: an assert, `T:2729` (`10.0 == {'raised': 'TypeError'}`). The sentence has one corner it does not name: VZ-5 |
| VY-5 | yes: (1) the no-digit rule for the three docstring sentences (`T:3022-3033`); (2) the removed words held out of every kit text file (`T:3036`, `:3044`); (3) the docstring says what the test does not hold (`T:2994-2999`) | `T:2985` | (1) `R94-m-vy5-…-in-budget-pys-sentence-on-the-two-routes`: an assert, `T:3032` (`('budget.py', ['12.34'])`). My `VZ-m-d1` (`host.py`) and `VZ-m-d2` (`account.py`): killed at `T:3032` too. (2) the earlier re-verifier's `VY-m-d3`, run from its file: an assert, `T:3044` |
| VY-6 | yes: `KIT/tests/test_rules_78b.py:823-827` | test 10 | `R94-m-rules-launch-too-large-from-5e25-not-from-1e26`: an assert, `:825` |
| VY-7 | yes: `KIT/budget.py:1-4`, `:32`, `:75-76`, `:127-130` (docstrings only). M: each new sentence is true: the code differences between this file and `runkit/stage1-olmo/budget.py` are R-91's (the listing, `counts_as_running`, `counted_price`) and R-93's (the later cap) and nothing else; `WORKING_COPY_PREFIX` is `family-probe-s78-`; `stage1_rules` is the imported module | `T:3052` | sentences; no rule |

More checks (M unless tagged):

- **Each `killed_by` of the 7 gated `R94-m-` entries** equals the first failing test of my run. For all 62 `budget.py`
  and `account.py` entries the test function is the same as my run's first failing one, but for one older entry
  (`R91-m-budget-script-balance-not-asked`: the spec names the script test at `T:1353`; under `-x` the status test at
  `T:1300` fails first). That field is the same in round 4's file; the mutant is killed. A note, not a finding.
- **Each new or changed test alone** (8 `-k` runs on the gated file, 1 on the rules file; 64 + 2 cases): each exit 0.
- **The changed tests do not depend on the Mac's time zone:** `-k "r91 or test_10 or create_refuses"` over the two
  files under `TZ=UTC`, `TZ=America/Los_Angeles` and `TZ=Pacific/Kiritimati`: 255 passed each.
- **The two specs against round 5's and round 4's files:** the 300 and 256 (297 and 255) earlier entries are equal and
  in order; the only other change is each `note`, which starts with the old note. Both files keep the
  `json.dumps(indent=1)` form. The README's family counts ("K3's 34", "15 `FG-m-*`", "11 `FX-m-*`") equal the spec's.
- **Scanner** (not asked; cheap): `rp_api_inventory.py runkit/stage1-78b --scope rest --json` on my copy: exit 0; the
  whole JSON but its `root` equals the fixer's (`F6/scanner-fix6.json`). REST v1 hits in live code without a marker
  0; with a marker outside tests 0; kept on purpose 3 (`account.py:43`, `budget.py:45`, `:165`); REST v1 hits in
  prose without a marker 12, in the same four files.

## 2. Files changed since round 4

M: SHA-256 of WS's 14 changed or new files against the table in rp-fix3.md F4.6 (`F5/before` holds those bytes: its 9
hashes equal F4.6; `F6/before` equals F5.6).

| File (`KIT/…`) | Against F4.6 | Changed in | What changed since round 4 (M: my own diffs, `S/out/r5-*.diff`, `S/out/r6-*.diff`) |
|---|---|---|---|
| `README.md` | differs (03983554…) | 5, 6 | "Money" (heading and its lines; round 6: one sentence in brackets), "The RunPod API", the tests line, the mutant list |
| `budget.py` | differs (67e96944…) | 5, 6 | docstrings only (M: syntax tree without docstrings equal to round 4's; the 16 comment tokens equal) |
| `host.py` | differs (cccc32a2…) | 5 | docstrings only (the same check; 46 comment tokens equal) |
| `rules_78b.py` | differs (a1add998…) | 5 | `launch_allowed` only (the one top-level node that differs of 348); 2 new comments, both in it |
| `RULES-78B.md` | differs (0d8c54bb…) | 5 | 3 lines on `launch_allowed` |
| `tests/test_gated_78b.py` | differs (5429c015…) | 5, 6 | round 6: 3 new tests, the value 55 in 4 lines, 2 `exists()` asserts, the round-5 documents test |
| `tests/test_rules_78b.py` | differs (ac662d2b…) | 5, 6 | test 10 only |
| `tests/mutation_spec_gated_78b.json` | differs (3573fbc8…) | 5, 6 | 297 + 3 + 4 |
| `tests/mutation_spec_rules_78b.json` | differs (3ca28347…) | 5, 6 | 255 + 1 + 1 |
| `account.py`, `COPY-MANIFEST.json`, `tests/test_pp10_guard.py`, `tests/test_stage1_runkit.py`, the fixture | equal | - | - |

- **Outside the owned set: nothing.** The nine changed files are the nine of F5.6; round 6 changed six of them
  (F6.6; M: WS's hashes equal F6.6). `git -C WS status`: the same 13 modified files and 1 new file, HEAD 5469c6a;
  ignored: `tmp/` only. `git -C WS diff --quiet 5469c6a -- runkit/stage1-olmo scripts experiments tests tools`: exit 0.
- **A code change beyond point 5's catch: none.** The only code that differs from round 4 is inside
  `launch_allowed` (`KIT/rules_78b.py:973-978`). Round 6 changed no code: `budget.py`'s tree and comments equal round
  5's; `host.py`, `rules_78b.py` and `account.py` are byte-equal to round 5's.

## 3. My own mutants

13 mutants (`S/vz-gated.json`, `S/vz-rules.json`). `S/scripts/make_z_mutants.py` checks that each find text occurs
once, each mutated `.py` file compiles, and no mutant equals one of the 1,004 mutants of the four kit specs or one of
the 34 of the two earlier re-verifiers (by its texts, and by the mutated file's bytes). 6 are on round 5's changed
code lines (`launch_allowed`); 7 are on the kit lines that round 6's new tests and sentences say they hold. Runner:
the kit's own. Baselines: 72 passed (rules), 432 passed (gated), 908 passed (whole folder); each exit 0.

| Mutant (`VZ-m-…`) | Line | What it does | Verdict (M), and how |
|---|---|---|---|
| `r1-a-too-large-cap-x-price-answers-false` | rules_78b.py:976 | a too-large cap × price answers False, no `Refused` | killed: assert, `test_rules_78b.py:819` |
| `r2-the-cents-hold-one-digit-more-so-1e26-answers` | rules_78b.py:974-977 | the two cent lines under a 29-digit context: the refusal starts at 1e27 | killed: assert, `:818` (1e26) |
| `r3-an-infinite-cap-x-price-answers-false` | rules_78b.py:973 | an infinite cap × price answers False before the cents | killed: assert, `:819` (`10**308`) |
| `r5-a-too-large-balance-is-taken-without-its-cents` | rules_78b.py:975 | the unsafe side: a too-large balance is taken as it is, so the guard answers True | killed: assert, `:818` |
| `r7-the-too-large-refusal-has-the-not-finite-text` | rules_78b.py:978 | the refusal's text is `finite()`'s | killed: assert, `:818` |
| `r8-a-too-large-negative-cap-x-price-answers-true` | rules_78b.py:976 | the unsafe side: a too-large cap × price below 0 answers True | killed: assert, `:819` (−1e26) |
| `h1-flushed-only-when-the-pods-status-was-read` | host.py:346 | the line of a stop that read no status at all (`desiredStatus` None) is not flushed | **survived** (432; whole folder 908): VZ-1 |
| `b1-a-cap-without-a-zone-counts-at-the-fallback` | budget.py:133 | `hours_left()` gives 15 h for a cap without a zone, no `TypeError` | killed: assert, `T:2729` (`15.0 == {'raised': 'TypeError'}`) |
| `b2-two-caps-without-a-zone-keep-the-one-read-last` | budget.py:103 | two caps without a zone: the cap read last is kept | killed: assert, `T:2724` |
| `b3-two-caps-without-a-zone-raise-in-caps-by-pod-id` | budget.py:103 | the stricter rule of F6.8 point 1 (a stopped pod refuses too) | killed: assert, `T:2724` |
| `b5-a-stopped-pods-cap-is-set-against-the-clock-too` | budget.py:171-173 | `hours_left()` is called before the status is asked | killed: assert, `T:2734` (`{'raised': 'TypeError'} == 0`, the `EXITED` case) |
| `d1-a-made-up-figure-in-host-pys-sentence-on-the-two-routes` | host.py:49 | 12.34 USD in the docstring sentence | killed: assert, `T:3032` |
| `d2-a-made-up-figure-in-account-pys-sentence-on-the-route` | account.py:9 | the same in `account.py` | killed: assert, `T:3032` |

`b3` and `b5` show that the half of VY-4 that F6.8 point 1 says has no mutant ("a stopped pod is allowed") is held by
the new test all the same. The two document mutants use a made-up figure (12.34), not a figure of the account.

**The survivor, exact text** (`host.py`; `find` → `replace`):
`            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop`
→ `            if stops[-1]["desiredStatus"] is not None:` / `                handle.flush()`.

**The probe for it** (`S/probe/test_vz_probe.py.txt`, appended to a scratch copy of the test file by
`S/scripts/probe_z.py`; M, `S/out/probe-z.json`): the first pod's stop action answers 503 five times and its 12 reads
answer 503 (sleeps `[5, 10, 20, 40, 60] + [10] * 12`), the second pod stops as usual. On the kit's code: passed (the
first pod's whole line, status 503, 5 attempts, `desiredStatus` null, `confirmed` false, is in the file when the
second pod's action arrives). Under `h1`: failed (the file is `''` then). So the survivor is not an equivalent mutant
and the kit's code is right.

## 4. Suites and the four specs' find texts

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, from my copy, `PY -B`,
`PYTHONDONTWRITEBYTECODE=1`:

| Suite | Result (M) | Seconds |
|---|---|---|
| `runkit/stage1-78b/tests` | **908 passed**, exit 0 | 60 |
| `runkit/stage1-olmo/tests` | **762 passed**, exit 0 | 39 |

The four specs (`S/scripts/check_specs.py`, M): gated 304, rules 257, runner 151, scorer 292. Every find text occurs
exactly once in its file; no id is twice; no entry is a no-op; every mutated `.py` file compiles.

Kit mutants run again with the kit's own runners (M; each report's `spec_sha256` and tree hashes are the final bytes):

- **Rules: the whole spec, 257 of 257 killed**, 0 survived, 0 invalid, in 3 shards (`S/out/mut-kit-rules-0.json` to
  `-2.json`; each baseline exit 0, 72 passed).
- **Gated: 67 of 67 killed**, 0 invalid; 10 baselines exit 0, 432 passed each: the 7 `R94-m-*`, the two `R93-m-*`
  of VX-5 and VM-5 (`S/out/mut-kit-g1.json`, `-g2.json`), and every gated mutant of `budget.py` (52) and
  `account.py` (10) (`S/out/mut-kit-gba-0.json` to `-7.json`).
- Not run by me: the other 237 gated mutants, and the runner and scorer specs (section 9).

No stray file: after all runs the file list of my copy equals WS's (11,824 files), no `__pycache__` and no
`.pytest_cache`, and one hash over all files under `runkit/` equals WS's (2fc38c2c…), before and after.

## 5. Figures of the account and pointers to the 24 Nov create

`grep -rnI` over all 64 files of `KIT` in my copy (M). The account's figures are those of
`B/lead/live-billing-v2.out` and `B/lead/live-read-v2-ws.out`; the names are those rp-verify3-regress.md prints.

| Looked for | Hits in the kit (M) |
|---|---|
| the balance in its three forms (`9.367`, `9.37`, `9.41`) and `9.36` | 0 account values. The 10 matching lines are other numbers: the guard figure `$19.41` (`RULES-78B.md:62`, `:127`, `tests/test_rules_78b.py:57`) and seconds or milliseconds in `measured-basis-78b.json` (7 lines) |
| the spend rate (`0.021`) | 0 |
| the billing mode's value (both cases, and the other mode's name) | 0 |
| the spend limit: `limit[^a-z0-9]{0,12}80\b`, case-insensitive | **0** (4 before round 6). `spendLimit` values: 55 in 4 lines; the other 4 `spendLimit` lines are the query text or name the field (`account.py:43`, `T:1409`, 2 spec lines) |
| the listed pod's id; `serverlessWorkers` | 0 |
| the field names `balanceAmount`, `billingMode`, `spendRate` | `budget.py:19`, `README.md:166-167` and the documents test: names only, no value |
| the name parts of the 24 Nov create's folder and host, the other worktree's name parts, the port script, the trace's and the proof's file names, case-insensitive | 0 |
| "probe-sp-" | the October scale probes' folder names in `measured-basis-78b.json` (17), `derive_78b_basis.py`, `rules_78b.py` and four test files: HEAD's files, none of them the 24 Nov create's |
| "canary" | the tests' synthetic env canaries only |
| "side project" in three spellings and five other words for it | 0. "the side paper" stands once, in `judge_pod_stage1/bundle.py:7` (HEAD's words, unchanged; no name, no pointer to the create) |
| "worktree", `.claude` | 3 lines, none about the create (`stage1_rules.py:245`, `tests/test_scorer_block_78b.py:28`, and `T:2998`, which says what the test does not hold) |
| a pointer in other words ("another kit", "a kit of", "this project", "live trace", "live create", "last create", …) | "another kit": `budget.py:102`, 2 spec lines, `T:2041` (a pod id in another kit folder), `T:3036` (the test builds the removed words from two parts). "last create": the phrase only |
| the date in other forms (`2026-11-24`, `20261124`, "Nov 24", "24 November", `11-24`) | 0 |
| "24 Nov" | 9 lines (`host.py:61`, `:390`; `README.md:187`, `:199`, `:207`; `T:984`, `T:2300`, `T:2991`, `T:3034`), each inside "the account's last create (24 Nov 2026, over REST v2)" |
| pointers to a report or a scratch folder (`rp-verify`, `rp-fix`, `scratchpad`, …) | 0 |

Also (M, read only): the main checkout's `runkit/stage1-78b/` has the same top-level entries as WS's, so no
`account-latest.json` or other run output lies in the kit folder there for the documents test or the merge grep to
meet.

Left as the lead's call, raised twice before (rp-verify5.md section 5; F6.8 point 5), not a finding:
`KIT/README.md:175` "and with `limit=1`; the whole listing came in one page" tells a careful reader that the account
had at most one pod.

## 6. README "Money", "The RunPod API" and the three docstrings against the code

Read in full: `KIT/README.md:126-142` and `:159-236`; every docstring of `host.py`, `budget.py` and `account.py`.

**False or stale sentences:**

| # | Where | Sentence | Against the code | Finding |
|---|---|---|---|---|
| 1 | `KIT/host.py:150-151` (`Failure`) | "It is built in api() only and holds no text of a reply: {"error": {"fields": [...]}} for an HTTP error, {"error": "<exception class>"} without a reply." | `create()` builds one too: `Failure(error="not a created pod")` (`KIT/host.py:433`), a third form; `T:1476` holds it. "holds no text of a reply" stays true. The sentence is in round 3's snapshot (not round 6's text) | VZ-2 |
| 2 | `KIT/budget.py:52` (`lock()`) | "An exclusive lock shared by every family-probe kit beside this one" | The lock file lies beside the kits under one name (`LOCK_NAME`, `:44`, `:53`), and the stage-1 kit's `budget.py` takes the same file (`runkit/stage1-olmo/budget.py:26`, `:32`; `KIT/rules_78b.py:266` "the one lock beside the kits"). So Gate B's and stage 1's working copies share it too. HEAD's words; the same kind as VY-7's `kit_folders()` sentence, which round 6 corrected. Also the comment at `:42` ("the largest probe cap: a running pod …"): since R-91 it is every counted pod, and this kit has caps above 15 h (`rules_78b.py:343`: 16.5 h) | VZ-3 |
| 3 | `KIT/README.md:234-235` | "4d fix rounds 2's to 6's, the `test_r91_f3_*`, `test_r91_f4_*`, `test_r91_f5_*` and `test_r91_f6_*` tests" | Section 4d also holds fix round 2's five `test_r91_f2_*` tests (`T:1826` to `T:1998`). The list left them out since round 4's wording; rounds 5 and 6 each added their own pattern to it | VZ-4 |
| 4 | `KIT/budget.py:87-89`; `KIT/README.md:131-132`; `T:2704` ("A single record whose cap has no zone gives the same two outcomes") | "Two caps that both have no zone compare as written, with no error here …: the guard then refuses only for a counted pod …, not for a stopped one." | Not so when one of those host folders also holds a `cap-override.json` (extend-cap writes its stop with a zone): the older comparison at `KIT/budget.py:100` then raises `TypeError` in `caps_by_pod_id()`, for a stopped pod too, in one folder or in two (M: `S/out/probe-z2.json`, 4 cases). It is the safe side, and HEAD's line | VZ-5 |

**Checked and true (R, M):**

- README "Money": the heading; R-91's and R-92's rules as the code has them (`budget.counts_as_running`,
  `counted_price`, `host.price_allowed`); R-94's sentence and round 6's sentence in brackets (but for row 4); the
  guard-off sentence (`host.py:635-639`). The planning price line (`:135`) is R-93's "do not fix".
- README "The RunPod API": the four calls of the table against `host.create_body()`, `get()`, `stop_id()`,
  `pods_listing()`; the record table against `record_of()` and `ssh_address()`; the error fields (`ERROR_FIELDS`);
  "Statuses" against `stop_id()`, `counts_as_running()`, `price_allowed()` and `create()`'s exit text; the `ERROR`
  paragraph (5 tries, 12 reads, exit 1; the flush, `host.py:346`); the counted price; `account.py`'s paragraph; the
  two routes sentence (the route names, the 200 replies and the four field names equal
  `B/lead/live-billing-v2.out`, the date and time equal the brief's R-93 section; no value of a field); the mutant lists at `:423-428` against the two specs' id
  families.
- `host.py`: the module docstring's commands against `main()` (it leaves out `pull-light`: no false sentence), the
  mapping table against `record_of()`, `orphan()`'s 255 s, `stops_text`, `reconcile`, `price_allowed`,
  `pods_listing`, `stop_id`, `create_body`. The two sentences that name the 24 Nov create use the phrase.
- `budget.py`: the header and its four reworded sentences (VY-7), the R-91 paragraph, the counted price paragraph,
  the two routes sentence, `kit_folders`, `caps_by_pod_id` (but for row 4), `pending_intents`, `hours_left`,
  `counts_as_running`, `counted_price`, `list_pods`.
- `account.py` (unchanged since round 4): its docstring against its 60 lines.

## 7. Findings

| ID | Severity | Where | What | Evidence | Fix |
|---|---|---|---|---|---|
| VZ-1 | nit | `KIT/tests/test_gated_78b.py:2490-2589` (code: `KIT/host.py:346`) | The flush of an orphan's line is held for three kinds of stop: confirmed (round 4), accepted and never confirmed (round 5), refused with 409 (round 6). It is not held for a stop that reads no status at all: the action fails five times and every read fails too (the API is down or the link is gone), so the result's `desiredStatus` is None. That is a 255 s stop as well, and the case in which a process is most likely to be ended by hand. A change that flushes a line only when the pod's status was read passes all 908 tests. It is the third survivor on this one line (VX-2, VY-2, this one): each round added the one case that was named. | M: `VZ-m-h1` survived the gated command (432) and the whole folder (908). M: my probe test passes on the kit's code and fails under the mutant (`S/out/probe-z.json`). | One test that ends the series: four pods of the host's name in one listing, one per kind of stop (confirmed; accepted, never confirmed; 409 five times; no usable reply to the action or to any read), and at each later pod's stop action the file holds every earlier pod's whole line. Or take `test_vz_probe_h1_…` from `S/probe/test_vz_probe.py.txt`. Mutant: `VZ-m-h1` (`S/vz-gated.json`). No code change. |
| VZ-2 | nit (older than round 6: the sentence is in round 3's snapshot; listed because item 6 asks for every false sentence) | `KIT/host.py:150-151` | `Failure`'s docstring says "It is built in api() only" and names two forms. `create()` builds a third one, `Failure(error="not a created pod")`, for a create reply under a status that is not 200 or 201 and whose body is not a `Failure`. The rule that matters ("holds no text of a reply") is true for it. | R: `KIT/host.py:433`; `T:1476` asserts `{"error": "not a created pod"}` in `create-result.json`. M: `grep -n 'Failure('` over the kit's Python files: `host.py:171`, `:175`, `:433`. | "It is built in api(), and once in create() with a fixed text (`not a created pod`), and holds no text of a reply: …". Docstring only. |
| VZ-3 | nit (HEAD's words; the same kind as VY-7's rows) | `KIT/budget.py:52`; the comment at `:42` | Two inherited texts that round 6's rewording of `budget.py` left: `lock()` says the lock is shared "by every family-probe kit beside this one", but the stage-1 kit's and Gate B's working copies take the same file; the comment on `CAP_FALLBACK_H` says "the largest probe cap: a running pod with no known cap", but since R-91 it is every counted pod, and this kit plans caps above 15 h. | R: `KIT/budget.py:44`, `:53`, `:60`; `runkit/stage1-olmo/budget.py:26`, `:32`; `runkit/gate-b-olmo/budget.py:26`, `:32`; `KIT/rules_78b.py:266`, `:343`. M: `git show 5469c6a:…/budget.py` has both texts. | "An exclusive lock on the one lock file beside the kits (LOCK_NAME): every kit folder that KITS_GLOB matches takes the same file"; "a counted pod with no known cap counts at 15 h". Or the lead records them as inherited text. |
| VZ-4 | nit | `KIT/README.md:234-235` | The sentence lists the test name patterns of section 4d and leaves out fix round 2's `test_r91_f2_*` (5 tests). Round 6 edited this sentence (it added `test_r91_f6_*`) and round 5 before it; the list is in that form since round 4. No test holds the gap: the two asserts on this sentence (`T:3049`, `T:3085`) ask only for the round-5 and round-6 patterns and for "rounds 2's to 6's". | R: `T:1796` (the 4d heading, fix round 2), `T:1826`, `:1867`, `:1917`, `:1969`, `:1998`. M: `grep -c '^def test_r91_f2_'`: 5. | Add the one pattern: "…and 4d fix rounds 2's to 6's, the `test_r91_f2_*`, `test_r91_f3_*`, `test_r91_f4_*`, `test_r91_f5_*` and `test_r91_f6_*` tests". The asserts at `T:3049` and `T:3085` stay true. |
| VZ-5 | nit (a corner of VY-4's new sentences; no money effect) | `KIT/budget.py:87-89`; `KIT/README.md:131-132`; `T:2704` | Round 6's sentences say that two caps without a zone compare with no error in `caps_by_pod_id()` and that the guard then refuses only for a counted pod. That does not hold when a host folder with such a cap also holds a `cap-override.json`: the older comparison of the recorded cap with the override (`:100`) raises `TypeError`, so the guard refuses for a stopped pod too, with one record or two. It is the safe side and not reachable with today's records (the round-4 re-verifier's scan: 0 caps without a zone in 64 real `pod.json`). | M: `S/out/probe-z2.json` (`test_vz_probe_override…`, 4 cases: `RUNNING` and `EXITED` × one folder and two: `caps_by_pod_id()` and `main()` both raise `TypeError`). R: `KIT/budget.py:97-101`; the same line in `runkit/stage1-olmo/budget.py`. | No fix round for this alone. With the next edit of that docstring: "… (a cap without a zone beside a cap-override.json raises at the override's comparison, for a stopped pod too)". Or the lead records it as a known limit of the sentence. |

## 8. Commands run, with exit status

`PY`, `SB` as in the first brief. `date -u` ran in its own command before each time written here.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the first brief, the round-3 brief with R-93 and R-94, rp-verify3-reverify.md, rp-verify5.md, the fixer's "Fix round 4", "5" and "6" read; `git -C WS rev-parse HEAD`, `status --short --ignored`, `diff --stat`; 14 hashes | 0 | HEAD 5469c6a; 13 modified, 1 new; WS equals F6.6 |
| 2 | `cp -pR WS S/C`; `rm S/C/.git`; one hash over `runkit/`; the report's skeleton written | 0 | 11,824 files; 2fc38c2c… |
| 3 | `SB PY -B -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short runkit/stage1-78b/tests` (in C) | 0 | 908 passed, 60 s |
| 4 | the same on `runkit/stage1-olmo/tests` | 0 | 762 passed, 39 s |
| 5 | `shasum` of `F5/before` and `F6/before`; my own `diff -u` of rounds 5 and 6 (`S/out/r5-*.diff`, `r6-*.diff`) | 0 (`diff` 1: the files differ) | 194 changed lines of round 6 read |
| 6 | `PY -B -I S/scripts/check_specs.py KIT` | 0 | 304, 257, 151, 292; 0 problems |
| 7 | `python3 -I S/scripts/ast_cmp.py` on `host.py`, `budget.py`, `rules_78b.py` against `F5/before` and `F6/before`; `cmp` of `account.py`; `git -C WS diff --quiet 5469c6a -- runkit/stage1-olmo scripts experiments tests tools` | 0 | section 2 |
| 8 | greps over the kit for the figures, the names and other words (6 commands); `B/lead/live-billing-v2.out` and `live-read-v2-ws.out` read (lines with an env, token or key word skipped) | 0 | section 5 |
| 9 | `SB PY -B S/scripts/run_z.py gated C … KIT <5 ids>`, `… <4 ids>`, `S/scripts/teeth_z.py gated … KIT` for the same 9, `run_z.py rules … KIT <4 ids>` and `teeth_z.py rules …` (five jobs of one foreground command) | 0 × 6 | 9 + 4 kit mutants killed; how each is killed; 123 s |
| 10 | `python3 -I S/scripts/make_z_mutants.py KIT S B` (twice: 11 mutants, then 13) | 0 | 1,038 known mutants compared; 0 problems |
| 11 | `run_z.py gated C … S/vz-gated.json <4 ids>`, `… <3 ids>`, `teeth_z.py` for the same 7, `run_z.py rules … S/vz-rules.json ALL`, `teeth_z.py rules …` (five jobs of one command) | 1 (the runner's 1: a survivor in the shard), 0 × 5 | 10 killed, 1 survived; baselines 0; 126 s |
| 12 | `S/scripts/probe_z.py C … test_vz_probe_h1=VZ-m-h1-…`; `run_z.py kit C … S/vz-gated.json VZ-m-h1-…` (the whole tests folder); `teeth_z.py gated C … rp-verify5-scratch/vy-gated.json VY-m-d3-…` (three jobs of one command) | 0, 1, 0 | the probe passes on the kit and fails under the mutant; survived, baseline 908 passed; `VY-m-d3` killed on an assert; 136 s |
| 13 | the changed tests under three `TZ` values; 8 + 1 single `-k` pytest runs | 0 × 12 | 3 × 255 passed; each test alone |
| 14 | an inline comparison of the two specs with `F6/before` and `F5/before`; the id families | 0 | section 1 |
| 15 | `run_z.py rules C … S/vz-rules.json <2 ids>`; `teeth_z.py rules …` | 0, 0 | 2 killed, on asserts |
| 16 | `probe_z.py C … test_vz_probe_override` | 0 | 4 passed: VZ-5 |
| 17 | `run_z.py rules C … KIT <86, 86, 85 ids>` (three jobs of one command) | 0 × 3 | **257 killed**; baselines 0; 67 s |
| 18 | `run_z.py gated C … KIT <8 ids>` × 4 (one command), then `<8, 8, 8, 6 ids>` (one command) | 0 × 8 | **62 killed** (`budget.py` 52, `account.py` 10); baselines 0; 158 s and 248 s |
| 19 | `SB PY -B -I …/rp_api_inventory.py runkit/stage1-78b --scope rest --json` (in C) | 0 | section 1 |
| 20 | `ls` of the main checkout's kit folder against WS's (read only); `git -C WS show 5469c6a:…` for three older texts | 0 | sections 5, 6 |
| 21 | WS checked again (`git status`: 14 lines; HEAD; one hash over `runkit/` equal to C's and to the start's; the file lists equal; no `__pycache__`; 6 hashes); `S/mut` and `S/C` deleted | 0 | `S` keeps `scripts/`, `probe/`, `out/` and the two spec files |

Mutation rule used: a kill is pytest exit 1 with a FAILED line and no ERROR line; exit 0 is survived; anything else is
invalid. No run was invalid and none timed out. Every baseline used the same command as its mutants. Where the table
says "jobs of one command" the shards ran as jobs of one foreground command that waited for all of them.

## 9. Not done, and limits

- The whole gated spec (304) and the runner and scorer specs on round 6's bytes: not run by me (R-94: the lead's run
  after the merge). I ran 67 of 304 gated mutants and all 257 rules mutants. For the 62 `budget.py` and `account.py`
  mutants and the 248 older rules mutants I have the runner's verdict, not the failing assertion; I read the failing
  assertion of the 9 `R94-m-` mutants, of the 2 `R93-m-` ones next to them, of `T2-m-launch-no-finite` and
  `R93-m-rules-finite-overflow-not-caught`, and of my own 12.
- VY-4's process-level outcome (exit 1 with a traceback for a counted pod, exit 0 for a stopped one) is the round-5
  re-verifier's measurement; `budget.py`'s code is the same as then (M: syntax tree), so I did not repeat it (I).
- My mutants are single changes of right code or right text. The one survivor shows what the tests would let pass;
  it does not show a defect.
- VZ-2 to VZ-5 are sentences. None is in a line that round 6 made false; VZ-4 and VZ-5 are in sentences that round 6
  wrote or edited.
- I did not open the 24 Nov create's folder or the other worktree. The names I looked for are those that
  rp-verify3-regress.md prints.
- Nothing here was checked against the live API. Not provable here, as before: a real create, stop and SSH; `cost`
  in a live 201 reply of this kit; a real second page; the in-pod stop on a v2-created pod.
