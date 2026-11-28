# Fix brief, round 3: close the last findings on the R-91 change (lead: General Implementation XII, 28 Nov 2026)

## Where things stand
The R-91 build (RunPod REST v1 to REST v2 in `runkit/stage1-78b/`) went through two fix rounds. The last
re-verification says VERIFIED_WITH_MINOR: the code is right, and some rules have no test. Read these first:
- `B/reports/rp-verify.md`: its last section (re-verification 2) has RX-1 to RX-8, RW-5 and RV-10, each with a fix.
- The verifier's mutant texts: `B/reports/rp-verify-scratch/r2/my-mutants-r2.json` (Z01-Z06, H09, H27, H45 and the
  others), `B/reports/rp-verify-scratch/r1/my-mutants-r1.json`.
- `B/reports/rp-build.md`: F1.1 (the proposed words for RV-10), F2.4 and F2.6 (open points and run commands).
- `B/lead/rp-build-brief.md`: the paths, the rules and ruling R-91. **All of its "Paths and rules" apply here
  unchanged**: no network, pod, spend, install, download, agent, git state change, commit or message; WS is your
  worktree; never print or save a pod's env or a token; `date -u` in its own command before writing a time; every
  command in the foreground and under 10 minutes; tag claims M, R, E or I.

B = /private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78
WS = B/ws-rp (its working tree holds the round 1 and 2 changes; build on them). Report: `B/reports/rp-fix3.md`
(skeleton first, then update it after each item). Scratch: `B/reports/rp-fix3-scratch/`.

## Live facts (M: the lead, 28 Nov 2026 08:55-08:56 UTC, read-only calls through WS's code)
The output files are `B/lead/live-read-v2-ws.out` and `B/lead/live-catalog-v2.out`.
- `GET /v2/pods?includeClusterPods=true&limit=100`: 200, `{"pagination": {"hasNextPage": false, "nextCursor": null},
  "pods": [...]}` with one pod. **`includeClusterPods=true` is accepted** (open point 2 closed). `limit=1` also gives
  200 and one pod. The account has one pod, so a real second page is still not seen.
- That pod, the stopped canary: status `EXITED`, `cost` 2.19 (a float), `runtime` null, `ssh` with the keys `direct`
  and `proxy`, `mounts` with the key `persistent`. `record_of()` gives the expected record.
- `GET /v2/pods/doesnotexist000`: 404, error fields `title`, `status`, `detail`.
- `GET /v2/catalog/gpus?include=AVAILABILITY&product=POD`: `NVIDIA A100-SXM4-80GB` price `{"community": 1.39,
  "secure": 2.19}`. So v2's `cost` on a stopped pod is its hourly price (the catalog's secure price), not the
  current billing rate. I: a create reply's `cost` will be 2.19, not 0.
- `budget.projection()`: balance 9.41, nothing running, committed 0.

## The lead's decisions (ruling R-92; it closes R-91)
1. **RV-10.** The change to `tests/test_stage1_runkit.py` (`ADAPTED_BY_R91` and the `KITS_GLOB`/`LOCK_NAME` line
   check) is ACCEPTED. Correct the out-of-date statements: `tests/test_pp10_guard.py:131` and the `note` in
   `COPY-MANIFEST.json`, with F1.1's proposed words (no test or code holds that file's hash: the verifier measured
   this; check it again before you edit), and `tests/test_rules_78b.py:814` (see 2).
2. **RX-1.**
   (a) In `tests/test_rules_78b.py`, `test_11_cross_kit_counting`: the 7-8B working copy (`s78`) gets THIS kit's
   `budget.py`, not the stage-1 kit's. Keep the part where the stage-1 kit's copy (`b1`) finds the 7-8B pod, since that
   is the frozen kit's guard seeing this kit's pods, and say so in the comment. Keep every assertion on
   `R.WORKING_COPY_PREFIX`, `R.LOCK_NAME` and the `KITS_GLOB` patterns.
   (b) Add RX-1's test to section 4d of `tests/test_gated_78b.py`, as the verifier wrote it, with mutants Z01-Z03.
