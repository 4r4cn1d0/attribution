# rp-verify5: re-verification of fix round 5 (ruling R-94) on the R-91/R-92/R-93 change

Status: **DONE.** Started 2026-11-28 13:51 UTC, written 2026-11-28 14:37 UTC. One verifier, no sub-agent. Writes only
in this file and under `S` = `B/reports/rp-verify5-scratch`. No write in `B/ws-rp` or in the main checkout (the main
checkout was read for `PY` only). No network call, pod, spend, install, download, git state change, commit or message.
No pod env and no token was printed or saved (the process probe used a synthetic key). Every pytest, mutation, probe
and scanner command ran under `sandbox-exec -p "$SB"` with `PY -B` and `PYTHONDONTWRITEBYTECODE=1`, in the
foreground, each under 10 minutes (the longest: 4 min 21 s).

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `WS` = `B/ws-rp`, `C` = my
`cp -pR` copy of WS without its `.git` file (deleted at the end, with the mutation copies), `T` =
`KIT/tests/test_gated_78b.py`, `F5` = `B/reports/rp-fix5-scratch`. Line numbers are those of WS's final files.
Finding ids: VY-n.

## 0. Verdict

**VERIFIED_WITH_MINOR.** Round 5 did every point of R-94 as decided. The one code change is the catch in
`rules_78b.launch_allowed`; I found no defect in it (636,056 argument combinations: an answer or `Refused`, nothing
else). No finding is major.

- **R-94's points (M, R):** VX-2, VX-3, VX-4, VX-5, VX-6, VX-7, VX-8 and point 7 are done as decided. Each rule has a
  test, and each `R94-m-` mutant is killed on an assert or on `pytest.raises` (none by an exception through the
  test body).
- **Files (M):** 9 files differ from F4.6, all in the nine the "Fix round 5" section names; the other 5 are equal.
  `host.py` and `budget.py` differ in docstrings only; `rules_78b.py` differs in `launch_allowed` only.
- **Suites (M, my copy, under the sandbox):** 7-8B kit **900 passed**; stage-1 kit **762 passed**. Also
  `scripts/scale78b/tests`: 734 passed, 58 skipped (as in round 4's copy run).
- **The four specs (M):** every find text occurs exactly once; no id twice; none a no-op (300, 256, 151, 292).
- **Kit mutants run again by me (M):** the whole rules spec, **256 of 256 killed**, 0 invalid; 10 gated (the 3
  `R94-m-*` and 7 next to them): **10 killed**; every baseline exit 0 with the same command.
- **My own mutants (M):** 16 (none equal to a kit-spec mutant): **12 killed, 4 survived, 0 invalid.** The 4
  survivors also survive the kit's whole tests folder (900 passed). For all 4 the kit's code or text is right; they
  show what the tests let pass: VY-2, VY-5, VY-6.
- **One hit of R-94's "no figure of the account" rule (VY-1, minor):** the tests' fake GraphQL reply holds
  `"spendLimit": 80`, which is the account's spend limit of 28 Nov. It is older than round 5 and the fixer's grep did
  not look for it.

7 findings: 1 minor (VY-1), 6 nit (VY-2 to VY-7). Section 7.

## 1. VX-2 to VX-8 and R-94's point 7: done as decided, with a test and a killed mutant?

"Killed (M)" means: the kit's own runner in a prepared copy; the baseline first with the same command, exit 0 (424
passed for the gated command, 72 for the rules file); the mutant exit 1 with a FAILED line and no ERROR line. For each
I also read HOW it is killed (`S/out/teeth-kit-gated.json`, `S/out/teeth-kit-rules.json`: the runner's command plus
`--tb=short`, the failing line and its E lines).

