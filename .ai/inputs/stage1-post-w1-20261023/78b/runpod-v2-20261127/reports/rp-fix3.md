# rp-fix3: fix round 3 of the R-91 change (ruling R-92), report for General Implementation XII

Status: **DONE.** Started 2026-11-28 09:01 UTC, written 2026-11-28 09:34 UTC. One fixer, no sub-agent. Writes only in
`B/ws-rp` and under `B/reports/rp-fix3*`. No network call, pod, spend, install, download, commit or git state change.
No pod env and no token was printed or saved (the tests use synthetic canaries only).

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `F3` =
`B/reports/rp-fix3-scratch`. Line numbers are those of WS's final files (SHA-256 in section 5).

## 0. Summary

- Every decision of R-92 is **done** (1, 2a, 2b, 3, 4, 5, 6, 7). Decision 8 needs no change, and none was made.
- **Suites (M):** 7-8B kit **825 before, 848 after** (23 new cases); stage-1 kit **762**, unchanged. Both under the
  network-deny sandbox.
- **Mutants (M):** 15 new gated mutants (`R91F3-m-*`): **15 killed, 0 survived, 0 invalid** on the final files. 2
  earlier gated mutants on the changed price lines: 2 killed. No earlier mutant needed a new find text. The whole
  rules spec (253): 253 killed.
- **Scanner (M):** 0 REST v1 call sites in live code.
- **Code change:** `host.py` only (`price_allowed`, `orphan()`, a new `stops_text()`, the two orphan exit texts, the
  price guard's exit text, three docstrings). `budget.py` and `account.py` are byte-identical to round 2: no new test
  showed a fault in them.
- **One thing to know (section 7, point 1):** the lead's live catalog shows this GPU at $2.19/h secure; the kit plans
  at $1.85/h and records $1.79/h as the measured price. Not in this brief; the lead decides.

## 1. Decisions of R-92, one by one

| # | Decision | State | Evidence |
|---|---|---|---|
| 1 | RV-10: correct the out-of-date statements | **done** | R: `KIT/tests/test_pp10_guard.py:131-132`; `KIT/COPY-MANIFEST.json:7` (`note`); `KIT/tests/test_rules_78b.py:814-817` |
| 2a | RX-1: `test_11_cross_kit_counting` uses this kit's `budget.py` | **done** | R: `KIT/tests/test_rules_78b.py:814-851` |
| 2b | RX-1: test in section 4d, mutants Z01-Z03 | **done** | R: `KIT/tests/test_gated_78b.py:2070`; 3 mutants killed |
| 3 | RX-2 to RX-6: tests and mutants Z04, Z06, H09, H27, H45 | **done** | R: `:2029` (RX-2), `:1866` (RX-3), `:2127` (RX-4), `:1019-1050` (RX-5), `:2212` (RX-6); 5 mutants killed |
| 4 | RX-7: README sentence, exit texts, test, mutant | **done** | R: `KIT/README.md:200-204`; `KIT/host.py:321-346`, `:364`, `:423`; test `:2154`; 4 mutants killed |
| 5 | RW-5 choice A: `price > 0` | **done** | R: `KIT/host.py:368-380`, `:429`; tests `:746-750`, `:2285`, `:2302`; 3 mutants killed |
| 6 | Open point 2 closed: measured wording | **done, with a note** | R: `KIT/README.md:164`; `KIT/host.py:226-227` |
| 7 | RX-8: targeted mutant runs | **done** | section 3 |
| 8 | Left as they are (open points 4, 6, 7, 8; BW-1) | no change wanted, none made | |

### 1. RV-10
- **Checked again before the edit (M):** no test and no kit code holds the hash of `COPY-MANIFEST.json`,
  `tests/test_pp10_guard.py` or `tests/test_rules_78b.py`. `grep` over WS (without `.git` and `tmp/`) for the first 16
  hex digits of each file's SHA-256 finds them only in mutation-run reports under
  `.ai/inputs/stage1-post-w1-20261023/78b/build-round-20261105/` (the tree hashes of earlier runs: records of what
  those runs saw, not checks). The kit's tests read the manifest's `files` and `adapted_by_*` lists, never `note`.
  The 848-test suite passes with the three files changed.
- `test_pp10_guard.py:131`: "account.py is a script (since R-91 it reads the pods over REST v2 and is no longer the
  stage-1 kit's bytes)" (F1.1's words).
- `COPY-MANIFEST.json` `note`: after "the rest stay byte-identical (tests/test_kit_78b_shell.py checks)" now ",
  except budget.py and account.py (R-91, 27 Nov 2026: RunPod REST v2; ADAPTED_BY_R91 in
  tests/test_stage1_runkit.py)". One line of the file changed; it is written in the form it had
  (`json.dumps(indent=1)`, M: the old bytes came back from that call before the edit).
- `test_rules_78b.py:814`: the comment now says which file is in which folder (see 2a).
- The change to `tests/test_stage1_runkit.py` is the lead's to accept: that file is not changed in this round
  (SHA-256 3b2f5d6c…, as in round 2).

### 2a. RX-1 in `test_rules_78b.py`
- The 7-8B working copy `s78` gets `KIT/budget.py` and `KIT/stage1_rules.py`; the stage-1 folder gets the stage-1
  kit's two files (R: `:833-836`). The part where the stage-1 kit's copy `b1` finds the 7-8B pod is kept, and the
  comment says that this is the frozen kit's guard seeing this kit's pods.
- Every earlier assertion on `R.WORKING_COPY_PREFIX`, `R.LOCK_NAME` and the `KITS_GLOB` patterns is kept, word for
  word. Added: this kit's `budget.py` is not the stage-1 kit's text and holds the same `KITS_GLOB` and `LOCK_NAME`
  lines; the two copies' bytes differ; the caps of Gate B's and stage 1's pods as read by this kit's file;
  `b1.caps_by_pod_id() == caps` (both guards see the same three caps).
- **Teeth (M, `F3/teeth-test11.json`):** `test_11` fails under Z01 (the override ignored) and under Z03 (this kit's
  caps only) applied to `KIT/budget.py`. It passes under Z02: the test has no earlier override, and the gated test
  holds that case.
- The whole rules spec ran on the final files: 253 of 253 killed (section 3).

### 2b. RX-1 in section 4d
`test_r91_f3_a_pods_cap_is_the_later_of_its_record_and_its_override_over_every_kit_beside_this_one`
(R: `KIT/tests/test_gated_78b.py:2070`). The held clock, this kit's `budget.py` (the test first checks that the
working copy's file is `KIT/budget.py`'s bytes and not the stage-1 kit's). 12 pods:
- a cap 2 h ahead with no override (2 h); with an override 6 h ahead in the `Z` form and in the `+00:00` form (6 h
  each); with an earlier override, an equal one and a file without `stop_at_utc` (2 h each);
- a cap 20 h ahead with an override 40 h ahead (40 h);
- pods whose `pod.json` is in `gate-b-olmo` (4 h), `stage1-olmo` (5 h) and `family-probe-x` (3 h, an override at 9 h:
  9 h);
- a pod whose record is in `other-kit`, which is no kit (15 h), and a pod with no record (15 h).

The exact `caps_by_pod_id()` result, each row of the projection, the committed sum (108 h at the price) and the
guard's last allowed hour and first refused hour, for RUNNING at $1, PROVISIONING without a price ($10) and ERROR at
$2.50. Then an override written during the test counts at the next check only when it is later.

### 3. RX-2 to RX-6
- **RX-2 (Z04)**, added to BW-1's test (R: `:2029-2047`): intents in `gate-b-olmo` (3 h), in the other family's
  working copy `family-probe-s78-llama31-8b-0` (no cap: 15 h) and in `stage1-olmo` (5 h) are counted at $1.85/h; an
  intent in `stage1-olmo` with a `pod.json` beside it and one in `other-kit` are not. Committed 140.30 USD, with
  the guard's decision.
- **RX-3 (Z06)**, added to RW-2's test (R: `:1866-1880`): `hours_left` of a cap 15.5, 20, 40 and 100 h ahead is that
  number; a pod with a cap 20 h ahead counts 20 h and, after an override 40 h ahead, 40 h, with a price and without
  one, with the guard's decision. RX-1's test has the 40 h case too.
- **RX-4 (H09)**, a new test (R: `:2127`): three pods of the host's name on three pages (RUNNING, PROVISIONING,
  STARTING) among a pod of another name and a pod of the next suffix's name. Each of the three gets its stop action
  and its line in `orphans.jsonl`; the other two stay RUNNING.
- **RX-5 (H27)**, added to the create-body test (R: `:1017-1026`, `:1046-1049`; both families). The fake has a new
  hook, `at_create`, called when `POST /pods` arrives and before any reply (R: `:636-638`, `:646`, `:680-681`). At
  that moment `create-intent.json` is on disk and equal to the final file (its five keys, no env value), `pod.json`
  and `create-result.json` are not, and `budget.pending_intents` counts this host.
- **RX-6 (H45)**, a new test in four cases (R: `:2212`; a gateway's page, JSON that is cut, bytes that are not UTF-8,
  two documents). Each is a 200 reply: `api()` gives status 0 and the error's class name; the read refuses; the
  stop's tries go on (sleeps 5, 10, 10, 10; `stops.jsonl` written); the listing refuses; `budget.py check` exits
  with a code that is not 0 and not 3 and writes no log line; a create looks for its pod and stops it as an orphan.

### 4. RX-7
- **README** (R: `KIT/README.md:200-204`): the orphan check cannot stop a pod in ERROR either; what it writes; "Read
  `confirmed` in `orphans.jsonl`, not the exit text alone."
- **Code** (R: `KIT/host.py:321-346`): `orphan()` now returns its stop results (it returned nothing before; its two
  callers ignored the result). New `stops_text(stops)`. The two exits:
  - every stop confirmed: `…existed without pod.json: it was stopped: stop confirmed for 1 of 1 (orphans.jsonl)`;
  - otherwise: `…existed without pod.json: NOT every stop is confirmed: stop confirmed for 1 of 2 (orphans.jsonl)`;
  - the same two forms after `the create reply failed but the pod exists: `.
- **No other behavior changed (M):** the same tries, sleeps and reads, the same `orphans.jsonl` lines, the same new
  name suffix, exit by `SystemExit` with a text as before. Nothing in the kit reads these texts (M: `grep` for
  "it was stopped" finds `host.py` and `tests/test_gated_78b.py` only).
- **Test** (R: `:2154`): a RUNNING pod and a pod in ERROR of the host's name: "1 of 2", `confirmed` true and false in
  `orphans.jsonl`, 1 + 5 stop actions, 1 + 12 reads. A create whose reply fails (500) while the pod exists in ERROR:
  "0 of 1". `stops_text` by hand for 8 lists (only the value `True` counts as confirmed).
- **Earlier tests changed:** two regular expressions that matched the old text to its end (R: `:1193`, `:1553`).
  Three others match "…the pod exists: it was stopped", which the new text still begins with.
- 4 mutants (section 3).

### 5. RW-5, choice A
- `price_allowed` (R: `KIT/host.py:368-380`): `… and price > 0 and price <= MAX_PRICE`. The docstring, the module
  docstring (R: `:39-40`) and the comment at the guard (R: `:429`) say so. The guard's exit text is now "price X/h is
  missing, not finite, not above $0 or above $10.00/h; stop confirmed: …".