3. **RX-2 to RX-6:** as the verifier wrote them, each with its test and its mutant (Z04, Z06, H09, H27, H45).
4. **RX-7.**
   - Add the README sentence: the orphan check cannot stop a pod in ERROR either; read `confirmed` in
     `orphans.jsonl`, not the exit text.
   - Make the two orphan exits say what happened. The `SystemExit` texts in `reconcile()` and `create()` (the
     "it was stopped (orphans.jsonl)" lines) state whether every stop was confirmed, for example "stop confirmed for
     1 of 2". No other behavior changes.
   - Add a test where a stop is not confirmed and the exit text shows it, plus a mutant.
5. **RW-5: choice A.**
   - `price_allowed` also refuses a price that is not above 0 (`price > 0`), so the price guard and
     `budget.counted_price` share one rule. The live `cost` above is the reason.
   - Update the docstring and the comment at the guard.
   - Tests: a create whose reply has cost 0, 0.0, -1 or -0.01 stops the pod at once and writes
     `price-guard-stop.json`.
   - Mutant: drop the `> 0`.
6. **Open point 2 is closed by measurement.** Where README.md or host.py says that a first live run will show
   whether v2 takes `includeClusterPods`, say instead that it was measured on 28 Nov 2026 (200).
7. **RX-8: do not run the whole gated spec.** The lead runs all nine specs after the merge, as a background job.
   - Run your new mutants: all must be killed, none invalid, with the baseline on the same command.
   - Also run every existing gated mutant whose find text lies in a line you changed. Re-target any whose find text
     no longer occurs exactly once, keep the same mutation, and note it.
   - If you change `tests/test_rules_78b.py`, also run the rules spec's mutants (`tests/run_mutants_78b.py`) whose
     find text names budget, `KITS_GLOB`, `LOCK_NAME` or `WORKING_COPY_PREFIX`, in shards under 10 minutes.
8. **Leave as they are.** The lead records these as known limits:
   - open point 4 (ERROR counts at the 15 h fallback);
   - open point 6 (error texts are dropped);
   - open point 7 (a second stop gets 409, then 5 tries);
   - open point 8 (no `startSsh`);
   - BW-1 stays.

## Owned files (runkit/stage1-78b/)
- `host.py`, `README.md`, `tests/test_gated_78b.py`, `tests/mutation_spec_gated_78b.json`,
  `tests/test_rules_78b.py`, `tests/test_pp10_guard.py` and `COPY-MANIFEST.json`.
- `budget.py` and `account.py` only if a new test shows a fault in them. Report it if so.
- Nothing else. `runkit/stage1-olmo/` stays frozen.

## Acceptance
- **Suites.** The 7-8B kit suite passes under the network-deny sandbox (825 before; give the count after). The
  stage-1 kit's suite is 762, unchanged.
- **Mutants.** Every new mutant is killed and none is invalid. Each targeted re-run is killed. Give the ids, plus the
  lead's full-run commands if they changed.
- **Scanner.** `rp_api_inventory.py runkit/stage1-78b --scope rest` on WS shows 0 REST v1 call sites in live code.
- **Report.** For each item: done, partial or not done, with R: path:line and test names. Also: every file changed
  with its SHA-256; the commands run with their exit status; open points; and anything you disagree with in these
  decisions, with evidence.

## Round 4: the lead's decisions on the round-3 verifiers' findings (ruling R-93; 28 Nov 2026 11:03 UTC)
This section binds the round-4 fixer and the re-verifier. It overrides "fix every finding" in the fixer's prompt
where the two differ. The findings are in `B/reports/rp-verify3-money.md` (VM-*), `B/reports/rp-verify3-regress.md`
(VR-*) and `B/reports/rp-verify3-tests.md` (VT-*). Give each new mutant an id that starts with `R93-m-`.