| Item | R-94 | Done as decided? (R, M) | Test (M: passes; also alone) | Mutant, and how it is killed (M) |
|---|---|---|---|---|
| VX-2 | point 1 | yes; no code change | `T:2516` `test_r91_f5_the_line_of_a_stop_that_is_not_confirmed_…`: pod a's stop is accepted and never confirmed (the fake's `after_stop`, set in `at_action`); its line with `"confirmed": false` is in the file when pod b's action arrives (`T:2541-2543`) | `R94-m-vx2-orphans-line-flushed-only-when-its-stop-is-confirmed` (the re-verifier's mutant): an assert, `T:2541` (`[[], [], …] == [[], [('pod-a', False)], …]`) |
| VX-3 | point 2 | yes; no code change | `T:2553` (VM-8's test): two pods more, caps `2026-11-27T17:00:00+00:00` and `2026-11-27T18:30:00+05:00`, one per folder order; the test asserts that the +05:00 cap is the later text and the earlier time (`T:2590-2592`) | `R94-m-vx3-two-caps-of-one-pod-id-compared-as-text`: an assert, `T:2602` (the caps' dict) |
| VX-4 | point 3 | yes: the refusal is kept, no code change (M: `budget.py`'s tree without docstrings equals round 4's); the docstring sentence is at `KIT/budget.py:82-84`; the README clause at `KIT/README.md:130-131` | `T:2615`, 8 cases: `RUNNING` and `EXITED` × no zone and not a time × both folder orders. `caps_by_pod_id()` raises; `budget.main()` lets the error out; nothing printed; no `budget-checks.jsonl` line; a control with a readable cap answers 0 | `R94-m-vx4-a-cap-that-cannot-be-compared-is-skipped`: `pytest.raises`, `T:2638` (`DID NOT RAISE <class 'TypeError'>`) |
| VX-5 | point 4 | yes: `T:2421` `assert (folder / "price-guard-stop.json").exists()` before the read | the same test (6 cases) | the earlier `R93-m-vm4-price-guard-stop-recorded-only-when-confirmed`: now an assert, `T:2421` (`assert False` + `where False = exists()`), no `FileNotFoundError`. The same pattern is left at two other reads: VY-3 |
| VX-8 | point 5 | yes: `KIT/rules_78b.py:973-978`, the catch inside `launch_allowed`; `cents()` and every other function unchanged (M: the tree without docstrings differs in `launch_allowed` only) | `KIT/tests/test_rules_78b.py:804-824`: 1e26, 1e30, `10**308` and their negatives as the balance, the cap, the price and all three; 1e25 and 1e24 still answer | `R94-m-rules-launch-invalid-operation-not-caught`: an assert, `test_rules_78b.py:818` (`'InvalidOperation' == 'Refused: …'`) |
| VX-6 | point 6 | yes: `KIT/README.md:126` (the heading), `:128-132`; R-94's sentence is there word for word | `T:2891` (the heading, the sentence, "two changed by" gone) | a sentence; no rule. My `VY-m-d1` (section 3) is killed there |
| VX-7 | point 6 | yes for the README and `budget.py`: the balance, the billing mode's value, the spend rate and the spend limit are gone from `KIT/README.md:164-167`; the two route names, the 200 replies, the date and the four field names stay; `KIT/budget.py:16-19` no longer points to the README. **Not so for the whole kit: VY-1** | `T:2891` | no rule mutant. The test holds less than its name says: VY-5 |
| point 7 | point 7 | yes: "the account's last create (24 Nov 2026, over REST v2)" at `KIT/README.md:186`, `:198`, `:206`, `KIT/host.py:61-62`, `:390`, `T:982-983`, `T:2297-2298`; "another kit of this project" is gone; no name or path of that create's folder, worktree, kit or host is in a kit file (section 5) | `T:2891`: each "24 Nov" of a kit text file is inside the phrase | no rule mutant. The test holds less than its docstring says: VY-5 |

More checks on single fixes (M unless tagged):

- **VX-4 as a real process.** The test runs `budget.main()` in the test process. I ran `budget.py check 1 1.85` as
  `__main__` in a scratch copy of the kit with a sibling kit folder that records the same pod id (`urlopen` replaced by
  a fake; `S/scripts/proc_probe.sh`, `S/out/proc-probe.txt`). One cap without a zone or not a time, either folder
  order, pod `RUNNING` or `EXITED`: **exit 1** with a traceback (`TypeError` or `ValueError`), nothing on stdout, no
  `budget-checks.jsonl` line: 8 of 8. So "non-zero, not 3" holds at the process level.
- **Who takes exit 1 as a refusal (R).** `KIT/launch.py:295` and `KIT/host.py:636`: past the guard only for
  `GUARD_REFUSED_EXIT` (3) with the guard-off record. No other kit code runs `budget.py` or calls
  `budget.projection()` (M: grep).
- **VX-8, the rule over many values** (`S/scripts/probe_launch.py`, `S/out/probe-launch.json`): 86 values (special
  ones and 40 random sizes from 1e-30 to 1e307) as balance, cap and price, 636,056 combinations: 42,160 answers,
  593,896 `Refused`, **0 other exceptions**. The edge is exact: 9.999999999999999e25 answers, 1e26 refuses, for the
  balance and for cap × price. `cents(1e26)` still raises `InvalidOperation` (unchanged, as decided).
- **VX-8, R-94's list ("every other function whose docstring says it never raises but can raise
  `InvalidOperation`").** The fixer's answer is "none". M (my grep over the kit's Python files for "never raise",
  "never a … error", "does not raise" and the like, and for every use of `Decimal`, `quantize` and `cents(`): the
  claims are `finisher.py:166`, `rules_78b.py:969` (`launch_allowed`), `:986` (`price_allowed`) and `:2099`
  (`plan_for_sigma`, a comment). Only `launch_allowed` reaches decimal arithmetic (`plan_for_sigma` uses `Fraction`).
  So "none" is right.
- **`T2-m-launch-no-finite`** (its line is now inside the `try`): killed, by an assert at `test_rules_78b.py:802` (a
  `10**400` balance gives the other `Refused` text). The fixer's F5.8 point 4 is right: under that mutant the new
  catch refuses most bad balances, and NaN is the one value of test 10b that still tells it apart.
- **The gated spec's `killed_by` fields:** for the 10 gated mutants I ran, each equals my run's first failing test
  (the rules spec has no such field).
- **Each new or changed test case alone** (18 node ids: the three `test_r91_f5_*` tests, VM-8's, VM-4's six cases
  and round 4's documents test, each as its own pytest run): 18 × exit 0. Test 10 and 10b alone: 2 passed.

## 2. Files changed since round 4

M: SHA-256 of WS's 14 changed or new files against the table in rp-fix3.md F4.6 (and `F5/before`, whose 9 hashes equal
F4.6).