- Tests:
  - the create-time guard's own test has 5 more prices: 0, 0.0, -1, -0.01 (refused) and 0.01 (allowed), for both
    families (R: `:746-750`); a refused create is "list, create, action, read" and nothing between;
  - `test_r91_f3_a_create_whose_reply_has_a_price_that_is_not_above_zero_stops_the_pod_at_once` (R: `:2302`; 0, 0.0,
    -0.0, -1, -0.01): the exact exit text, one stop action, `price-guard-stop.json` with its three keys, the price
    and the confirmed stop; `pod.json` stays; no delete;
  - `test_r91_f3_the_price_guard_and_the_budget_share_one_rule_for_what_a_price_is` (R: `:2285`): for 34 values the
    guard allows exactly those that `budget.counted_price` counts as they are and that are at most $10.
- 3 mutants: `> 0` dropped; `>= 0`; `!= 0`.
- M (the lead's catalog output, `B/lead/live-catalog-v2.out`): the catalog itself uses 0 for "no price" (`NVIDIA
  A100-SXM4-40GB`: `"secure": 0`, `"secure": false`). I: this supports choice A.

### 6. Open point 2
**Note:** neither `README.md` nor `host.py` held a sentence that a first live run will show whether v2 takes
`includeClusterPods` (M: `grep -i` for "live", "will show", "first run", "not known" in both files; that sentence was
only in `B/reports/rp-build.md`, section 6 point 2). So there was nothing to replace. I added the measured fact where
the parameter is described: the README's call table (R: `KIT/README.md:164`) and `pods_listing()`'s docstring (R:
`KIT/host.py:226-227`): measured on 28 Nov 2026, 200 with `limit=100` and with `limit=1`; a real second page is not
seen yet (README).

### 7. RX-8
The whole gated spec was not run, as decided. What ran is in section 3.

## 2. Suites (M)

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, from WS.

| Suite | Before | After |
|---|---|---|
| `runkit/stage1-78b/tests` | 825 passed (132 s) | **848 passed** (112 s; `F3/suite-78b-final.out`) |
| `runkit/stage1-olmo/tests` | 762 (the verifier's and the builder's number) | **762 passed** (76 s; `F3/suite-stage1-final.out`) |

The 23 new cases: 10 in the create-time guard's test (5 prices, 2 families), 1 (RX-1), 1 (RX-4), 1 (RX-7), 4 (RX-6),
1 and 5 (RW-5). RX-2, RX-3 and RX-5 are in tests that existed.

## 3. Mutants (M)

Runner: the kit's own (`tests/run_mutants_gated_78b.py`, `tests/run_mutants_78b.py`), each shard under the sandbox,
the baseline first with the same command. A kill is exit 1 with a FAILED line and no ERROR line. All runs below are
on the final files: each report's tree hashes and spec hash equal the final bytes (M: a check over the 13 reports).

**The 15 new gated mutants** (`F3/mf3-final-00.json` to `-05.json`; 6 baselines, each exit 0, 372 passed):

| Id (`R91F3-m-…`) | File | Mutation | Verdict | First failing test |
|---|---|---|---|---|
| `rx1-cap-override-ignored` (Z01) | budget.py | the verifier's | killed | RW-2's test (the RX-3 part) |
| `rx1-earlier-override-replaces-the-cap` (Z02) | budget.py | the verifier's | killed | RX-1's test |
| `rx1-caps-of-this-kit-only` (Z03) | budget.py | the verifier's | killed | RX-1's test |
| `rx2-intents-of-this-kit-only` (Z04) | budget.py | the verifier's | killed | BW-1's test |
| `rx3-cap-above-the-fallback-counts-fifteen-hours` (Z06) | budget.py | the verifier's | killed | RW-2's test |
| `rx4-only-the-first-orphan-is-stopped` (H09) | host.py | the verifier's (`pods[:1]`), on this round's loop line | killed | RX-4's test |
| `rx5-intent-written-after-the-create-call` (H27) | host.py | the verifier's | killed | the create-body test |
| `rx6-a-200-reply-that-is-not-json-is-a-traceback` (H45) | host.py | the verifier's | killed | RX-6's test |
| `rx7-every-stop-counts-as-confirmed` | host.py | `confirmed = len(stops)` | killed | RX-7's test |
| `rx7-it-was-stopped-whatever-was-confirmed` | host.py | the text is always "it was stopped" | killed | RX-7's test |
| `rx7-reconcile-exit-ignores-its-stops` | host.py | reconcile's exit does not read its stops | killed | RX-7's test |
| `rx7-create-exit-ignores-its-stops` | host.py | create's exit does not read its stops | killed | RX-7's test |
| `rw5-a-price-not-above-zero-is-allowed` | host.py | `price > 0` dropped | killed | the create-time guard's test |
| `rw5-a-price-of-zero-is-allowed` | host.py | `price >= 0` | killed | the create-time guard's test |
| `rw5-a-negative-price-is-allowed` | host.py | `price != 0` | killed | the create-time guard's test |

**15 killed, 0 survived, 0 invalid.** Each entry's `killed_by` is the test the runner reported.

- **Teeth without `-x`** (`F3/teeth-f3.json`; the runner stops at the first failure): each mutant fails 1 to 36 cases
  and gives no ERROR line. Z01 and Z06 fail RX-1's test too; H09 fails RX-7's test too; the three `rw5` mutants fail
  all three price tests. The three `rw5` kills in the table come first from a one-line check of `price_allowed` in
  the guard's test; the create cases fail under them as well (33 to 36 cases).
- **Earlier gated mutants in a line this round changed** (`F3/touched_mutants.py`: the find text against a line diff
  of each changed file): **one**, `R91-m-price-guard-off` (`host.py:429`). Its find text is the line's first words,
  which I kept, so it is not re-targeted. Run again: killed. I also ran `R91-m-price-from-reply-v1-key` (the line
  above the guard, not changed): killed.
- **No earlier mutant was re-targeted.** M: every find text of the four specs occurs exactly once in its file and no
  id is twice (gated 275, rules 253, runner 151, scorer 292). The 260 earlier gated entries are unchanged (M: the
  script compares them with the file as it was).
- **Rules spec.** The brief asks for the mutants whose find text names budget, `KITS_GLOB`, `LOCK_NAME` or
  `WORKING_COPY_PREFIX`: that is one, `K1R-m-n-units-path-loose` (killed; `F3/rules-final-00.json`). The rules test
  file runs in 3 s, so I ran **the whole rules spec: 253 of 253 killed**, 6 baselines exit 0 with 72 passed
  (`F3/rules-all-00.json` to `-05.json`; 92 s).
- **Not run in this round:** the other 258 gated mutants on the final files (the lead's full run), and the runner
  and scorer specs (443 mutants; no file of theirs changed).

**The lead's full-run commands** are those of F2.6; only the count changed (gated 275; in shards of 14: shards 0 to
19):

```
sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/run_mutants_gated_78b.py $ROOT $OUT/gated $OUT/gated.json ALL
$PY -B B/reports/rp-build-scratch/run_shards.py $ROOT $OUT gated 14 FIRST LAST
```

## 4. Scanner (M)

`PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` on WS, under the sandbox:
exit 0 for the markdown and the `--json` form (`F3/scanner-fix3.md`, `F3/scanner-fix3.json`).
- **REST v1 hits in live code without a marker: 0. With a marker, outside tests: 0.**
- REST v1 hits in comments or documents: 20 (18 in round 2; the 2 new ones are in `tests/test_gated_78b.py`).
- Markers in `host.py`, `budget.py`, `account.py`: 12, 6, 8, as in round 2. None added or removed.
- Field-name hits outside the files with a marker: the same 13 lines in 8 files. The two in
  `tests/test_rules_78b.py` are now at lines 1207 and 1209 (9 lines were added above them); they read the kit's own
  records.

## 5. Files changed in this round, with SHA-256 (M: after the last run)

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/host.py | 29bf1fe899e5bc75e3909447b4ea21e4610e400d1def941798b287fe4dc249eb |
| runkit/stage1-78b/README.md | f109a24e083c0fb767251b7d1eafe0549957492e24e05841324d90fab7b1b6ea |
| runkit/stage1-78b/COPY-MANIFEST.json | 66896ff5649bb13891d9aff075aaafa8301f1e421ad3a6e3aaac4326934338fc |
| runkit/stage1-78b/tests/test_gated_78b.py | c40da0cb8b50a23bcf1b5af04f641f1f55a7ac95e56de3872e9dc8238e3837fe |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | c59da91ad322c0961721545e8abb17551e8d2f975b1a04c9de514519b1c0d3cd |
| runkit/stage1-78b/tests/test_rules_78b.py | 565dc8f556ec0878a6cb7a09069df98f7c9610448bbc8b63116fb3499461ce1a |
| runkit/stage1-78b/tests/test_pp10_guard.py | 9b9fab83d94426d681e91907ac73af6ded339653a15091fd6c241e49b126dc60 |

Not changed in this round (the hashes of round 2):

| File | SHA-256 |
|---|---|
| runkit/stage1-78b/budget.py | 5b8a9a97a377251d6a4511635a55c71e3a7bb689e54f241089cddf4b7cdb0cb5 |
| runkit/stage1-78b/account.py | 9d03a3d12343c4b69b158912a05c61340fcda14351f2f99cdc85830e94710eee |
| runkit/stage1-78b/tests/test_stage1_runkit.py | 3b2f5d6c0ec8215ad031e52cd370eaf6184128b4536832cdfcbb9aa2c9ae1926 |
| runkit/stage1-78b/tests/fixtures/runpod_v2_pods_openapi_extract.json | 68f6a67e0295917048dd126379721a96c35533fe5b2b240461c0d00fb49b3462 |

`F3/sha-before.txt` and `F3/sha-after.txt` hold both lists; `F3/before/` holds the files as they were;
`F3/host-round3.diff` is this round's change to `host.py` (53 changed lines). `git status` in WS: the 10 modified
files and the 1 new file, HEAD 5469c6a, no commit; `runkit/stage1-olmo/` unchanged (`git diff --quiet`: 0); no
`__pycache__` outside `tmp/`.

## 6. Commands run, with exit status

`PY`, `SB` as in the first brief. Each pytest, mutation and scanner command ran under `sandbox-exec -p "$SB"`, from WS.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the briefs, the verifier's last section, its mutant texts and the build report read; `git status`, 10 hashes | 0 | equal to the verifier's table R2.11 |
| 2 | the whole 7-8B suite, before any edit | 0 | 825 passed, 132 s |
| 3 | `python3 F3/edit_host_3.py KIT` (8 replacements, each exactly once), then one inline replacement (the guard line back on one line, so `R91-m-price-guard-off` keeps its find text) | 0 | `F3/host-round3.diff` |
| 4 | a check of every find text of the four specs | 0 | first run: `R91-m-price-guard-off` occurred 0 times (my comment was above the line); after the inline replacement: all exactly once |
| 5 | `python3 F3/edit_tests_3.py KIT F3` (14 replacements; inserts `F3/new_tests_f3.py.txt`) | 0 | |
| 6 | `PY -m pytest … tests/test_gated_78b.py` | 1, then 0 | first run 1 failed: my own test line (a sum written as 128, it is 108); corrected; then 311 passed |
| 7 | `python3 F3/add_fix3_mutants.py KIT` | 0 | 260 kept + 16, then 15 (I removed one of mine: it kept the `Z` in the cap text, which Python 3.11 reads the same way, so its kill would not have shown a rule) |
| 8 | `PY F3/run_ids.py WS F3 mf3-a gated 4 <the 15 ids and 2 earlier>` | 0 | 17 killed; baselines 0 (372 passed); 187 s (now in `F3/first-run/`) |
| 9 | `python3 F3/touched_mutants.py KIT F3/before mutation_spec_gated_78b.json R91F3-m-` | 0 | one earlier mutant in a changed line |
| 10 | `grep` for the three files' hashes; how the tests read the manifest | 0 | decision 1 |
| 11 | `python3 F3/edit_rules_docs_3.py KIT`; `PY -m pytest` on `test_rules_78b.py`, `test_pp10_guard.py`, `test_stage1_runkit.py` | 0, 0 | 102 passed |
| 12 | `python3 F3/add_fix3_mutants.py KIT F3/observed-killed-by.json` (sets `killed_by` from run 8) | 0 | 275 |
| 13 | `PY F3/teeth_f3.py WS F3/teeth.scratch F3/teeth-f3.json` | 0 | section 3; about 8 min |
| 14 | **final** 7-8B suite | 0 | **848 passed**, 112 s |
| 15 | the stage-1 kit suite | 0 | 762 passed, 76 s |
| 16 | `PY F3/run_ids.py WS F3 mf3-final gated 6 <the 15 ids and 2 earlier>` | 0 | **17 killed**; 6 baselines 0; 188 s |
| 17 | the scanner, markdown and `--json` | 0, 0 | section 4 |
| 18 | `PY F3/run_ids.py WS F3 rules-final rules 1 K1R-m-n-units-path-loose` | 0 | killed |
| 19 | `PY F3/run_ids.py WS F3 rules-all rules 6 @F3/rules-all-ids.txt` | 0 | **253 killed**; 6 baselines 0; 92 s |
| 20 | `PY F3/teeth_test11.py WS F3/t11.scratch F3/teeth-test11.json` | 0 | decision 2a |
| 21 | final hashes; the four specs' find texts; a check over the 13 final mutation reports; `git status`, `git rev-parse HEAD`, `git diff --quiet -- runkit/stage1-olmo`; `find … __pycache__` | 0 | section 5 |

After command 12 no file of WS changed: commands 14 to 21 ran on the final bytes. Command 13 ran on the final code
and test bytes; only the spec's `killed_by` fields were set before it.

**About "every command in the foreground":** I started every command in the foreground with a time limit under 10
minutes. The harness moved four of them to the background when they passed about 3 minutes (commands 8, 13 and 16,
and one wait loop); each finished by itself with the exit status in the table, and I started no other test or
mutation run while one of them was running, except the scanner during command 16 (it reads files only). No command
ran longer than about 8 minutes.

## 7. Open points and disagreements

No disagreement with a decision of R-92. Points for the lead:

1. **The live price is above the planning price (not in this brief; I, from the lead's own outputs).** M
   (`B/lead/live-read-v2-ws.out`, `B/lead/live-catalog-v2.out`): `cost` of the stopped canary is 2.19, and the
   catalog's secure price of `NVIDIA A100-SXM4-80GB` is 2.19. R: `KIT/rules_78b.py:82-83`: `PLANNING_PRICE_USD =
   1.85`, `RATE_USD = 1.79` ("the A100's measured $/h"). I: if a new pod's `cost` is 2.19, the price guard allows
   it (at most $10) and the budget counts it at 2.19 once it is listed, but the launch check, the intent and the
   funding need count a new pod at $1.85/h: about 18% less than it costs. Whether 2.19 is what this account pays is
   not known from these two calls. I changed nothing; the lead decides.
2. **`rules_78b.price_allowed`** (R: `KIT/rules_78b.py:970-975`, not an owned file) still allows 0 and a negative
   price ("a finite price at or below $10/h"). M: no kit code calls it (`grep`: `host.py` uses its own function);
   `tests/test_rules_78b.py:782-783` holds it for 1.79, 10.0, 10.01, None, NaN and text only. So after choice A the
   kit has one rule in use and one unused function with the older rule. A one-line change if the lead wants it.
3. **`orphan()` now returns a value.** Decision 4 says no other behavior changes; the exit texts need each stop's
   result, and returning them is the smallest way. Its two callers are the only ones (M: `grep`).
4. **The exit texts' exact words are mine** (the brief gave "stop confirmed for 1 of 2" as an example). I kept
   "it was stopped" for the case where every stop is confirmed, so the two texts still begin as before in that case.
5. **Decision 6** had nothing to replace (section 1, item 6); I added the measured fact in two places.
6. **Not provable here, as before:** a real create, stop and SSH; that a live pod in ERROR answers 409 to `stop`;
   whether the listing shows TERMINATED pods; a real second page.
7. **The whole gated spec on the final files** is the lead's run (decision 7): 17 of 275 ran in this round.

## 8. Acceptance criteria

| Criterion | Result |
|---|---|
| The 7-8B kit suite under the network-deny sandbox | passed: 825 before, **848 after** (M) |
| The stage-1 kit's suite is 762, unchanged | passed: 762 (M) |
| Every new mutant killed, none invalid | passed: 15 of 15 on the final files (M) |
| Each targeted re-run killed | passed: `R91-m-price-guard-off`, `R91-m-price-from-reply-v1-key`, `K1R-m-n-units-path-loose`; and the whole rules spec, 253 of 253 (M) |
| Scanner: 0 REST v1 call sites in live code | passed (M) |
| The whole gated spec | not tested in this round (the lead's decision 7) |
| The runner and scorer specs | not tested (no file of theirs changed) |
| No network, pod, spend, install, download, agent, commit or git state change | passed |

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
| **VM-7** (= VR-5) | `KIT/host.py:388-390`; `KIT/README.md:203-205`; the docstring at `T…:2297-2298`. VR-5's words | the documents test (below) does not hold this sentence; no rule changed | none (a sentence) |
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
in the foreground. The longest took 3 min 48 s (command 16). No command was moved to the background.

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

# Fix round 5

Status: **DONE.** Started 2026-11-28 13:24 UTC, written 2026-11-28 13:48 UTC. One fixer, no sub-agent. Writes only in
`B/ws-rp` and under `B/reports/` (`rp-fix3.md`, this section; scratch `F5` = `B/reports/rp-fix5-scratch`). No network
call, pod, spend, install, download, commit or git state change. No pod env and no token was printed or saved.
Nothing was written, run or created in the main checkout (`PY` is its venv's Python, as in every round; the
scanner is read from the plugin cache).

The findings are VX-1 to VX-8 of `rp-verify3-reverify.md`. **The lead's ruling R-94** (`B/lead/rp-fix3-brief.md`,
section "Round 5") binds this round. VX-1 is the lead's own step (not in this round's task).

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `T` =
`KIT/tests/test_gated_78b.py`. Line numbers are those of WS's final files (SHA-256 in F5.6).

## F5.0 Summary

- **Fixed: VX-2, VX-3, VX-4 (held, no code change, as decided), VX-5, VX-6, VX-7, VX-8 and the lead's point 7.**
  Rejected: none. Not done: none (VX-1 is the lead's step).
- **Suites (M, under the network-deny sandbox):** 7-8B kit **900 passed** (890 before; 10 new cases); stage-1 kit
  **762 passed**.
- **Mutants (M):** 4 new (`R94-m-*`: 3 gated, 1 rules) and 11 earlier ones run again: **15 killed, 0 survived,
  0 invalid**; every baseline exit 0 with the same command (424 passed gated, 72 passed rules).
- **One code line group changed:** `rules_78b.launch_allowed` (the catch). `host.py` and `budget.py` differ in
  docstrings only (M: their syntax trees without docstrings are equal to round 4's).
- **Files changed: 9**, all in this round's owned set (F5.6).

## F5.1 Each finding

| Id | R-94 | Change (R) | Test (M: passes) | Mutant (M: killed) |
|---|---|---|---|---|
| VX-2 | point 1 | no code change | new: `T:2516` `test_r91_f5_the_line_of_a_stop_that_is_not_confirmed_is_on_disk_before_the_next_pods_stop_starts`: three pods; pod a's stop is accepted and never confirmed (the fake's `after_stop`, set in `at_action`), pod b's is confirmed, pod c's is not. When pod b's action arrives the file is one whole line, pod a's, with `"confirmed": false`; when pod c's arrives it holds a (false) and b (true) | `R94-m-vx2-orphans-line-flushed-only-when-its-stop-is-confirmed` (host.py; the re-verifier's `VX-m-h2`): fails `T:2541` on an assert (`[[], [], …] == [[], [('pod-a', False)], …]`) |
| VX-3 | point 2 | no code change | `T:2553` (VM-8's test) has two pods more, `pod-offset-first` and `pod-offset-last`: one cap `2026-11-27T17:00:00+00:00` and one `2026-11-27T18:30:00+05:00` (13:30 UTC: the later text, the earlier time; the test asserts both orders of that), one in each folder order. Each counts 5 h. The totals are now 58 h and $116 (`T:2588-2608`) | `R94-m-vx3-two-caps-of-one-pod-id-compared-as-text` (budget.py; `VX-m-b2`): fails `T:2602` on an assert (the caps' dict) |
| VX-4 | point 3: keep the refusal | no code change. Docstring sentence: `KIT/budget.py:82-84`. README clause: `KIT/README.md:130-131` | new: `T:2615` `test_r91_f5_one_pod_id_in_two_kit_folders_with_a_cap_that_is_no_time_with_a_zone_makes_the_guard_refuse`, 8 cases: status `RUNNING` and `EXITED` × a cap without a zone (`TypeError`) and a cap that is not a time (`ValueError`) × the bad cap in the folder read first and read last. `caps_by_pod_id()` raises; `budget.main()` with `check 1 1.85` on a $1000.50 balance lets the error out (never 0, never 3), prints nothing and writes no `budget-checks.jsonl` line. The test also holds that the file ends `sys.exit(main())` and that the guard's own refusal code is 3. Control: with a readable cap in the same record the same check answers 0, allowed | `R94-m-vx4-a-cap-that-cannot-be-compared-is-skipped` (budget.py): the change R-94 decided AGAINST (catch the two errors, keep the cap that can be compared). Fails `T:2638` (`DID NOT RAISE <class 'TypeError'>`). Not asked for by R-94; added so that the kept refusal has a mutant, as `vr4` has in round 4 |
| VX-5 | point 4 | `T:2421`: `assert (folder / "price-guard-stop.json").exists()` before the read | the same test (`T:2402`, 6 cases) | the earlier `R93-m-vm4-price-guard-stop-recorded-only-when-confirmed`, run again: now fails `T:2421` on `assert False` (`exists()`), not on `FileNotFoundError` (M: `F5/teeth-gated-1.json`) |
| VX-8 | point 5 | `KIT/rules_78b.py:969-978`: `launch_allowed` catches `decimal.InvalidOperation` around its `free` and `need` lines and raises `Refused("a balance, cap or price is too large for the guard's cent arithmetic")`. `cents()` is unchanged; no other function changed. `KIT/RULES-78B.md:175-177` says it | `KIT/tests/test_rules_78b.py:804-824` (in test 10): 1e26, 1e30, `10**308` and their negatives, as the balance, the cap, the price and all three: each gives that `Refused`. 1e25 as the balance and 1e24 as the cap or the price still answer; the usual boundary (109.34 / 109.33 under the test's hold) still answers | `R94-m-rules-launch-invalid-operation-not-caught` (rules spec): fails `test_rules_78b.py:818` on an assert (`'InvalidOperation' == 'Refused: …'`) |
| VX-6 | point 6 | `KIT/README.md:126-132`: the heading says "three changed by R-91, R-92 and R-93"; R-94's sentence is there word for word | new: `T:2891` `test_r91_f5_the_kit_holds_no_figure_of_the_account_and_names_the_accounts_last_create_one_way` (the heading; the sentence; "two changed by" is gone) | a sentence; no rule |
| VX-7 | point 6 | `KIT/README.md:163-167`: the balance (both forms), the billing mode's value, the spend rate and the spend limit are gone; the two route names, the two 200 replies, the date and the four field names stay. `KIT/budget.py:17-19`: the pointer to the README's values is gone. Also `KIT/README.md:174`: "the account had one pod" is now "the whole listing came in one page" (F5.8 point 1) | the same new test: the README's sentences on the two routes hold no digit but the date, the time and the status code, no JSON form, and no word in capitals but REST, GET and UTC; no kit document has a value after one of the field names; `budget.py` does not name the README. The test itself holds none of the figures | no rule |
| the lead's point 7 | point 7 | "the account's last create (24 Nov 2026, over REST v2)" at `KIT/README.md:186`, `:198`, `:206`, `KIT/host.py:61-62` (module docstring), `:390` (`price_allowed`'s docstring), and in two test docstrings that named the trace (`T:982-983`, `T:2297-2298`). "another kit of this project" is gone | the same new test: in every kit text file (`.py`, `.md`, `.json`, `.sh`, `.txt`) each mention of that date is inside that one phrase (README 3, host.py 2). It cannot hold "no pointer" by name: a name in the test would be a pointer in a kit file | no rule |

Notes on single fixes:

- **VX-8, the catch's place (R: `KIT/rules_78b.py:973-978`).** The `floor` line and the comparison stay outside
  the `try`. With the comparison inside, a rule without `finite()` for the balance would refuse every bad value
  and `T2-m-launch-no-finite` would be an equivalent mutant. `InvalidOperation` is imported inside the function,
  because this round may change `launch_allowed` only (the file's import line is outside it).
- **VX-8, what else is refused now (M: `F5/probe-vx8.json`, the kit's file against round 4's).** Before:
  `InvalidOperation` for a balance of 1e26 or more, and for a cap × price of 1e26 or more (so a price of 1e25 at
  21 h, or a cap of 9.9e25 at $1.85). Now: `Refused` for each. A balance of 1e25, a cap of 1e24: an answer, as
  before. `cents(1e26)` still raises `InvalidOperation` (R-94: do not change `cents()`).
- **VX-8, the list R-94 asks for: no other function.** M (`F5/never_raises_scan.py`, over the kit's top-level and
  `setup/` Python files: each function whose source says "never raises", "never a decimal/type error" or the
  like, and whether it reaches `cents()`, `Decimal()` or `quantize` through calls in its module or by attribute):
  the functions that say so are `finisher.pull_states`, `plan_tool.check_block_a_content`,
  `rules_78b.price_allowed`, `rules_78b.plan_for_sigma` (a comment) and `rules_78b.launch_allowed`. Only
  `launch_allowed` reaches decimal arithmetic. M (the probe): `price_allowed`, `free_space_ok`, `finite` and
  `plan_for_sigma` give an answer or `Refused` for 1e24 to `10**308`. Functions that CAN raise
  `InvalidOperation` and whose docstrings do not say they never raise: `cents()` itself, and through it its callers
  on an amount of 1e26 or more; `guard_usd` does not use `cents()`.
- **VX-4, why exit 1 is a refusal with the guard-off record too (R).** `KIT/launch.py:295` and
  `KIT/host.py:636` go past the guard only when the exit is `rules.GUARD_REFUSED_EXIT` (3) and the guard-off record
  is there. A traceback ends with 1, so both refuse. The test runs `budget.main()` in the test process (a real
  `budget.py` child would call the live GraphQL), so "non-zero exit" is held as: the error leaves `main()`, and the
  file's last line is `sys.exit(main())`.
- **The documents test of round 4** (`T:2843`): one line changed, the family set now has `R94` (`T:2879`), so
  the README must name `` `R94-m-*` `` and `` `R94-m-rules-`` (R: `KIT/README.md:423`, `:427`). `KIT/README.md:234`
  names the `test_r91_f5_*` tests.

## F5.2 Findings with no change, and why

None of VX-2 to VX-8. For VX-4 R-94 itself says "make no code change": the refusal is kept and held.
Unchanged, as R-94's "Do not change" list says (M: `F5/round5.diff`; `git status` lists the same 14 paths):
`PLANNING_PRICE_USD`, `RATE_USD`, `host.create`'s env and start command, `ssh_address()`, `launch.py`,
`experiments/`, `scripts/`, `runkit/stage1-olmo/` (`git diff --quiet 5469c6a -- runkit/stage1-olmo`: exit 0).

## F5.3 Suites (M)

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, from WS, `PY -B`,
`PYTHONDONTWRITEBYTECODE=1`.

| Suite | Before | After |
|---|---|---|
| `runkit/stage1-78b/tests` | 890 passed (round 4) | **900 passed** (120 s; `F5/suite-78b-final.out`) |
| `runkit/stage1-olmo/tests` | 762 | **762 passed** (53 s; `F5/suite-stage1-final.out`) |

The 10 new cases: 1 (VX-2), 8 (VX-4), 1 (the R-94 documents test). VX-3, VX-5 and VX-8 are in existing tests.

## F5.4 Mutants (M)

Runner: the kit's own (`tests/run_mutants_gated_78b.py`, `tests/run_mutants_78b.py`) through `F4/run_ids.py`
(unchanged): each shard under the sandbox, the baseline first with the same command. A kill is exit 1 with a FAILED
line and no ERROR line. Every report below ran on the final files (M: each report's `spec_sha256` and tree hashes
equal the final bytes). No run was invalid; none timed out.

**New: 4 of 4 killed.**

| Id | Spec, file | First failing test (the runner's `-x` run) | How (M: `F5/teeth-*.json`) |
|---|---|---|---|
| `R94-m-vx2-orphans-line-flushed-only-when-its-stop-is-confirmed` | gated, host.py | `test_r91_f5_the_line_of_a_stop_that_is_not_confirmed_…` | an assert, `T:2541` |
| `R94-m-vx3-two-caps-of-one-pod-id-compared-as-text` | gated, budget.py | `test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap` | an assert, `T:2602` |
| `R94-m-vx4-a-cap-that-cannot-be-compared-is-skipped` | gated, budget.py | `test_r91_f5_one_pod_id_in_two_kit_folders_…[RUNNING-no zone-bad cap read first]` | `pytest.raises`: DID NOT RAISE, `T:2638` |
| `R94-m-rules-launch-invalid-operation-not-caught` | rules, rules_78b.py | `test_10_zero_hold_guard` | an assert, `test_rules_78b.py:818` |

**Earlier mutants run again: 11 of 11 killed.**

- The one earlier mutant whose find text lies in a line this round changed (M:
  `rp-fix3-scratch/touched_mutants.py` over the four specs against `F5/before`): `T2-m-launch-no-finite`
  (`rules_78b.py:975`; the line is now inside the `try`, four spaces deeper). Its find text still occurs exactly
  once and its mutation is the same: **not re-targeted**. Killed by `test_10_zero_hold_guard`
  (`test_rules_78b.py:802`, an assert: a `10**400` balance now gives the other `Refused` text).
- Gated, because their tests changed or stand next to the new ones: the three `R93-m-vm4-*`, `R93-m-vm5-…`, the two
  `R93-m-vm8-…`, `R91F3-m-rx4-only-the-first-orphan-is-stopped`. Each `killed_by` in the spec equals this run's
  first failing test.
- Rules, because test 10 changed: `T2-m-hold-floor`, `R93-m-rules-finite-overflow-not-caught`,
  `R92-m-rules-price-not-above-zero-allowed`.

**The four specs (M: `F4/check_specs.py`):** every find text occurs exactly once in its file, no id is twice, no
mutant is a no-op: gated 300 (297 + 3), rules 256 (255 + 1), runner 151, scorer 292. The 297 and 255 earlier
entries are unchanged, byte for byte as parsed (M: compared with `F5/before`); each spec's `note` got one R-94
sentence at its end.

**Not run in this round:** the other 290 gated and 251 rules mutants, and the runner and scorer specs (R-94: the
lead runs the whole specs after the merge). The lead's full-run commands are those of F4.4; the counts are now
gated 300 (shards of 14: 0 to 21) and rules 256.

## F5.5 Scanner and greps (M)

- **Scanner.** `PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` on a
  `cp -pR` copy of the kit (deleted after), under the sandbox: exit 0 for the markdown and the `--json` form
  (`F5/scanner-fix5.md`, `F5/scanner-fix5.json`). **REST v1 hits in live code without a marker: 0; with a marker,
  outside tests: 0.** Kept on purpose: the same 3 GraphQL sites (`account.py:43`, `budget.py:43`, `:158`). REST
  v1 hits in comments or documents without a marker: 12, in the same four files as in round 4. Field-name lines
  without a marker: the same 13 (the two in `tests/test_rules_78b.py` are now at 1248 and 1250). One more marked
  field-name line in `tests/test_gated_78b.py` (218; a new test line inside its marked range).
- **The account's figures.** `grep -rnI` over the kit (without `tmp/`) for `9.367`, `9.37`, `0.021`, the billing
  mode's value and `9.41`: 0 account values. The 4 lines that match are other numbers: `$19.41` (a guard figure;
  `RULES-78B.md:62`, `:127`, `tests/test_rules_78b.py:57`) and `2599.37` (seconds, `measured-basis-78b.json:1961`).
  The field names occur in `budget.py:17`, `README.md:165-166` and the new test, each without a value.
- **Pointers to the 24 Nov create.** `grep -rnIi` over the kit for the names of that create's folder, worktree,
  kit, host and port script (taken from `rp-verify3-regress.md`; not repeated here in kit-file form): 0 lines.
  "worktree" occurs in 2 unrelated lines (`stage1_rules.py:245`, `tests/test_scorer_block_78b.py:28`). Every
  "24 Nov" in the kit (9 lines in `README.md`, `host.py`, `tests/test_gated_78b.py`) is inside the phrase.

## F5.6 Files changed in this round, with SHA-256 (M: after the last run)

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/README.md | 538fbbf21dffcc105efc6d01a18246f02f3a62f5cb1ba0cbc5d086a1379d3f2c |
| runkit/stage1-78b/budget.py | 719de3b151c1ffdfa37b306d9e56a50ff481b1c0359d6cd3ff636ce4b400175c |
| runkit/stage1-78b/host.py | cccc32a232b83496b12b45c40d81c1ca7394ebe7e7c46ae486cd88050b842f17 |
| runkit/stage1-78b/rules_78b.py | a1add998f3317199ac1f3790ea228169f2f87a4c6487c9458da4ab0e22530fa3 |
| runkit/stage1-78b/RULES-78B.md | 0d8c54bbb0f77e54970683bd032c9ee76a040587871094117c01e5240e8aa3f0 |
| runkit/stage1-78b/tests/test_gated_78b.py | c7293e319916b89ce545d686e10d8fcebef24a1df90795e01771f689726d9a25 |
| runkit/stage1-78b/tests/test_rules_78b.py | b7061ff75b61277200e6c043c72b3f7a67901bc92ab15716924c31c1cd910238 |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | a401a26fe92a7c22090b9b4b0e5757706a8a32cf9e361b93d7563043b5ebf2c7 |
| runkit/stage1-78b/tests/mutation_spec_rules_78b.json | 87dc7b5aa6af2e85a4edfc6df78ca3f9ab7dd0930307f89b653f665925ccf15c |

Not changed in this round (M: equal to F4.6): `account.py` d3d89c28…, `COPY-MANIFEST.json` c7a1f745…,
`tests/test_pp10_guard.py` 9b9fab83…, `tests/test_stage1_runkit.py` 3b2f5d6c…, and the fixture.

`F5/sha-before.txt`, `F5/sha-after.txt` (taken before the final suites) and `F5/sha-final.txt` (after the last
run) hold the lists; after equals final. `F5/before/` holds the nine files as they were; `F5/round5.diff` is this
round's change to the seven code, document and test files (254 changed lines; in `rules_78b.py` 13, `host.py` 16
and `budget.py` 8, the last two in docstrings only). `git status` in WS: the same 13 modified files and 1 new
file, HEAD 5469c6a, no commit; no `__pycache__` under `runkit/`.