### New live fact (M: the lead, 28 Nov 2026 11:02 UTC, GET only, `B/lead/live-billing-v2.out`)
- `GET /v2/billing/balance`: 200, `{"balanceAmount": 9.367155366 (a float), "billingMode": "PREPAID"}`.
- The kit's GraphQL balance at the same time: 9.37.
- `GET /v2/account/limits`: 200, `{"spendRate": {"current": 0.021, "limit": 80}, "serverlessWorkers": {"limit": 10}}`.
- So VR-1 is right: REST v2 has a balance route.

### Fix (each with a test and, for a rule, a mutant)
1. **VR-1.** Reword the six lines. The kit keeps the GraphQL balance (R-91: it works, and it is the tested path of
   the guard). REST v2's `GET /v2/billing/balance` and `GET /v2/account/limits` were measured on 28 Nov 2026 (the
   values above) and are the fallback if GraphQL stops working. The kit does not call them. For the keep-v1 markers,
   use a short reason, for example `rp-migrate: keep-v1 (GraphQL balance kept by R-91; REST v2's /billing/balance
   measured 28 Nov 2026 as the fallback)`. No code path changes.
2. **VR-4: reword only.** Make no change to `ssh_address()`. A stopped pod keeps its last address in the records, as
   the account's v1 records did (an EXITED `pod-latest.json` with a text `publicIp`, 24 Nov). The connection then
   fails in its 15 s timeout. Say in the two sentences what the v2 file says and what the 24 Nov trace showed.
3. **VR-5 and VM-7.** Use VR-5's words.
4. **VR-6, VR-7 and VR-8.** As the verifier wrote them. For VR-7, check again that no test or code holds
   `COPY-MANIFEST.json`'s hash. VR-8's mutant list also gets the `R93-m-*` ids.
5. **VR-9.** Add the lock test and its two mutants (a shared lock; no lock).
   - Also check the GraphQL query's three field names in an existing account.py test, with one mutant.
   - The lock test runs in a working copy under the test's own temporary folder, never on the real repository's
     `tmp/`.
6. **VR-10 and VM-1.** In `rules_78b.finite()`, catch `OverflowError` and raise `Refused`. Then:
   - `price_allowed(10**400)` and `price_allowed(-10**400)` give False;
   - `launch_allowed(10**400, 1)` refuses;
   - test both, and add one mutant that drops the catch.
   You may edit `finite()` and `price_allowed()` in `rules_78b.py`.
7. **VM-4.** As the verifier wrote it: tests (a) and (b), with mutants VH1, VH2 and VH30.
8. **VM-5.** Flush `orphans.jsonl` after each line; the file's content and line order stay the same. Add a test in
   which the fake's second stop action reads `orphans.jsonl` and finds the first pod's line, and a mutant that drops
   the flush.
9. **VM-8.** When one pod id is recorded in two kit folders, `budget.py` keeps the later cap. Add one test and one
   mutant. `budget.py` is in your owned set for this fix and for VR-1's comment lines.
10. **VT-\*.** Fix every major and minor finding, and every cheap nit, as the verifier wrote it. If a fix conflicts
    with a decision in this section, do not make it; say why.

### Do not fix in this round (the lead records each as a known limit; no code or doc change)
- **VR-2 and VM-3: the planning price.** The planning price is $1.85/h and the plan rate is $1.79/h; the live price
  is $2.19/h. These are money rules the user set, and the lead has put the change to the user. Do not change
  `PLANNING_PRICE_USD`, `RATE_USD` or README.md:128.
- **VR-3 and VM-6: the in-pod stop timer's routes.** This covers `POD_TIMER_STOP_COMMANDS` and the start command's
  v1 fallback. R-91 point 3 (the same env, the same start command) holds for this round, and the lead has put a v2
  route for the timer to the user as the next round. Make no change to `host.create`'s env or start command, and none
  in `experiments/durability/`.