| File (`KIT/…`) | Against F4.6 | What changed (M: my own diff; `S/out/r5-*.diff`) |
|---|---|---|
| `README.md` | differs (538fbbf2…) | "Money" (heading, 5 lines), "The RunPod API" (the routes sentence, the listing row, the record row, "Statuses"), the tests line, the mutant list |
| `budget.py` | differs (719de3b1…) | docstrings only (M: syntax tree without docstrings equal; comment tokens equal) |
| `host.py` | differs (cccc32a2…) | docstrings only (the same check) |
| `rules_78b.py` | differs (a1add998…) | `launch_allowed` only: its docstring, the import inside it, the `try`/`except`; 2 new comments |
| `RULES-78B.md` | differs (0d8c54bb…) | 3 lines on `launch_allowed` (`:175-177`) |
| `tests/test_gated_78b.py` | differs (c7293e31…) | 3 new tests, VM-8's and VM-4's tests, one line of round 4's documents test, 2 docstrings |
| `tests/test_rules_78b.py` | differs (b7061ff7…) | test 10 only |
| `tests/mutation_spec_gated_78b.json` | differs (a401a26f…) | 297 + 3; the 297 earlier entries equal and in order; `note` has one more sentence group at its end |
| `tests/mutation_spec_rules_78b.json` | differs (87dc7b5a…) | 255 + 1; the 255 earlier entries equal and in order; `note` the same way |
| `account.py`, `COPY-MANIFEST.json`, `tests/test_pp10_guard.py`, `tests/test_stage1_runkit.py`, the fixture | equal | - |

- **Outside the owned set: nothing.** The "Fix round 5" section names its owned set as the nine files of F5.6
  ("the nine owned files", F5.7 command 2). The 9 changed files are those nine. `git -C WS status`: the same 13
  modified files and 1 new file, HEAD 5469c6a; ignored: `tmp/` only. `git diff --quiet 5469c6a -- runkit/stage1-olmo
  scripts experiments`: exit 0.
- **A code change beyond point 5's catch: none.** The only code that differs from round 4 is inside
  `launch_allowed` (`KIT/rules_78b.py:973-978`).
- **A note, not a finding:** `RULES-78B.md` is not named in R-94's seven points. Its 3 new lines state point 5's
  behaviour ("1e26 or more as the balance or as cap × price"; "It raises `Refused` only"), and my probe shows them
  true. It is one of the nine files.

## 3. My own mutants on the lines of round 5

Round 5 changed code in one place (`launch_allowed`), so 6 mutants are on those lines. The other 10 are on the kit
lines that round 5's new tests and sentences say they hold (the flush, the price guard's file, the comparison of two
caps, the kept refusal, the documents). `S/vy-rules.json`, `S/vy-gated.json`; `S/scripts/make_y_mutants.py` checks
that each find text occurs once, each mutated `.py` compiles, and no mutant equals a mutant of the four kit specs (by
its texts and by the mutated file's bytes). Runner: the kit's own (`S/scripts/run_y.py` replaces the module constant
`SPEC` only, and `TESTS` for the whole-folder runs). Baselines: 72 passed (rules), 424 passed (gated), 900 passed
(whole folder); each exit 0.

| Mutant (`VY-m-…`) | Line | What it does | Verdict (M), and how |
|---|---|---|---|
| `r1-only-the-balance-is-inside-the-catch` | rules_78b.py:974-978 | the cap × price line is outside the `try` | killed: assert, `test_rules_78b.py:819` |
| `r2-only-cap-x-price-is-inside-the-catch` | rules_78b.py:974-978 | the balance line is outside the `try` | killed: assert, `:818` |
| `r3-a-too-large-number-answers-false` | rules_78b.py:978 | the catch answers False | killed: assert, `:818` |
| `r4-a-too-large-negative-balance-answers-false` | rules_78b.py:978 | only a positive too-large number is refused | killed: assert, `:818` (−1e26) |
| `r5-every-refusal-gets-the-too-large-text` | rules_78b.py:977 | the catch also takes `finite()`'s own `Refused` | killed: assert, `:802` |
| `r6-refused-from-5e25-not-from-1e26` | rules_78b.py:974 | a size of 5e25 or more is refused as too large | **survived** (72; whole folder 900): VY-6 |
| `h1-the-line-is-flushed-without-its-newline` | host.py:344-346 | the newline comes after the flush | killed: assert, `T:2507` |
| `h2-flushed-only-when-the-stop-action-was-accepted` | host.py:346 | the line of a stop whose ACTION v2 refused (409) is not flushed | **survived** (424; whole folder 900): VY-2 |
| `h3-price-guard-stop-recorded-only-for-a-numeric-price` | host.py:448 | no `price-guard-stop.json` for a missing or null price | killed, but by `FileNotFoundError` through the test body at `T:780`: VY-3 |
| `b1-two-caps-compared-as-wall-clock-times-without-their-zone` | budget.py:98 | the zone is dropped before the comparison | killed: assert, `T:2602` |
| `b2-a-cap-without-a-zone-is-read-as-local-time` | budget.py:98 | no `TypeError` for a cap without a zone | killed: `pytest.raises`, `T:2638` |
| `b3-a-cap-that-is-not-a-time-is-skipped-a-cap-without-a-zone-still-raises` | budget.py:98-99 | only `ValueError` is caught | killed: `pytest.raises`, `T:2638` (the "not a time" case) |
| `b4-projection-takes-a-caps-error-as-no-caps` | budget.py:162 | `caps_by_pod_id()` raises, `projection()` catches it and counts at the fallback | killed: assert, `T:2641` (`0 == {'raised': 'TypeError'}`) |
| `d1-a-figure-next-to-a-field-name-in-the-readme` | README.md:165 | a made-up figure after `balanceAmount` | killed: assert, `T:2914` |
| `d2-a-figure-of-the-account-in-budget-pys-docstring` | budget.py:18 | a made-up balance in the docstring, not next to a field name | **survived** (424; whole folder 900): VY-5 |
| `d3-the-readme-points-to-the-kit-that-made-the-create-again` | README.md:198 | the words point 7 removed come back after the phrase | **survived** (424; whole folder 900): VY-5 |

The two document mutants use a made-up figure (12.34), not a figure of the account.

**The four survivors, exact texts** (`find` → `replace`):

- `VY-m-r6` (`rules_78b.py`): before the line `    try:` of `launch_allowed`, insert
  `    if abs(finite(free_after_commitments_usd)) >= 5e25 or abs(finite(cap_h) * finite(price)) >= 5e25:` /
  `        raise Refused("a balance, cap or price is too large for the guard's cent arithmetic")`.
- `VY-m-h2` (`host.py`): `            handle.flush()                       # R-93 (VM-5): this pod's line is on disk
  before the next pod's stop` → `            if stops[-1]["status"] in (200, 201, 204):` /
  `                handle.flush()`.
- `VY-m-d2` (`budget.py`): `on 28 Nov 2026 (the lead's read-only calls). They are the fallback if GraphQL stops
  working; this file does not call` → `on 28 Nov 2026 (the lead's read-only calls; the account held 12.34 USD then).
  They are the fallback if GraphQL stops working; this file does not call`.
- `VY-m-d3` (`README.md`): `account's last create (24 Nov 2026, over REST v2) answered `RUNNING` in its 201 reply` →
  `account's last create (24 Nov 2026, over REST v2), made by another kit of this project, answered `RUNNING` in its
  201 reply`.

**The probe for `h2`** (`S/probe/test_vy_probe.py.txt`, appended to a scratch copy of the test file by
`S/scripts/probe_y.py`; M, `S/out/probe-y.json`): a pod in `ERROR` listed first (five 409 replies, 135 s of sleeps,
then 12 reads), a running pod second. On the kit's code: passed (the `ERROR` pod's whole line, status 409, 5
attempts, `confirmed` false, is in the file when the second pod's action arrives). Under `h2`: failed (the file is
empty then). So the survivor is not an equivalent mutant and the kit's code is right.