## F5.7 Commands run, with exit status

`PY`, `SB` as in the first brief. Each pytest, mutation, probe and scanner command ran under `sandbox-exec -p "$SB"`,
in the foreground. The longest took 2 min 52 s (command 9). No command was moved to the background.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the briefs (with R-94), the re-verifier's report, its probe test and mutant texts, round 4's section and scripts read; `git status`; 11 hashes | 0 | equal to F4.6 |
| 2 | the nine owned files copied to `F5/before`; `grep` over the kit for pointers and figures, before any edit | 0 | one pointer (`README.md:196`); the account's figures in `README.md:163-164` only |
| 3 | `python3 -I F5/never_raises_scan.py KIT` | 0 | F5.1's list |
| 4 | `python3 F5/edit_code_docs_5.py KIT` (14 replacements, each exactly once); `python3 F5/edit_docs_5b.py KIT` (2) | 0, 0 | |
| 5 | `python3 F5/edit_tests_5.py KIT` | 1, then 0 | the first try changed nothing (one find text occurred twice; the script writes only when every text is found once); with one more line of context: 10 + 1 replacements |
| 6 | `python3 F5/add_fix5_mutants.py KIT`; `python3 F4/check_specs.py KIT` | 0, 0 | gated 300, rules 256 |
| 7 | `PY -m pytest …` on `test_gated_78b.py` and `test_rules_78b.py` (`-k "r91 or test_10"`) | 1 | 2 failed, 215 passed: two faults in my new test lines (a phrase count compared in the wrong case; a boundary pair asserted after the test had set its hold) |
| 8 | `python3 F5/edit_tests_5b.py KIT` (the two corrections); the two files again, whole | 0, 0 | 435 passed |
| 9 | `PY F5/probe_vx8.py KIT F5/before`; the whole 7-8B suite; `touched_mutants.py` for the four specs; `PY F4/run_ids.py WS F5 g5a gated 5 @ids-gated.txt`; `… r5a rules 2 @ids-rules.txt` | 0 each | 900 passed; one earlier mutant in a changed line; 10 + 5 killed (now in `F5/first-run/`) |
| 10 | `teeth_x.py rules …` (the re-verifier's script) on 3 rules mutants; an inline probe of `T2-m-launch-no-finite` on test 10b's eight bad balances | 0, 0 | F5.8 point 4 |
| 11 | the two specs restored from `F5/before`, then `python3 F5/add_fix5_mutants.py KIT F5/first-run/g5a-killed-by.json` (one sentence of the rules note corrected); `check_specs.py`; a comparison of the earlier entries with `F5/before` | 0 | earlier entries unchanged |
| 12 | **final** 7-8B suite; the stage-1 kit suite; `git diff --quiet 5469c6a -- runkit/stage1-olmo` | 0, 0, 0 | **900 passed**; **762 passed** |
| 13 | **final** `PY F4/run_ids.py WS F5 gf5 gated 5 @ids-gated.txt`; `… rf5 rules 2 @ids-rules.txt` | 0, 0 | **10 + 5 killed**; 7 baselines 0; 138 s and 3 s |
| 14 | `teeth_x.py` in three jobs of one foreground command (4 gated, 3 rules mutants) | 0 ×3 | F5.4's last column |
| 15 | the scanner on a copy, markdown and `--json`; the copy deleted | 0, 0 | F5.5 |
| 16 | the greps of F5.5; final hashes; a check over the 7 final mutation reports (spec and tree hashes); `git status`, `git rev-parse HEAD`; `find … __pycache__`; an `ast` comparison of `host.py`, `budget.py` and `rules_78b.py` without docstrings against `F5/before` | 0 | F5.5, F5.6 |

After command 11 no file of WS changed: commands 12 to 16 ran on the final bytes.

## F5.8 Open points and disagreements

No disagreement with a decision of R-94. Points for the lead:

1. **One README phrase more than R-94 names.** "the account had one pod" (`KIT/README.md:174`, from R-92's live
   facts) is a count of the account's pods. R-94's list names four figures and then says "No kit file may hold a
   figure of the account", so I reworded it to "the whole listing came in one page" (the measured fact that
   matters there). If the lead reads the rule as the four figures only, the old words can come back; no test holds
   either form.