- **VR-11: the create-failed log line.** `launch.py` drops host.py's stderr there. Leave it: `launch.py` is outside
  the owned set, and README already says to read `orphans.jsonl`.
- **VM-2: a positive price under about $0.00034/h counts as $0.** Leave it: no real reply has that form, and the three
  rules agree.

### Checks for round 4
- **Suites.** Run the 7-8B suite and the stage-1 kit's suite under the network-deny sandbox, and give both counts.
- **Mutants.**
  - Run every new mutant. Also run every existing mutant whose find text lies in a line you changed. The baseline
    uses the same command.
  - Re-target any mutant whose find text no longer occurs exactly once, keep its mutation, and note it.
  - Do not run whole specs: the lead does that after the merge.
- **Timeouts.** The lead's check run is loading the Mac. A timeout is an invalid run; re-run it alone.
- **Report.** Every changed file with its SHA-256.

## Round 5: the lead's decisions on the re-verifier's findings (ruling R-94; 28 Nov 2026 13:20 UTC)

The re-verifier of round 4 (`reports/rp-verify3-reverify.md`) gave VERIFIED_WITH_MINOR: VX-1 (minor; the lead's own
step) and VX-2 to VX-8 (nits). Round 4's code changes are within R-93 (the lead's review: no change to the planning
price, `host.create`'s env or start command, `launch.py`, `experiments/`, `scripts/` or `runkit/stage1-olmo/`). These
decisions bind the fixer and the re-verifier of round 5. Where this section and "fix every finding" differ, this
section wins. New mutant ids start with `R94-m-`. Every decision of R-92 and R-93 holds.

### Fix in this round
1. **VX-2.** Hold the flush for a stop that is NOT confirmed: make the first pod's stop unconfirmed (the fake's
   `after_stop` hook) and assert that its line, with `"confirmed": false`, is in `orphans.jsonl` when the second
   pod's stop action arrives. Add the re-verifier's mutant (flush only a confirmed stop's line) as an `R94-m-` id.
2. **VX-3.** Add a pod to VM-8's test whose two caps have different UTC offsets (for example `...T09:00:00+00:00`
   and `...T10:30:00+05:00`), in both folder orders, so the caps are compared as times. Add the re-verifier's
   mutant (caps compared as text).
3. **VX-4: keep the refusal.** When one pod id is recorded in two kit folders and one of its caps cannot be read as a
   time with a zone, `caps_by_pod_id()` raises and `budget.py` refuses. That is the safe side, and no record of today
   has that form. Make no code change for it. Hold it:
   - one test: such a pair of records makes `budget.py check` refuse (non-zero exit), for a `RUNNING` pod and for an
     `EXITED` pod;
   - one docstring sentence in `caps_by_pod_id()`;
   - one clause in README.md (see 6).
4. **VX-5.** Assert that `price-guard-stop.json` exists before the test reads it.
5. **VX-8.** `rules_78b.launch_allowed` must raise `Refused`, never `decimal.InvalidOperation`, for a finite number
   of 1e26 or more as the balance, the cap or the price. Make the narrowest change: catch `decimal.InvalidOperation`
   inside `launch_allowed` and raise `Refused`. Do not change `cents()` or what any other function returns. Add
   1e26, 1e30 and `10**308` for each of the three arguments to test 10's lines, and one `R94-m-rules-` mutant that
   drops the catch. List every other function whose docstring says it never raises but can raise
   `decimal.InvalidOperation`; do not change them.