**The earlier verifier's 6 rules mutants** (`rp-verify3-reverify-scratch/vx-rules.json`, `vx-rules2.json`), run again
on round 5's bytes because the new catch stands between `finite()` and the arithmetic: 6 killed.

**Both caps without a zone** (a probe, no mutant; `S/out/probe-y.json`, `S/out/proc-probe.txt`): VY-4.

## 4. Suites and the four specs' find texts

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, from my copy, `PY -B`,
`PYTHONDONTWRITEBYTECODE=1`:

| Suite | Result (M) | Seconds |
|---|---|---|
| `runkit/stage1-78b/tests` | **900 passed**, exit 0 | 64 |
| `runkit/stage1-olmo/tests` | **762 passed**, exit 0 | 40 |
| `scripts/scale78b/tests` (it reads the kit's rules) | 734 passed, 58 skipped, exit 0 | 74 |

The four specs (`S/scripts/check_specs.py`, M): gated 300, rules 256, runner 151, scorer 292. Every find text occurs
exactly once in its file; no id is twice; no entry is a no-op; every mutated `.py` file compiles.

Kit mutants run again with the kit's own runners (M):

- **Rules: the whole spec, 256 of 256 killed**, 0 survived, 0 invalid, in 3 shards (`S/out/mut-kit-rules-0.json` to
  `-2.json`; each baseline exit 0, 72 passed; `spec_sha256` 87dc7b5a…, `rules_78b.py` a1add998…: the final bytes).
- **Gated: 10 of 10 killed** (`S/out/mut-kit-g0.json`; baseline exit 0, 424 passed; `spec_sha256` a401a26f…): the
  three `R94-m-*`, the three `R93-m-vm4-*`, `R93-m-vm5-…`, the two `R93-m-vm8-…`, `R91F3-m-rx4-…`.
- Not run by me: the other 290 gated mutants, and the runner and scorer specs (section 9).

Scanner (M; not asked, run because it is cheap): `rp_api_inventory.py runkit/stage1-78b --scope rest --json` on my
copy: exit 0; REST v1 hits in live code without a marker 0; kept on purpose 3 (`account.py:43`, `budget.py:43`,
`:158`); REST v1 hits in prose without a marker 12, in the same four files.

No stray file: after all runs the file list of my copy equals WS's (11,824 files), no `__pycache__` and no
`.pytest_cache`, and one hash over all files under `runkit/` equals WS's (93ceb92f…).

## 5. Figures of the account and pointers to the 24 Nov create

`grep -rnI` over all 64 files of `KIT` in my copy (M). The account's figures are those of
`B/lead/live-billing-v2.out` and `B/lead/live-read-v2-ws.out`.

| Looked for | Hits in the kit (M) |
|---|---|
| the REST balance (first 4 digits, `9.367`), the GraphQL balances of 28 Nov (`9.37`, `9.41`), `9.36` | 0 account values. The matching lines are other numbers: seconds and milliseconds in `measured-basis-78b.json` (7 lines), the guard figure `$19.41` (`RULES-78B.md:62`, `:127`, `tests/test_rules_78b.py:57`) |
| the spend rate (`0.021`) | 0 |
| the billing mode's value (both cases) | 0 |
| **the spend limit (`80`) next to a limit word or field** | **4 lines: `tests/test_gated_78b.py:1400`, `:1415`, `:1630`, `:1669`: `"spendLimit": 80` in the fake GraphQL reply and in the asserts on `account-latest.json`. VY-1** |
| the listed pod's id; `serverlessWorkers` | 0 |
| a balance in words ("balance was", "account held", …) | 0 |
| the field names `balanceAmount`, `billingMode`, `spendRate` | `budget.py:17`, `README.md:165-166`, `T:2908`, `T:2918`: names only, no value |
| names and paths of the 24 Nov create (its folder's and host's name parts, the other worktree's name parts, the port script, `.claude/`, `api-trace`, `in-pod-stop-proof`; from rp-verify3-regress.md lines 13 and 212-214), case-insensitive | 0 |
| "canary" | 68 lines, all the tests' synthetic env canaries (`ENV_CANARY`, `REQUEST_ENV_CANARY`), none a pod or folder name |
| "probe-sp" | 48 lines in `measured-basis-78b.json`: the `kit` names of the October scale probes (HEAD's file, unchanged); none is the 24 Nov create's |
| "side project", "side-project" and the like | 0. "the side paper" stands once, in `judge_pod_stage1/bundle.py:7` (HEAD's words, unchanged, about Gate B's pinned files; no name, no pointer to the create) |
| "another kit" | `budget.py:97` and 2 spec lines ("the same pod id in another kit folder"), `T:2039` ("in another kit"): not about the create. "another kit of this project": 0 |
| "worktree" | 2 unrelated lines (`stage1_rules.py:245`, `tests/test_scorer_block_78b.py:28`) |
| the date in other forms (`2026-11-24`, `20261124`, "Nov 24", "24 November", `11-24`) | 0 |
| "24 Nov" | 9 lines (`host.py:61`, `:390`; `README.md:186`, `:198`, `:206`; `T:983`, `T:2298`, `T:2897`, `T:2921`), each inside the phrase "the account's last create (24 Nov 2026, over REST v2)" |
| "live trace", "live create", "this project", "the project's own" | 0 (two "live pod" lines in the README are about what is not tested) |

One more point, not a finding: `KIT/README.md:174` now says "the live API answers 200 … with `limit=100` and with
`limit=1`; the whole listing came in one page". A whole listing in one page at `limit=1` still tells a careful reader
that the account had at most one pod (I). R-94's list has four figures and the pod count is not one of them; the
fixer raised the sentence in F5.8 point 1. If the lead counts it as a figure, drop "and with `limit=1`" from the
second clause or say only "a real second page is not seen yet".

## 6. README "Money", "The RunPod API" and the three docstrings against the code

Read in full: `KIT/README.md:126-141` and `:158-235`; every docstring of `host.py`, `budget.py` and `account.py`.

**False or stale sentences:**

| # | Where | Sentence | Against the code or the records | Finding |
|---|---|---|---|---|
| 1 | `KIT/README.md:166` | "(R-94: no kit file holds a figure of the account)" | `tests/test_gated_78b.py` holds the spend limit's value in 4 lines (M, section 5) | VY-1 |
| 2 | `KIT/budget.py:82-84`; `KIT/README.md:130-131` | "if one of them cannot be read as a time with a zone the comparison raises … for a stopped pod too"; "if one of those caps is not a time with a zone, the guard refuses" | True when exactly one cap has no zone, or one is not a time. When BOTH caps have no zone the comparison does not raise: a `RUNNING` pod then refuses later (in `hours_left`, exit 1), an `EXITED` pod does not (exit 0, allowed) (M) | VY-4 |
| 3 | `KIT/budget.py:1-2` | "Budget guard for the Gate B kit (…; from runkit/family-probe/budget.py, its rule unchanged ([D9] B-7) …)" | This is the 7-8B kit's guard, and three of its rules changed (R-91, R-93; the file says so itself at `:10-24`, `:80-84`). HEAD's words | VY-7 |
| 4 | `KIT/budget.py:30` | "PLANNING_PRICE (gateb_rules.PLANNING_PRICE_USD, [D20])" | The module is `stage1_rules` (`:37`, `:41`); the kit has no `gateb_rules.py`. HEAD's words | VY-7 |
| 5 | `KIT/budget.py:73` | "This kit and every family-probe working copy beside it (tmp/family-probe-*)" | `KITS_GLOB` has three patterns (`:58`: also `gate-b-olmo*` and `stage1-olmo*`). HEAD's words | VY-7 |
| 6 | `KIT/budget.py:122` | "Upper bound of a RUNNING pod's remaining hours" | Since R-91 it is called for every counted pod (`PROVISIONING`, `STARTING`, `ERROR`, an unknown status; `:164-166`) | VY-7 |

**Checked and true (R, M):**

- README "Money": the heading and R-94's sentence (but for row 2); R-91's and R-92's rules as the code has them
  (`budget.counts_as_running`, `counted_price`, `host.price_allowed`); the guard-off sentence (`launch.py:294-300`,
  `host.py:635-639`). The planning price line (`:134`) is R-93's "do not fix".
- README "The RunPod API": the four calls of the table against `host.create_body()`, `get()`, `stop_id()`,
  `pods_listing()`; the record table against `record_of()` and `ssh_address()`; the error fields
  (`ERROR_FIELDS`); "Statuses" against `stop_id()`, `counts_as_running()`, `price_allowed()` and `create()`'s exit
  text; the `ERROR` paragraph (5 tries, 12 reads, exit 1: `host.py:132`, `:677`; the flush: `:346`); the counted
  price (`budget.py:136-145`; `budget-checks.jsonl` holds the row with 10.0: `:185-186`); `account.py`'s paragraph
  (`account.py:46-60`); the tests line (the `test_r91_f5_*` tests are in section 4d, under round 4's sub-heading).
- The two routes sentence: the two route names, the two 200 replies, the date and the four field names equal
  `B/lead/live-billing-v2.out`; no value of a field.
- `host.py`: the module docstring's commands against `main()` (it leaves out `pull-light`, which is no false
  sentence), the mapping table against `record_of()`, the 255 s of `orphan()`'s docstring (5+10+20+40+60 and 12 × 10),
  `price_allowed`'s docstring, `pods_listing`'s. The two sentences that name the 24 Nov create use the phrase.
- `budget.py`: the R-91 paragraph, the counted price paragraph, the two routes sentence ("this file does not call
  them": M, no code string names them), `caps_by_pod_id` (but for row 2), `list_pods`, `counted_price`,
  `counts_as_running`.
- `account.py` (unchanged in round 5): its docstring against its 60 lines; the error text of a failed GraphQL call
  does not reach `account-latest.json` (`:39`, `:52`).
- `KIT/RULES-78B.md:173-177` and `rules_78b.py:967-972` (not in this item's list, but round 5 changed them): true
  by the probe of section 1.

Outside this item and older than this change (noted once, no finding): `KIT/RULES-78B.md:23` says the rules spec
holds 103 mutants; it held 253 at HEAD and holds 256 now.

## 7. Findings

| ID | Severity | Where | What | Evidence | Fix |
|---|---|---|---|---|---|
| VY-1 | minor (a hit of R-94's rule in its letter; older than round 5; the lead's decision) | `KIT/tests/test_gated_78b.py:1400`, `:1415`, `:1630`, `:1669`; `KIT/README.md:166` | R-94 point 6 names the spend limit among the account's figures and says "No kit file may hold a figure of the account". The tests' fake GraphQL reply is `{"clientBalance": 12.5, "currentSpendPerHr": 1.79, "spendLimit": 80}`, and two asserts repeat it. 80 is the account's spend limit of 28 Nov. The balance and the rate of the fake are made up; the limit is not. So README.md:166's "(R-94: no kit file holds a figure of the account)" is not true in its letter. The value came with the R-91 build (it is in round 3's snapshot and not at HEAD), before the limit was measured; round 5 did not touch these lines, and the fixer's grep (F5.5) lists the balance, the rate and the billing mode, not the limit. I: 80 reads like the platform's default limit, so nothing private is shown; I could not check that without the network. | M: `grep -rnIiE 'limit[^a-z0-9]{0,12}80\b'` over the kit: these 4 lines only. M: `B/lead/live-billing-v2.out` line 5 (`'limit': 80`). M: `git show 5469c6a:…/test_gated_78b.py` has no `spendLimit`; `B/lead/round3-snapshot` has the 4 lines. | Put another number in the four lines (for example 55; the two fakes and the two asserts), and add the limit's value to the merge grep. Or the lead records that a made-up reply's value that equals the limit is not "a figure of the account". |
| VY-2 | nit | `KIT/tests/test_gated_78b.py:2516-2549` (code: `KIT/host.py:346`; docstring `:336-338`) | The flush is held for a stop that is confirmed (round 4) and for one that v2 accepts and never confirms (round 5, as R-94 point 1 decided). It is not held for a stop whose ACTION v2 refuses: a pod in `ERROR` answers 409, the kit makes 5 tries (135 s of sleeps) and 12 reads (120 s). That is the 255 s case that `orphan()`'s docstring gives as the reason for the flush. In RX-7's test the `ERROR` pod is the last one, so its flush cannot be seen. A change that flushes a line only when its stop action was accepted passes all 900 tests. | M: `VY-m-h2` survived the gated command (424) and the whole folder (900). M: my probe test passes on the kit's code and fails under the mutant (`S/out/probe-y.json`). | One more test (or `test_vy_probe_h2_…` from `S/probe/test_vy_probe.py.txt`): the `ERROR` pod first, five 409 replies, and its line (status 409, 5 attempts, `confirmed` false) in the file when the next pod's action arrives. Mutant: `VY-m-h2` (`S/vy-gated.json`). |
| VY-3 | nit | `KIT/tests/test_gated_78b.py:780`, `:2328` | VX-5's pattern is left at two other reads of `price-guard-stop.json`: `read_text()` with no `exists()` assert before it. R-94 point 4 named the one test at `T:2420`, and that one is fixed. A mutant that leaves the file out for a missing or null price is killed at `T:780` by `FileNotFoundError` raised through the test body (a FAILED test, no ERROR line, so the runner counts it), not by an assert. No kit-spec mutant I ran is killed that way. | M: `S/out/teeth-y-gated.json`: `VY-m-h3`, `where` `…:780`, `E   FileNotFoundError: [Errno 2] No such file or directory`. R: `T:780`, `T:2328`. | The same one-line assert before each of the two reads. |
| VY-4 | nit | `KIT/budget.py:82-84`; `KIT/README.md:130-131` (R-94's own sentence); `T:2615` | The new docstring sentence and the README clause say more than the code does. When one pod id is recorded in two kit folders and BOTH caps have no zone, `caps_by_pod_id()` does not raise (two times without a zone compare). For a `RUNNING` pod the guard still ends with a traceback and exit 1, but from `hours_left`, as for a single record. For an `EXITED` pod it answers 0, allowed. So "for a stopped pod too" holds only when exactly one cap has no zone or one cap is not a time. No money effect: a stopped pod is not counted, and a counted pod still refuses. The test's 8 cases have one bad cap each. Not reachable with today's records (the re-verifier's scan of round 4: 0 caps without a zone). | M: `S/out/probe-y.json` (`test_vy_probe_both_caps`: no raise from `caps_by_pod_id()`; `main()` raises `TypeError` for `RUNNING`, returns 0 for `EXITED`). M: `S/out/proc-probe.txt`: "BOTH caps without a zone": exit 1 (`RUNNING`), exit 0 (`EXITED`). | In the docstring: "if exactly one of them has no zone, or one is not a time, the comparison raises …; two caps without a zone compare, and only a counted pod then refuses (in hours_left)". The README clause is the lead's wording: leave it, or add "(two caps without a zone: only a counted pod refuses)". |
| VY-5 | nit (in part the fixer said it: F5.1, the row of point 7) | `KIT/tests/test_gated_78b.py:2891-2934` | The new documents test holds less than its name and its docstring say. (a) "the kit holds no figure of the account": it holds that the README's sentences on the two routes have no digit and that no value follows a field name in five files. A balance written into `budget.py`'s docstring away from a field name passes all 900 tests, and so does VY-1's value. (b) "no kit file names the folder, the kit or the host that made it": it holds only that each "24 Nov" is inside the phrase. The very words that point 7 removed ("another kit of this project") can come back after the phrase and all 900 tests pass. A test cannot name the figures or the names without holding them, so part of this is a limit of any test. | M: `VY-m-d2` and `VY-m-d3` survived the gated command (424) and the whole folder (900). M: `VY-m-d1` (a figure next to a field name in the README) is killed at `T:2914`. | Cheap and without a name or a figure in the test: (1) apply the "no digit but a date, a time or a status code" rule also to the three docstring sentences on the two routes (`budget.py:16-19`, `host.py:47-49`, `account.py:8-10`); (2) assert that no kit text file holds "another kit of this project" (built from two parts, as `date` is at `T:2922`); (3) say in the test's docstring what it does not hold. Or keep the grep of section 5 as the merge check and reword the docstring only. |
| VY-6 | nit | `KIT/tests/test_rules_78b.py:814-823` (code: `KIT/rules_78b.py:974-978`; text: `:969-972`, `KIT/RULES-78B.md:175-176`) | The size from which the guard refuses as too large is held only to a factor of 10. The docstring and RULES-78B.md say "1e26 or more". The tests have 1e25 (an answer) and 1e26 (a refusal) for the balance, and 2.1e25 and 1.85e26 for cap × price. A rule that refuses from 5e25 passes all 900 tests. The code's edge is exactly 1e26 (9.999999999999999e25 answers). No kit code calls `launch_allowed`, so nothing depends on the edge at run time. | M: `VY-m-r6` survived the rules command (72) and the whole folder (900). M: `S/out/probe-launch.json`, `edge`. | One line in test 10: `assert outcome(9.99e25, 1) is True and outcome(1.0, 9.99e25, price=1.0) is False`. Or leave it: the edge comes from `decimal`'s default precision (28 digits), not from a kit constant. |
| VY-7 | nit (HEAD's words, not round 5's; listed because item 6 asks for every stale sentence) | `KIT/budget.py:1-2`, `:30`, `:73`, `:122` | Four inherited sentences in `budget.py`'s docstrings are stale against the code: the header ("for the Gate B kit … its rule unchanged"), "gateb_rules.PLANNING_PRICE_USD" (the module is `stage1_rules`; the kit has no `gateb_rules.py`), `kit_folders()` ("tmp/family-probe-*": `KITS_GLOB` has three patterns), `hours_left()` ("a RUNNING pod's": since R-91 every counted pod). `budget.py`'s docstring was in rounds 4's and 5's owned sets. | R: the four lines; `KIT/budget.py:37`, `:41`, `:58`, `:164-166`. M: `git show 5469c6a:runkit/stage1-78b/budget.py` has the four sentences; `ls KIT`: no `gateb_rules.py`. | Reword the four (docstrings only), or the lead records them as inherited text of the stage-1 kit's file. |

## 8. Commands run, with exit status

`PY`, `SB` as in the first brief. `date -u` ran in its own command before each time written here.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the first brief, the round-3 brief with R-93 and R-94, the re-verifier's report, the fixer's "Fix round 4" and "Fix round 5" read; `git -C WS rev-parse HEAD`, `status --short --ignored`, `diff --stat`; 14 hashes; the 9 hashes of `F5/before` | 0 | HEAD 5469c6a; 13 modified, 1 new; WS equals F5.6; `F5/before` equals F4.6 |
| 2 | `cp -pR WS S/C`; `rm S/C/.git`; the report's skeleton written | 0 | |
| 3 | my own `diff -u` of the 7 changed text files against `F5/before` (`S/out/r5-*.diff`) | 0 (`diff` 1: the files differ) | 254 changed lines read (the fixer's count too) |
| 4 | `SB PY -B -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short runkit/stage1-78b/tests` (in C) | 0 | 900 passed, 64 s |
| 5 | the same on `runkit/stage1-olmo/tests` | 0 | 762 passed, 40 s |
| 6 | `python3 -I S/scripts/check_specs.py KIT` | 0 | 300, 256, 151, 292; 0 problems |
| 7 | `SB PY -B S/scripts/teeth_y.py gated C … KIT <4 ids>`; `… rules … KIT <5 ids>` | 0, 0 | how 9 kit mutants are killed; baselines 424 and 72 passed |
| 8 | `python3 -I S/scripts/make_y_mutants.py KIT S` | 0 | 6 + 10 mutants, 0 problems |
| 9 | `SB PY -B S/scripts/run_y.py rules C … S/vy-rules.json ALL` | 1 (the runner's 1: a survivor) | 5 killed, 1 survived; baseline 0 |
| 10 | `SB PY -B S/scripts/teeth_y.py rules C … S/vy-rules.json <5 ids>` | 0 | 5 asserts |
| 11 | `SB PY -B S/scripts/run_y.py gated C … S/vy-gated.json <5 ids>` × 2, one after the other | 1, 1 | 7 killed, 3 survived; baselines 0; 100 s and 114 s |
| 12 | `SB PY -B S/scripts/teeth_y.py gated C … S/vy-gated.json <7 ids>` | 0 | 4 asserts, 2 `pytest.raises`, 1 `FileNotFoundError` (VY-3); 120 s |
| 13 | `SB PY -B S/scripts/run_y.py kit C … S/vy-gated.json <3 ids>` (the whole tests folder) | 1 | 3 survived; baseline 900 passed; 4 min 21 s |
| 14 | `SB PY -B S/scripts/probe_y.py C … S/probe/test_vy_probe.py.txt S/vy-gated.json test_vy_probe_h2=VY-m-h2-… test_vy_probe_both_caps` | 0 | section 3; VY-4 |
| 15 | `python3 -I S/scripts/ast_cmp.py` on 5 Python files against `F5/before`; an inline comparison of the two specs with `F5/before` | 0 | section 2 |
| 16 | `grep -rnI…` over the kit for the figures and the names (4 commands); `B/lead/live-billing-v2.out` and `live-read-v2-ws.out` read (lines with an env word skipped); `git show 5469c6a:…` for three older texts (read only) | 0 | section 5; VY-1, VY-7 |
| 17 | `SB PY -B -I S/scripts/probe_launch.py KIT` | 0 | 636,056 combinations; section 1 |
| 18 | `SB bash S/scripts/proc_probe.sh S PY` (12 runs of `budget.py check` as `__main__` in a scratch kit copy, `urlopen` faked, a synthetic key; the copy deleted) | 0 | section 1; VY-4 |
| 19 | 18 single-test pytest runs; test 10 and 10b alone | 18 × 0; 0 | each new or changed test passes alone |
| 20 | `SB PY -B S/scripts/run_y.py rules C … <the earlier verifier's two spec files> ALL` | 0, 0 | 6 killed |
| 21 | `SB PY -B S/scripts/run_y.py rules C … KIT <85, 85, 86 ids>` (3 commands) | 0, 0, 0 | **256 killed**; baselines 0; 40 s (the first; the others not timed) |
| 22 | `SB PY -B S/scripts/run_y.py gated C … KIT <10 ids>` | 0 | **10 killed**; baseline 0; 3 min 14 s |
| 23 | `SB PY -B -I …/rp_api_inventory.py runkit/stage1-78b --scope rest --json` (in C) | 0 | section 4 |
| 24 | `SB PY -B S/scripts/run_y.py kit C … S/vy-rules.json VY-m-r6-…` | 1 | survived; baseline 900 passed |
| 25 | `SB PY -B -m pytest … scripts/scale78b/tests` (in C) | 0 | 734 passed, 58 skipped, 74 s |
| 26 | WS checked again (`git status`: 14 lines; HEAD; one hash over `runkit/` equal to C's; the file lists equal; no `__pycache__`; the 9 hashes); `S/mut` and `S/C` deleted | 0 | `S` keeps `scripts/`, `probe/`, `out/` and the two spec files |

Mutation rule used: a kill is pytest exit 1 with a FAILED line and no ERROR line; exit 0 is survived; anything else is
invalid. No run was invalid and none timed out. Every baseline used the same command as its mutants. Two of my first
tries were faulty commands and gave no result (a `grep --include` pattern that zsh expanded; a pipe to `tail` that hid
a runner's exit code, read from the report file instead).

## 9. Not done, and limits

- The whole gated spec (300) and the runner and scorer specs on round 5's bytes: not run by me (R-94: the lead's run
  after the merge). I ran 10 of 300 gated mutants and all 256 rules mutants. 5 runner and 41 scorer mutants are in
  `rules_78b.py`; their lines are outside `launch_allowed` (M: each find text occurs once), and I did not run them.
- 58 tests of `scripts/scale78b/tests` skip in my copy (data that only the main checkout holds), as in round 4.
- VY-1's "it reads like the platform's default limit" is an inference; I made no network call to check it.
- My mutants are single changes of right code or right text. The four survivors show what the tests would let
  pass; they do not show a defect.
- I did not open the 24 Nov create's folder or the other worktree. The names I looked for are those that
  rp-verify3-regress.md prints.
- Nothing here was checked against the live API. Not provable here, as before: a real create, stop and SSH; `cost`
  in a live 201 reply of this kit; a real second page; the in-pod stop on a v2-created pod.