2. **`R94-m-vx4-…` holds a change that the lead decided against** (as `R93-m-vr4-…` does). It is useful only while
   that decision stands.
3. **The import inside `launch_allowed`** (`KIT/rules_78b.py:973`) keeps the change inside the one function this
   round may edit. If the lead prefers it in the file's import line (`:62`), that is a one-line move.
4. **A side effect of the catch (M).** Under `T2-m-launch-no-finite` (no `finite()` for the balance), test 10b's
   bad balances `inf`, `-inf`, `None`, text, `True`, a list and a dict now end in `Refused` through the new catch;
   only NaN still raises `InvalidOperation` (at the comparison, outside the `try`). The mutant is killed all the
   same, first by test 10 and also by test 10b's NaN. It is the price of R-94's narrow catch: the guard refuses
   more, and one earlier mutant has fewer values that tell it apart.
5. **`cents()` still raises `InvalidOperation`** for an amount of 1e26 or more (R-94: unchanged). No plan amount
   is near that size, and no docstring says it never raises.
6. **"2.19"** stays in `README.md`, `host.py` and one test docstring: it is the catalog's secure price of the GPU
   (R-93, VR-5's words), not a figure of the account.
7. **VX-1 is open** (the lead's step): the main checkout must get the bytes of rounds 4 and 5 before the whole
   check run counts. Here 10 of 300 gated and 5 of 256 rules mutants ran on the final bytes; no runner or scorer
   mutant ran against the new `rules_78b.py`.
8. **Not provable here, as before:** a real create, stop and SSH; `cost` in a live 201 reply of this kit; a real
   second page; the in-pod stop on a v2-created pod.

## F5.9 Short summary

| Id | State |
|---|---|
| VX-1 | not in this round (the lead's step) |
| VX-2 | fixed: a new test with a stop that is not confirmed; `R94-m-vx2-…` killed |
| VX-3 | fixed: two pods with a cap of another UTC offset, both folder orders; `R94-m-vx3-…` killed |
| VX-4 | fixed as decided: the refusal is kept, with a test (8 cases), a docstring sentence and a README clause; `R94-m-vx4-…` (the rejected change) killed |
| VX-5 | fixed: the assert before the read; the earlier mutant is now killed on that assert |
| VX-6 | fixed: the heading and R-93's sentence; held by the new documents test |
| VX-7 | fixed: no figure of the account in a kit file; the pointer in `budget.py` is gone; held by the same test |
| VX-8 | fixed: `launch_allowed` raises `Refused`; `R94-m-rules-launch-invalid-operation-not-caught` killed; no other function says it never raises and can raise `InvalidOperation` |
| the lead's point 7 | fixed: one phrase for the 24 Nov create in README.md, host.py and two test docstrings; held by the same test |

**Suites (M):** 7-8B kit 900 passed (890 before); stage-1 kit 762 passed. Both under the network-deny sandbox.

**Mutants (M), all killed, none invalid, each baseline exit 0 with the same command:** new:
`R94-m-vx2-orphans-line-flushed-only-when-its-stop-is-confirmed`, `R94-m-vx3-two-caps-of-one-pod-id-compared-as-text`,
`R94-m-vx4-a-cap-that-cannot-be-compared-is-skipped` (gated) and `R94-m-rules-launch-invalid-operation-not-caught`
(rules). Run again: 7 gated (`R93-m-vm4-*` ×3, `R93-m-vm5-…`, `R93-m-vm8-…` ×2, `R91F3-m-rx4-…`) and 4 rules
(`T2-m-launch-no-finite`, `T2-m-hold-floor`, `R93-m-rules-finite-overflow-not-caught`,
`R92-m-rules-price-not-above-zero-allowed`).

**Changed files with SHA-256:** the table in F5.6 (9 files).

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

# Fix round 7

Status: **DONE.** Started 2026-11-28 15:45 UTC, written 2026-11-28 16:15 UTC. One fixer, no sub-agent. Writes only in
`B/ws-rp` and under `B/reports/` (`rp-fix3.md`, this section; scratch `F7` = `B/reports/rp-fix7-scratch`). No network
call, pod, spend, install, download, commit, git state change, message or session. No pod env and no token was printed
or saved. Nothing was written, run or created in the main checkout (`PY` is its venv's Python, as in every round; the
scanner is read from the plugin cache). Every pytest run, every mutation runner, the probe and the scanner ran under
`sandbox-exec -p "$SB"` with `PY -B` and `PYTHONDONTWRITEBYTECODE=1`, in the foreground, each under 10 minutes; the longest timed one took
2 min 47 s. The edit scripts, the spec check, the greps and the comparisons are plain text work with `python3 -B`,
`grep`, `diff` and `shasum`, outside the sandbox.

The ruling is R-95 (`B/lead/rp-fix3-brief.md`, its last section), on the five nits VZ-1 to VZ-5 of `rp-verify6.md` and
on the stale counts. The owned files are R-95's six. New mutant ids start with `R95-m-`; new tests are named
`test_r91_f7_*`. There is no re-verifier after this round, so F7.8 lists plainly what I did not check.

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `T` =
`KIT/tests/test_gated_78b.py`, `S` = `B/reports/rp-verify6-scratch`. Line numbers are those of WS's final files
(SHA-256 in F7.6).

## F7.0 Summary

- **Done: R-95's items 1 to 6** (VZ-1 to VZ-5 and the stale counts). Rejected: none. I judge no decision wrong.
  Five places where I went beyond or beside the letter of R-95 are in F7.2, each a one-line revert.
- **No code token changed** (M, F7.5). `host.py`: one docstring. `budget.py`: two docstrings and one comment. The
  syntax trees without docstrings equal round 6's, and so do the token streams without comments and docstrings.
- **Suites (M, under the network-deny sandbox):** 7-8B kit **921 passed** (908 before; 13 new cases); stage-1 kit
  **762 passed**.
- **Mutants (M):** 2 new (`R95-m-vz1-…`, `R95-m-vz5-…`), the 5 that R-95 names and 27 more near the changed lines:
  **34 killed, 0 survived, 0 invalid**; every baseline exit 0 with the same command (445 passed).
- **Find texts (M):** every find text of the four specs occurs exactly once; no id twice; no no-op (306, 257, 151,
  292). No earlier mutant's find text lies in a line this round changed; none was re-targeted.
- **Greps (M):** 0 figures of the account, 0 lines for the spend-limit pattern, 0 names or paths of the 24 Nov
  create, and each of the 9 "24 Nov" lies inside the phrase.
- **Files changed: 6**, all in the owned set (F7.6).

## F7.1 Each finding

| Id | Change (R) | Test (M: passes) | Mutant (M: killed) |
|---|---|---|---|
| VZ-1 (item 1) | no code change | new: `T:2596` `test_r91_f7_the_line_of_every_kind_of_stop_is_on_disk_before_each_later_pods_stop_starts`, 4 cases (`STOP_KINDS`, `T:2592`). Four pods of the host's name in ONE listing, one per kind of `stop_id()` result: no usable reply (503 to five actions and to 12 reads: status 503, 5 attempts, `desiredStatus` None, 255 s); refused with 409 (a pod in `ERROR`: 255 s); accepted and never confirmed (200, then `RUNNING` 12 times: 120 s); confirmed (200, then `EXITED`). At EVERY stop action of a later pod (each of its tries) the file's text equals the whole lines of the pods before it, byte for byte (`T:2660`). Also held: the order of the 12 actions and 37 reads, the sleeps (630 s), the four lines' stop results, the key order, no error text in a line, nothing deleted or terminated | `R95-m-vz1-orphans-line-flushed-only-when-the-pods-status-was-read` (host.py; the re-verifier's `VZ-m-h1`, the same file, find and replace: M): an assert, `T:2660` |
| VZ-2 (item 2) | `KIT/host.py:150-153`, `Failure`'s docstring: "It holds no text of a reply, and it is built in three places: twice in api(), … and once in create(), {"error": "not a created pod"} (a fixed text), for create-result.json when the create's status is not 200 or 201 and its reply's body is not a Failure." Docstring only | `T:3225` (the round's documents test), `T:3270-3274`: the two sentences, and `host.py` holds `Failure(error=` three times (R: `KIT/host.py:173`, `:177`, `:435`) | a sentence; no rule |
| VZ-3 (item 3) | `KIT/budget.py:52-53`, `lock()`'s docstring, the re-verifier's words: "An exclusive lock on the one lock file beside the kits (LOCK_NAME): every kit folder that KITS_GLOB matches takes the same file (blocks until it is free)." `KIT/budget.py:42`, the comment: "a counted pod with no known cap counts at 15 h". Docstring and comment only | `T:3276-3292`: the docstring word for word; the comment; the `budget.py` of this kit and of every kit folder beside it whose name starts as a `KITS_GLOB` pattern does (M: `family-probe`, `family-probe-olmo3`, `gate-b-olmo`, `stage1-olmo`) has the same `LOCK_NAME` line, the same path line and the exclusive lock | sentences; no rule. The two lock mutants (`R93-m-vr9-…` ×2) were run again: killed |
| VZ-4 (item 4) | `KIT/README.md:235-237`: "4d fix rounds 2's to 7's, the `test_r91_f2_*`, `test_r91_f3_*`, `test_r91_f4_*`, `test_r91_f5_*`, `test_r91_f6_*` and `test_r91_f7_*` tests". `KIT/README.md:429-430`: "…fix round 4's `R93-m-*`, fix rounds 5's and 6's `R94-m-*` and fix round 7's `R95-m-*`". M: the README lists mutant id families in that one place (the rules runner's list at `:425-426` gets nothing: the rules spec has no `R95-m-` mutant) | `T:3294-3307`: the two sentences; every `test_r91_fN_*` test lies in the section the README gives it (N = 1 in 4c, N = 2 to 7 in 4d), each N has tests, and no other N exists. `T:3111`: the round-4 documents test's set of families now has `R95` (it asserts that the README names each) | sentences; no rule |
| VZ-5 (item 5) | no code change. `KIT/budget.py:84-102`, `caps_by_pod_id()`'s docstring: where the two comparisons are, when one raises (TypeError: exactly one of its two times has a zone; ValueError: a text that is not a time), why a stopped pod refuses too, and the cases (a), (b), (c) as R-95 writes them; (b) has the condition "no cap-override.json with a zone lies beside either". `KIT/README.md:130-134`: R-94's sentence word for word, then the new bracket: "(For a counted pod: always. For a stopped pod: whenever a comparison in `budget.caps_by_pod_id()` raises; none does for two caps that both have no zone and have no `cap-override.json` beside them. That function's docstring has the cases.)". `T:2785-2787`: the round-6 test's docstring says its host folders have no override. `T:3217-3221`: the round-6 documents test's asserts follow the new texts | new, case (c): `T:2829` `test_r91_f7_a_cap_without_a_zone_beside_a_cap_override_makes_the_guard_refuse_for_a_stopped_pod_too`, 8 cases: `RUNNING` and `EXITED` × one folder and two × the override's time written `+00:00` and `Z`. `caps_by_pod_id()` raises TypeError; `budget.main()` check gives no answer (never 0, never 3), prints nothing and writes no `budget-checks.jsonl` line. Two controls: without the override file the same records are case (b); with the zone written the check answers and a counted pod counts to the override (10 h, $20). `T:3239-3268`: the docstring's sentences, the README's two sentences, round 6's bracket gone | `R95-m-vz5-the-overrides-comparison-skips-a-recorded-cap-without-a-zone` (budget.py, `:113`): an assert, `T:2861`. Not asked for by R-95: F7.2 point 1 |
| item 6 | `KIT/RULES-78B.md:22`: "36 tests; with the later rounds' tests 23 to 46 (36 more) the file holds 72 (counted 28 Nov 2026)". `:23`: "103; with the later rounds' 154 the spec holds 257 (counted 28 Nov 2026)". `README.md`: no false count (its only counts of tests or mutants are "K3's 34 mutants", "15 `FG-m-*`" and "11 `FX-m-*`": M, equal to the gated spec) | none (F7.2 point 2) | no rule |

Notes on single fixes:

- **VZ-1, why four orders (M).** With one listing the last pod's line is met by no later stop action. The four cases
  turn the listing, so each kind stands in each place and is followed by a later pod in three cases. Under
  `R95-m-vz1` three cases fail and the one with the unseen pod last passes (`F7/out/f7-flush-test-alone.json`).
- **VZ-1, "ends the series" (M).** The new test ALONE (`-k`, in a prepared copy) fails on the assert at `T:2660` under
  each of the four flush mutants: `R93-m-vm5` (4 of 4 cases), `R94-m-vx2` (4), `R94-m-vy2` (4), `R95-m-vz1` (3). In
  the runner's `-x` run each earlier one is still killed first by its own test (F7.4), because the new test stands
  after them in the file.
- **VZ-5, the cases against the code (R, M).** The override's comparison is `KIT/budget.py:113`; the comparison of
  two records is `:116`; `hours_left()`'s is `:146`. (a) is held by R-94's test (`T:2732`), (b) by round 6's
  (`T:2774`), (c) by the new one. M (`F7/probe/test_f7_probe.py.txt`, appended to a scratch copy only;
  `F7/out/probe-f7.json`, 18 passed): the docstring's sentences that no kit test holds are true on the kit's code
  for 9 arrangements × `RUNNING` and `EXITED`: one record that is not a time and has no override (no error in
  `caps_by_pod_id()`; ValueError for the counted pod; 0 for the stopped one); one record without a zone and an
  override WITHOUT a zone (they compare; only the counted pod refuses); a record with a zone and an override
  without one (TypeError, both statuses); a text that is not a time beside an override (ValueError, both); two
  records without a zone with an override beside the second, without a zone (compare) and with one (TypeError,
  both); two records of which one has a zone (TypeError, both); two records of which one is not a time
  (ValueError, both).
- **VZ-5, "the timer writes it with a zone" (R, I).** R: `KIT/setup/extend_cap.py:12-18` builds the stop from an
  aware UTC time and prints the heartbeat's governing stop; `experiments/durability/pod_timer/pod_timer.py:85-86`
  writes times with `astimezone(utc).isoformat(...)`; `KIT/host.py:647-649` saves that value. I: I did not follow
  the heartbeat's writer further.
- **VZ-3, the lock sentence (M).** `grep` over `B/ws-rp/runkit/*/budget.py`: the five kits whose working copies
  `KITS_GLOB` matches (this kit's copies are `family-probe-s78-*`) have `LOCK_NAME = "family-probe-budget.lock"`
  and `path = HERE.parent / LOCK_NAME`. `runkit/kill-test-stage0/budget.py` has no lock; no pattern matches it.
- **Item 6, the measurement (M: `F7/counts-measured.txt`).** `tests/test_rules_78b.py` has 72 test functions (72
  at 5469c6a too): the 36 that the row names (1 to 22 with their letter forms; `test_16` is the "last no-bytecode
  check") and 36 numbered 23 to 46. `tests/mutation_spec_rules_78b.json` has 257 mutants: the row's families sum
  to 103 (T2's 51, K1's 13, `FK-m-*` 16, `K4-m-*` 23) and the later families to 154. So "36" and "103" are true of
  what each row lists and false of the file; I kept them and added the file's count with its date.
- **Item 6, pins (M).** No test and no manifest holds `RULES-78B.md`'s bytes. Its SHA-256 at 5469c6a stands only
  in records of past runs under `.ai/inputs/stage1-post-w1-20261023/78b/build-round-20261105/` (245 places: tree
  hashes in mutation reports and one report table). Its round-6 SHA-256 stands nowhere in the worktree.
  `COPY-MANIFEST.json` does not list the file. The tests read three phrases of it (`T:3119-3120`,
  `tests/test_rules_78b.py:673`) and `tests/test_stage1_runner.py:412` scans it for secrets. So both rows were
  changed.

## F7.2 Decisions, and where I went beside the letter of R-95

No decision of R-95 is rejected, and none of R-92 to R-94 is touched: `host.create`'s env and start command,
`ssh_address()`, `launch.py`, the planning price, `rules_78b.py`, `account.py` and the rules spec are byte-equal to
round 6 or unchanged in code (M: F7.5, F7.6). Points for the lead, each with its revert:

1. **A second mutant, `R95-m-vz5-…`.** R-95 item 5 asks for one test for case (c) and names no mutant. I added
   one, as round 5 did for case (a) (`R94-m-vx4-…`): the refusal in (c) is a behaviour the lead chose to keep, and
   without a mutant nothing shows that the test can fail. Revert: delete the entry (the spec then holds 305).
2. **Item 6's wording.** R-95 says "correct each false count". Bare "72 tests" and "257" would follow lists that
   name 36 tests and sum to 103, so I kept each row's own number and added the file's, with "counted 28 Nov 2026"
   so that the sentence stays true when a later round adds a test or a mutant. No test holds these counts: a test
   would fail at every new rules mutant. Revert: put the bare numbers.
3. **Two more test lines than R-95 names.** `T:3111` (the round-4 documents test's family set gets `R95`; without
   it the test fails on the new ids). `T:3217-3222` (the round-6 documents test): R-95 names the asserts on the
   README bracket; the two asserts on the old docstring sentences and "rounds 2's to 6's" had to follow too.
4. **The round's documents test reads other kits and has a trip wire.** `T:3282-3289` reads the `budget.py` of
   the four kits beside this one (the lock sentence is about them). `T:3306-3307` fails when a test named
   `test_r91_f8_*` appears, with a message that says to name the pattern in the README (VZ-4 was that gap, open
   since round 4). Revert: delete those lines.
5. **The docstring says more than (a) to (c).** It also says where the comparisons are, that two times without a
   zone compare (so an override WITHOUT a zone raises nothing), and that a cap that meets no comparison is read
   by `hours_left()` only. These are measured (F7.1), not held by a kit test.

Not changed, and why:

- **`budget.pending_intents()`** (R: `KIT/budget.py:130`; I, not run): a `create-intent.json` whose cap has no
  zone raises TypeError there too, for every listing. It is outside VZ-5 and outside `caps_by_pod_id()`'s
  docstring, and it is the same safe side. No sentence of the kit says otherwise.
- **A cap that is not a text** (a number in `cap_stop_utc`): `fromisoformat` raises TypeError, not ValueError. The
  docstring says "a text that is not a time", so it is not false. I did not scan the real records for this form.
- **The README's list of the gated families** (`:428-430`) names K3's, `FG-m-*`, `FX-m-*` and the R-91 families.
  The spec also holds `K4-m-*` (46), `K4bf-m-*` (10), `K5-…` (8) and `K5v-…` (4). The sentence is HEAD's and holds
  no false count; R-95 item 4 asks for `R95-m-*` only. Left.
- **`RULES-78B.md`'s other rows**: not read for anything but counts (R-95: item 6's counts only).

## F7.3 Suites (M)

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, from WS, `PY -B`,
`PYTHONDONTWRITEBYTECODE=1`.

| Suite | Before | After |
|---|---|---|
| `runkit/stage1-78b/tests` | 908 passed (round 6) | **921 passed** (63 s; `F7/suite-78b-final.out`) |
| `runkit/stage1-olmo/tests` | 762 | **762 passed** (40 s; `F7/suite-stage1-final.out`) |

The 13 new cases: 4 (VZ-1), 8 (VZ-5, case (c)), 1 (the documents test). Each new or changed test also passes alone
(M: 7 single `-k` runs, each exit 0). The R-91 tests and test 10 do not depend on the Mac's time zone (M: `-k "r91 or
test_10 or create_refuses"` over the two files under `TZ=UTC`, `America/Los_Angeles` and `Pacific/Kiritimati`: 268
passed each).

## F7.4 Mutants (M)

Runner: the kit's own (`tests/run_mutants_gated_78b.py`) through `rp-fix4-scratch/run_ids.py` (unchanged): each shard
under the sandbox, the baseline first with the same command (445 passed in every shard). A kill is exit 1 with a
FAILED line and no ERROR line. No run was invalid; none timed out. Every report's `spec_sha256` and its tree hashes
of the six changed files equal the final bytes (M: 72 hashes compared).

**The seven that R-95 names (2 new, 5 earlier): 7 of 7 killed** (`F7/gf7-0*.json`, the final run; the same result
in `F7/first-run/`). How each is killed (M: `S/scripts/teeth_z.py`, the runner's command plus `--tb=short`;
`F7/teeth-gated-1.json`, `-2.json`):

| Id | First failing test (the runner's `-x` run) | How |
|---|---|---|
| `R95-m-vz1-orphans-line-flushed-only-when-the-pods-status-was-read` (new; host.py) | `test_r91_f7_the_line_of_every_kind_of_stop_…[listed first: no usable reply]` | an assert, `T:2660` |
| `R95-m-vz5-the-overrides-comparison-skips-a-recorded-cap-without-a-zone` (new; budget.py) | `test_r91_f7_a_cap_without_a_zone_beside_a_cap_override_…[RUNNING-one folder-+00:00]` | an assert, `T:2861` (the caps' dict `== {'raised': 'TypeError'}`) |
| `R93-m-vm5-orphans-jsonl-not-flushed-after-each-line` | `test_r91_f4_each_orphans_line_is_on_disk_…` | an assert, `T:2509` |
| `R94-m-vx2-orphans-line-flushed-only-when-its-stop-is-confirmed` | `test_r91_f5_the_line_of_a_stop_that_is_not_confirmed_…` | an assert, `T:2544` |
| `R94-m-vy2-orphans-line-flushed-only-when-its-stop-action-was-accepted` | `test_r91_f6_the_line_of_a_stop_whose_action_v2_refused_…` | an assert, `T:2579` |
| `R94-m-vx4-a-cap-that-cannot-be-compared-is-skipped` | `test_r91_f5_one_pod_id_in_two_kit_folders_…[RUNNING-no zone-bad cap read first]` | `pytest.raises`, `T:2755` (`DID NOT RAISE <class 'TypeError'>`), as before this round |
| `R94-m-vy4-a-cap-without-a-zone-is-read-as-utc` | `test_r91_f6_caps_without_a_zone_…[RUNNING-both folders, later cap read first]` | an assert, `T:2809` |

Each `killed_by` of the two new entries is the first failing test of a real run (`F7/first-run/g7a-killed-by.json`,
`F7/gf7-killed-by.json`). Four mutants now share the flush line as their find text, each with another mutation.

**Earlier mutants whose find text lies in a changed line: none.** M (`rp-fix3-scratch/touched_mutants.py` over the
four specs against `F7/before`): no earlier find text touches a changed line. The only changed lines in a file that
a spec mutates are docstring lines of `host.py` and `budget.py` and the comment at `KIT/budget.py:42`.

**27 more, run because their code or their tests stand next to this round's: 27 of 27 killed** (`F7/gx7-0*.json`,
`F7/ids-extra.txt`): every gated mutant of `caps_by_pod_id`, `pending_intents`, `hours_left` and `lock` (the three
`R91F2-m-rw2-*`, the four `R91F2-m-bw1-*`, the three `R91F3-m-rx1-*`, `-rx2-`, `-rx3-`, the two `R93-m-vm8-*`,
`R94-m-vx3-…`, the two `R93-m-vr9-budget-lock-*`, `R93-m-vt6-…`), of `orphan` and `stops_text`
(`R91F3-m-rx4-…`, the two `-rx7-`, `R93-m-vm4-an-accepted-stop-action-counts-as-confirmed`), the three on
`Failure` lines (`R91-m-error-text-kept`, `R91-m-no-reply-text-kept`, `R91-m-create-result-raw-unexpected`), and
the two document or file mutants of round 6 (`R94-m-vy5-…`, `R94-m-vy3-…`). None of the 27 is killed first by a
round-7 test, and each `killed_by` names the same test function as the run (M; three older entries lack the
case's bracket).

| Run (final bytes) | Command (from `B`) | Baseline | Result |
|---|---|---|---|
| gated, 7 ids, 3 shards | `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F7 gf7 gated 3 @F7/ids-required.txt` | 3 × exit 0, 445 passed | 7 killed; 95 s; exit 0 |
| gated, 27 ids, 6 shards | `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F7 gx7 gated 6 @F7/ids-extra.txt` | 6 × exit 0, 445 passed | 27 killed; 167 s; exit 0 |

**The spec check (M: `rp-fix4-scratch/check_specs.py KIT`, exit 0):** every find text occurs exactly once in its
file, no id is twice, no mutant is a no-op: gated **306** (304 + 2), rules **257**, runner 151, scorer 292. The 304
earlier gated entries are equal and in order, and the `note` starts with round 6's note (M: compared with
`F7/before` as parsed); the file keeps the `json.dumps(indent=1)` form. `add_fix7_mutants.py` also checks that
neither new mutant gives the same mutated file as an earlier entry.

**Not run in this round:** the other 272 gated mutants, and the rules, runner and scorer specs (R-95: the lead runs
every whole spec on the merged bytes). The lead's full-run commands are those of F4.4; the gated spec now has 306
(shards of 14: 0 to 21).

## F7.5 Syntax trees, scanner and greps (M)

- **No code token changed in `budget.py` or `host.py`.** Against round 6's bytes (`F7/before`, copied before the
  first edit; its 14 hashes equal F6.6). `S/scripts/ast_cmp.py` (the tree without docstrings, per top-level node;
  the comment tokens): `budget.py` 24 nodes, tree equal, 16 comment tokens of which one differs (the comment at
  `:42`); `host.py` 80 nodes, tree equal, 46 comment tokens, all equal. `F7/code_tokens_cmp.py` (the token stream
  without comments, line filler and docstring tokens): `budget.py` 1,190 tokens, equal; `host.py` 4,611 tokens,
  equal. Output: `F7/ast-compare.txt`.
- **Scanner.** `PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` on a `cp -pR`
  copy of the kit (deleted after), under the sandbox: exit 0 for the markdown and the `--json` form
  (`F7/scanner-fix7.md`, `F7/scanner-fix7.json`). **REST v1 hits in live code without a marker: 0.** The 12 REST v1
  hits without a marker are all in comments or documents, as in round 6. Kept on purpose: the same 3 GraphQL sites
  (`account.py:43`, `budget.py:45`, `:178`; the last moved with the longer docstring). REST v1 hits with a
  marker outside `tests/`, in live code: 0. Against round 6's JSON: the five file lists are equal, and the only
  difference is 5 more MARKED field-name hits (the record key of the status: 3 in the new tests, 2 in
  `R95-m-vz1`'s texts).
- **The account's figures.** `grep -rnIiE` over the kit's 64 files for the balance in its three forms, the spend
  rate and both billing mode values: 0 account values (the 10 matching lines are the same other numbers as in
  rounds 5 and 6: `$19.41` in `RULES-78B.md:62`, `:127` and `tests/test_rules_78b.py:57`; seconds and milliseconds
  in `measured-basis-78b.json`, 7 lines). **`grep -rnIiE 'limit[^a-z0-9]{0,12}80\b'`: 0 lines.** Every `spendLimit`
  value in the kit is 55 (4 lines). The route field names stand without a value (`budget.py:19`,
  `README.md:167-168`, the documents test).
- **Pointers to the 24 Nov create.** `grep -rnIi` over the kit for the name parts of that create's folder and
  host, the other worktree's name parts, the port script, the trace's and the proof's file names and "side
  project" in four spellings: 0 lines. One line holds "the side paper" (`judge_pod_stage1/bundle.py:7`: HEAD's
  words, unchanged, no name and no pointer to the create; the re-verifier's note). The date in seven other forms: 0
  lines. **Every "24 Nov" (9, in `host.py` 2, `README.md` 3, `T` 4) lies inside "the account's last create (24 Nov
  2026, over REST v2)"** (M: counted over the text with line breaks folded). No kit file points to a report or a
  scratch folder. Output: `F7/greps-fix7.txt`.
- **The diff.** `F7/round7.diff` (436 lines) is the whole diff of the six files against round 6's bytes: `T` +231
  −9, `budget.py` +20 −7, the gated spec +19 −1, `README.md` +8 −6, `host.py` +4 −2, `RULES-78B.md` +2 −2.

## F7.6 Files changed in this round, with SHA-256 (M: after the last run)

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/README.md | d6ac2eda921d3d3a9752e626db2f210072e9b52f42dc06f757821f17e935059b |
| runkit/stage1-78b/RULES-78B.md | 7f3ab0c6b90b6911d31128949f10ab03fe22994d8f913e29d01772af2e68c69f |
| runkit/stage1-78b/budget.py | 7f2d3e98ce53af89e3d9114d93baa04af272c3537ef53503126e7b1fe05fa754 |
| runkit/stage1-78b/host.py | 3c81c917817a6c2c4a85ad935af97f8bf56e2237f0914810b88642424cd486e1 |
| runkit/stage1-78b/tests/test_gated_78b.py | 3d192ccf7a623799ac9288894bf886024e1f38b24a07a90f01cac834f1fc5b2d |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | 9b7b565b4c24ac93140a5eeb48739236c05f4a86ab288e1f653ab661c19b8b21 |

Not changed in this round (M: byte-equal to `F7/before` and to F6.6): `rules_78b.py` a1add998…, `account.py`
d3d89c28…, `COPY-MANIFEST.json` c7a1f745…, `tests/test_rules_78b.py` ac662d2b…,
`tests/mutation_spec_rules_78b.json` 3ca28347…, `tests/test_pp10_guard.py` 9b9fab83…,
`tests/test_stage1_runkit.py` 3b2f5d6c…, and the fixture 68f6a67e….

`F7/sha-before.txt`, `F7/sha-after.txt` (taken before the final suites and the final mutation run) and
`F7/sha-final.txt` hold the lists; after equals final. `git status` in WS: the same 13 modified files and 1 new
file, HEAD 5469c6a, no commit; ignored: `tmp/` only; `git diff --quiet 5469c6a -- runkit/stage1-olmo scripts
experiments tests tools`: exit 0; no `__pycache__` and no `.pytest_cache` under `runkit/`.

## F7.7 Commands run, with exit status

`PY`, `SB` as in the first brief. `date -u` ran in its own command before each time written here. No command was
moved to the background.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the two briefs (R-95 in full), `rp-verify6.md`, "Fix round 6", the re-verifier's probe file, mutant file and scripts, round 4's and 6's scripts read; `git status`; 14 hashes against F6.6 | 0 | WS equals F6.6 |
| 2 | 13 files copied to `F7/before`; `shasum` to `F7/sha-before.txt` | 0 | before the first edit |
| 3 | greps for pinned sentences and for pins of `RULES-78B.md` (its two SHA-256 values over the worktree); `python3 -B F7/find_counts.py KIT`; an inline count of the specs' families and of the rules tests | 0 | F7.1, item 6 |
| 4 | `python3 -B F7/edit_7.py KIT` (14 replacements; each find text is checked for its count before anything is written) | 0 | `host.py` 1, `budget.py` 3, `README.md` 3, `RULES-78B.md` 2, `T` 5 |
| 5 | `python3 -B F7/add_fix7_mutants.py KIT`; `python3 -B rp-fix4-scratch/check_specs.py KIT`; `touched_mutants.py` × 4; the earlier entries compared with `F7/before` | 0 | gated 306; no earlier mutant in a changed line |
| 6 | `SB PY -B -m pytest … test_gated_78b.py -k "r91_f7 or r91_f6 or r91_f5 or r91_f4"` | 1 | 1 failed, 56 passed: the round-4 documents test's family set lacked `R95` |
| 7 | `python3 -B F7/edit_7b.py KIT` (one line, `T:3111`); `SB PY -B -m pytest … test_gated_78b.py -k r91` | 0, 0 | 236 passed |
| 8 | `SB PY -B S/scripts/probe_z.py B/ws-rp … F7/probe/test_f7_probe.py.txt … test_f7_probe` (a scratch copy; deleted) | 0 | 18 passed: F7.1 |
| 9 | `SB PY -B -m pytest … runkit/stage1-78b/tests` (first) | 0 | 921 passed |
| 10 | first mutation run: `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F7/first-run g7a gated 3 @F7/ids-required.txt` | 0 | 7 killed; 86 s |
| 11 | `python3 -B` inline: the two documents' counts against the files (`F7/counts-measured.txt`) | 0 | F7.1, item 6 |
| 12 | hashes to `F7/sha-after.txt`; `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F7 gx7 gated 6 @F7/ids-extra.txt` | 0 | 27 killed; 167 s |
| 13 | `SB PY -B S/scripts/teeth_z.py gated B/ws-rp … KIT <4 ids>` and `<3 ids>` (two jobs of one foreground command; the scratch copies deleted) | 0, 0 | F7.4's last column |
| 14 | `SB PY -B F7/one_test_under_mutants.py B/ws-rp … test_r91_f7_the_line_of_every_kind_of_stop <4 ids>` | 0 | the new test alone fails under each flush mutant |
| 15 | the greps of F7.5 (one command, to `F7/greps-fix7.txt`) | 0 | F7.5 |
| 16 | the scanner on a copy, markdown and `--json` (the copy deleted); its hits against round 6's JSON by kind | 0, 0 | F7.5 |
| 17 | `PY -B -I S/scripts/ast_cmp.py` and `PY -B -I F7/code_tokens_cmp.py` on `budget.py` and `host.py`; `cmp` of the 7 other files | 0 × 4 | F7.5, F7.6 |
| 18 | `SB PY -B -m pytest … runkit/stage1-olmo/tests` | 0 | **762 passed** |
| 19 | `shasum -c F7/sha-after.txt` (0 differ); **final** `SB PY -B -m pytest … runkit/stage1-78b/tests`; 7 single `-k` runs; 3 `TZ` runs | 0 × 11 | **921 passed**; each test alone; 3 × 268 passed |
| 20 | **final** `PY -B rp-fix4-scratch/run_ids.py B/ws-rp F7 gf7 gated 3 @F7/ids-required.txt`; the reports' spec and tree hashes against the final bytes | 0 | **7 killed**; 95 s; 72 hashes equal |
| 21 | `check_specs.py KIT`; `git status --short --ignored`, `git rev-parse HEAD`, `git diff --quiet 5469c6a -- …` (each with `--no-optional-locks`); `find … __pycache__`; `F7/round7.diff`; `F7/sha-final.txt` | 0 | F7.4, F7.6 |

After command 7 no file of WS changed: commands 8 to 21 ran on the final bytes.

## F7.8 What I did not check, and open points

Not checked:

- **The whole specs.** I ran 34 of the 306 gated mutants and none of the rules (257), runner (151) and scorer
  (292) specs. No file that those three specs mutate, and none of their test files, changed in this round (M:
  F7.6), but I did not run them.
- **The main checkout.** It never got these bytes. Both suites and every mutant ran in WS and in copies of WS.
- **The live API.** Nothing here was checked against it. Not provable here, as before: a real create, stop and
  SSH; `cost` in a live 201 reply of this kit; a real second page; the in-pod stop on a v2-created pod.
- **Real records.** I did not scan the real `pod.json`, `cap-override.json` and `create-intent.json` files for a
  cap without a zone, a cap that is not a text, or an override without a zone. The round-4 re-verifier's scan (0
  caps without a zone in 64 real `pod.json`) is the only measurement, and it is not mine.
- **The 24 Nov create's folder and the other worktree.** Not opened. The name parts I looked for are those that
  `rp-verify3-regress.md` prints. A pointer in words I did not think of is not held by any test (F6.8 point 4).
- **`RULES-78B.md` beyond the two rows' counts.** I searched both documents for a number next to "tests",
  "mutants", "passed", "killed", "cases", "spec" or "suite" (`F7/find_counts.py`) and read every hit. A count
  written in words, or far from those words, would not be found.
- **The docstring sentences of F7.2 point 5** are measured by a probe in a scratch copy, not held by a kit test.
- **Mutants of my own beyond the two.** I wrote no further mutants against the new tests. One reading of the new
  flush test's strength is F7.1's "ends the series" run; it is not a proof that no flush condition passes.

Open points for the lead:

1. F7.2's five points (the second mutant; item 6's wording; the two more test lines; the documents test's other
   kits and trip wire; the docstring's two more sentences).
2. `budget.pending_intents()` and a cap that is not a text (F7.2, "Not changed"): two more places where a
   malformed cap ends the guard non-zero. Both are the safe side; neither has a sentence or a test.
3. Still open from rounds 5 and 6: VX-1 (the main checkout must get the bytes before the whole check run counts),
   the import inside `launch_allowed`, `README.md`'s "and with `limit=1`" (R-95: keep).

## F7.9 Short summary

| Id | State |
|---|---|
| VZ-1 (item 1) | fixed: one test, four pods in one listing, one per kind of stop, in four orders; `R95-m-vz1-…` killed on an assert; `R93-m-vm5`, `R94-m-vx2`, `R94-m-vy2` still killed on an assert, each by its own test |
| VZ-2 (item 2) | fixed: `Failure`'s docstring names the three places it is built; docstring only |
| VZ-3 (item 3) | fixed: `lock()`'s docstring and `CAP_FALLBACK_H`'s comment, the re-verifier's words; docstring and comment only |
| VZ-4 (item 4) | fixed: the README names `test_r91_f2_*` and `test_r91_f7_*`, and `R95-m-*` in its one list of gated families |
| VZ-5 (item 5) | fixed: the full statement, cases (a) to (c), in `caps_by_pod_id()`'s docstring; R-94's README sentence word for word with a new bracket that is true in all three; one test (8 cases) for case (c); `R95-m-vz5-…` killed on an assert; no code change |
| item 6 | fixed: `RULES-78B.md`'s two rows say 72 tests and 257 mutants beside the rows' own 36 and 103; `README.md` has no false count; no test or manifest pins `RULES-78B.md`'s bytes |

Rejected: none. Not done: none.

**Suites (M):** 7-8B kit 921 passed (908 before); stage-1 kit 762 passed. Both under the network-deny sandbox.

**Mutants (M), all killed, none invalid, each baseline exit 0 with the same command:** new:
`R95-m-vz1-orphans-line-flushed-only-when-the-pods-status-was-read` (host.py) and
`R95-m-vz5-the-overrides-comparison-skips-a-recorded-cap-without-a-zone` (budget.py). Run again: `R93-m-vm5-…`,
`R94-m-vx2-…`, `R94-m-vy2-…`, `R94-m-vx4-…`, `R94-m-vy4-…` and 27 more (F7.4). No earlier mutant's find text lies
in a changed line; none was re-targeted.

**The spec check (M):** 306, 257, 151, 292; every find text exactly once, no id twice, no no-op.

**Greps and scanner (M):** 0 figures of the account; 0 lines for `limit[^a-z0-9]{0,12}80\b`; 0 names or paths of
the 24 Nov create; 9 of 9 "24 Nov" inside the phrase; 0 REST v1 call sites in live code without a marker.

**Syntax trees (M):** `budget.py` and `host.py` without docstrings equal round 6's; the code token streams are
equal (1,190 and 4,611 tokens); one comment differs, in `budget.py`.

**Changed files with SHA-256:** the table in F7.6 (6 files). The whole diff: `F7/round7.diff`.