6. **VX-6 and VX-7: README.md, "Money" and "The RunPod API".**
   - The heading and its lines say three rules changed, by R-91, R-92 and R-93. Add: "R-93: a pod id recorded in two
     kit folders counts to the later of its caps; if one of those caps is not a time with a zone, the guard refuses."
   - Drop every figure of the account (the balance, the billing mode's value, the spend rate and the spend limit).
     Keep the two route names, the 200 replies, the date, and the field names (`balanceAmount`, `billingMode`,
     `spendRate.current`, `spendRate.limit`). In `budget.py`'s docstring, remove the pointer "README.md, "The RunPod
     API", has the values". No kit file may hold a figure of the account.
7. **The lead's own review: the 24 Nov create.** README.md says "a live create of 24 Nov 2026 (another kit of this
   project, over REST v2)". Write "the account's last create (24 Nov 2026, over REST v2)" there, and use the same
   words where host.py's docstrings name the 24 Nov trace. No kit file may name or point to the folder, worktree, kit
   or host that made that create.

### Do not change in this round
Everything R-93's "Do not fix" list names (the planning price, the in-pod timer's routes, `launch.py`, VM-2), and
`ssh_address()`'s rule (R-93, VR-4).

### Checks for round 5
- Run the 7-8B suite and the stage-1 kit's suite under the network-deny sandbox; give both counts.
- Run every new mutant, and every existing mutant whose find text lies in a line you changed; the baseline uses the
  same command. Re-target any find text that no longer occurs exactly once (keep the mutation; note it). Do not run
  whole specs: the lead runs them after the merge.
- The Mac is not loaded now. A timeout is still an invalid run; re-run it alone.
- Report every changed file with its SHA-256.

## Round 7: the lead's decisions on the round-6 re-verifier's findings (ruling R-95; 28 Nov 2026 15:44 UTC)

Round 5's re-verifier (`reports/rp-verify5.md`) gave VERIFIED_WITH_MINOR: VY-1 (minor) and VY-2 to VY-7 (nits). Fix
round 6 fixed all seven and changed no code line. Round 6's re-verifier (`reports/rp-verify6.md`) gave
VERIFIED_WITH_MINOR: five nits (VZ-1 to VZ-5) and no code defect. These decisions bind the fixer of round 7. Where
this section and "fix every finding" differ, this section wins. New mutant ids start with `R95-m-`; new tests are
named `test_r91_f7_*`. Every decision of R-92, R-93 and R-94 holds.

**The adversarial loop closes with this round.** Round 7 changes no code line. It is checked by the fixer's own runs,
by the lead's review of the whole diff, and by the lead's full check run on the merged bytes (every suite, and every
mutant of the nine specs). There is no re-verifier of round 7. The reason: the last two re-verifiers found no code
defect, and each of their findings was a test that could hold more or a sentence that could say more. That tail does
not end, and the full check run holds every test and every mutant.

### Fix in this round
1. **VZ-1.** One test that ends the series of flush tests: four pods of the host's name in one listing, one per kind
   of stop (confirmed; accepted and never confirmed; the action refused with 409 five times; no usable reply to the
   action or to any read). At each later pod's stop action, `orphans.jsonl` holds every earlier pod's whole line.
   Start from the re-verifier's probe (`reports/rp-verify6-scratch/probe/test_vz_probe.py.txt`). Add its mutant VZ-m-h1
   (`reports/rp-verify6-scratch/vz-gated.json`) as an `R95-m-` id. Run R93-m-vm5, R94-m-vx2 and R94-m-vy2 too: each
   must still be killed on an assert.
2. **VZ-2.** `host.py`, `Failure`'s docstring: name the third place it is built (in `create()`, with the fixed text
   "not a created pod"). Docstring only.
3. **VZ-3.** `budget.py`: `lock()`'s docstring and the comment on `CAP_FALLBACK_H`, as the re-verifier wrote them.
   Docstring and comment only.
4. **VZ-4.** README.md, "The RunPod API", the sentence on the tests: name `test_r91_f2_*` and this round's
   `test_r91_f7_*`. Name `R95-m-*` wherever the README lists the mutant id families.
5. **VZ-5.** Every sentence on caps without a zone must be true in the three cases the re-verifiers named:
   - (a) one of two caps for one pod id has no zone or is not a time: `caps_by_pod_id()` raises, and the guard
     refuses for a counted pod and for a stopped pod;
   - (b) both caps have no zone: they compare, and the guard refuses only for a counted pod (in `hours_left`);
   - (c) a cap without a zone in a host folder that also holds a `cap-override.json`: the override's comparison
     raises, and the guard refuses for a stopped pod too.
   Put the full statement in `caps_by_pod_id()`'s docstring. In README.md, keep R-94's R-93 sentence word for word.
   Replace round 6's bracket after it with a short bracket that is true in all three cases, or with a pointer to
   `caps_by_pod_id()`'s docstring. Update the test docstring at T:2704 and the asserts at T:3082-3084 to match.
   Hold case (c) with one test, as the VX-4 test holds (a): `RUNNING` and `EXITED`, one folder and two;
   `caps_by_pod_id()` or the check raises; `budget.main()` check gives no answer (never 0, never 3) and writes no
   `budget-checks.jsonl` line. Make no code change: the refusal in (c) is the safe side, as R-94 decided for VX-4.
6. **Stale counts.** RULES-78B.md's file table says the rules spec holds 103 mutants. It holds 257. The same table
   says `tests/test_rules_78b.py` has 36 tests. Check every count of tests or mutants in README.md and RULES-78B.md
   against the files (M), and correct each false count. If a test or a manifest pins RULES-78B.md's bytes, report it
   and leave that row unchanged.

### The lead's answers to the fixers' points (no change)
- F6.8 point 1: when both caps have no zone and the pod is stopped, the guard answers. That is right: a stopped pod is
  not counted, so its cap does not enter the projection. The stricter rule would be a code change. It is not made.
- F6.8 point 2: the bracket stays, in the corrected form of item 5.
- F6.8 point 3: the made-up "12.34 USD" in `R94-m-vy5-…`'s text is a test value, not a figure of the account. Keep it.
- F6.8 point 4: `limit=1` is a page size that the lead sent, not a figure of the account. Keep it. RULES-78B.md's
  "103" is item 6.
- F5 point 3: `InvalidOperation` stays imported inside `launch_allowed`. No code line changes in this round.
- Not in this round: everything R-93's "Do not fix" list names (the planning price, the in-pod timer's routes,
  `launch.py`, VM-2), and `ssh_address()`'s rule.

### Owned files (runkit/stage1-78b/)
- `README.md`
- `RULES-78B.md` (item 6's counts only)
- `budget.py` (docstrings and comments only)
- `host.py` (docstrings only)
- `tests/test_gated_78b.py`
- `tests/mutation_spec_gated_78b.json`

A change anywhere else is a defect. No code token may change in `budget.py` or `host.py`. Show this (M): compare the
syntax trees, without docstrings and comment tokens, against round 6's bytes. Copy those bytes before the first edit.

### Checks for round 7
- Run the 7-8B suite and the stage-1 kit's suite under the network-deny sandbox, and give both counts.
- Run these mutants, each with its baseline under the same command:
  - every new mutant;
  - the flush-line mutants (R93-m-vm5, R94-m-vx2, R94-m-vy2 and the new `R95-m-` one);
  - R94-m-vx4 and R94-m-vy4;
  - every existing mutant whose find text lies in a line you changed.
  Re-target any find text that no longer occurs exactly once: keep the mutation and note it.
- Check the specs: every find text occurs exactly once, no id twice, no no-op.
- Grep the kit. It must hold 0 figures of the account: no balance, spend rate or billing mode value, and no match for
  the spend-limit pattern `limit[^a-z0-9]{0,12}80\b`. It must hold 0 names or paths of the 24 Nov create, and every
  "24 Nov" must lie inside the phrase.
- Run the scanner with `--scope rest` on a copy: 0 REST v1 call sites in live code without a marker.
- Give every changed file with its SHA-256.
- Append "Fix round 7" (sections F7.0 on) to `reports/rp-fix3.md`.
