> **Lead's note (General Implementation XII, 28 Nov 2026 11:03 UTC).** The lead's decisions on these findings bind fix round 4. They are in the round-3 brief, `B/lead/rp-fix3-brief.md`, section "Round 4: the lead's decisions on the round-3 verifiers' findings" (ruling R-93). Read that section before you fix anything.

# rp-verify3-money: adversarial check of the R-91/R-92 change, money safety (for General Implementation XII)

Status: **DONE.** Started 2026-11-28 09:42 UTC, written 2026-11-28 10:46 UTC. One verifier, no sub-agent. Writes only
under `B/reports/rp-verify3-money*`. No network call, pod, spend, install, download, commit or git state change. No pod
env and no token was printed or saved (my fakes use synthetic canaries only). Nothing was written or run in the main
checkout; three read-only looks there are listed in section 8 (commands 15 and 16).

Tags: M measured, R path:line, E estimate, I inference. `KIT` = `runkit/stage1-78b`, `S` =
`B/reports/rp-verify3-money-scratch` (scripts in `S/scripts`, result files in `S/out`), `C` = my `cp -pR` copy of
`B/ws-rp` with its `.git` file removed (deleted at the end, with the probe copies). Line numbers are WS's final files
(SHA-256 in section 8).

## 0. Verdict

**VERIFIED_WITH_MINOR.** I found no defect in the R-91/R-92 code that loses money or leaves a pod unseen. Every probe
of the six items passes on the final bytes, and my probes are not blind: each fails when the rule it holds is broken
(20 probe-against-mutant runs, section 6).

- **Probes (M):** 4,510 cases in six probes. 4,503 pass. The 7 that fail are findings VM-1 (4 cases) and VM-2
  (3 cases); they are nits.
- **Suite (M):** the 7-8B kit suite in my copy, under the network-deny sandbox: **848 passed**.
- **My mutants (M):** 21. **18 killed, 3 survived, 0 invalid.** The 3 survivors survive the whole kit test folder too
  (848 passed under each). For each survivor the code is right (my probes hold the rule): rules without a test (VM-4).
- **The lead's mutant** `R92-m-rules-price-not-above-zero-allowed`, with the kit's own rules runner: killed (M).
- **Two points need the lead's decision before the first launch. Neither is a defect of R-91/R-92:**
  - VM-3: the live price is $2.19/h (M, three sources), above the guard's planning price $1.85/h and the "measured"
    $1.79/h. Each new pod, each intent and each extension is counted 18.4% low until the pod is in the listing.
  - VM-6: the in-pod stop timer (the money backstop) has not been proven since REST v1's host name went away.

8 findings: 3 minor (VM-3, VM-4, VM-6), 5 nit (VM-1, VM-2, VM-5, VM-7, VM-8). Section 7.

## 1. One rule for what a price is

Probe `S/scripts/probe_price.py` (M, `S/out/probe-price.json`: 286 cases, 7 failed; table in
`S/out/probe-price-table.json`). 33 values through `host.price_allowed`, `budget.counted_price` and
`rules_78b.price_allowed`, each compared with the rule written by hand; then each value end to end: as the `cost` of a
listed RUNNING pod (the budget), and as the `cost` of a create's 201 reply (the guard).

| Value | host.price_allowed | budget.counted_price | rules_78b.price_allowed |
|---|---|---|---|
| None, True, False, `'2.19'`, `''`, `[2.19]`, `{'usd': 2.19}` | False | 10.0 | False |
| NaN, +inf, -inf | False | 10.0 | False |
| 10**400, -10**400 | False | 10.0 | **raises OverflowError** (VM-1) |
| 10**308 (an integer a float can hold), 1e308 | False | the value itself | False |
| 0, 0.0, -0.0, -0.01, -1 | False | 10.0 | False |
| 5e-324, 1e-12, 0.0003 | True | the value itself (**a 15 h pod counts $0.00**, VM-2) | True |
| 0.00034, 0.01, 1.79, 1.85, 2.19, 2, 10, 10.0 | True | the value itself | True |
| 10.000000000000002, 10.01, 11 | False | the value itself | False |

- **Agreement (M):** the guard allows exactly the values that the budget counts as they are and that are at most $10.
  `host` and `budget` agree on all 33 values. `rules_78b` agrees on 31 and raises on the two huge integers.
- **Counted at $0 (M):** only a positive price under about $0.00034/h (15 h x price rounds to 0.00). None, 0, a
  negative number, NaN, an infinite number, text, a boolean and a too-large integer all count at $10/h: 150.00 USD for a
  15 h pod. A price above $10 counts as itself (1e308 gives an infinite committed spend and exit 3; `S/out/probe-misc.json`).
- **A pod left running without a price (M):** none of the 33 values. A create whose reply carries a value that is not
  an allowed price is stopped at once (calls: list, create, action, read), with `price-guard-stop.json`; the 14 allowed
  values (the tiny ones too) are kept.

## 2. host.create(): every exit path

Probe `S/scripts/probe_create.py` (M, `S/out/probe-create.json`: 612 cases in 108 runs of `host.py create` and 8 direct calls, 0 failed). My own fake behind
`urllib.request.urlopen`; `host.save` and each API call are logged in order, and the host folder is listed at each
call.

| Path | Runs | Result (M) |
|---|---|---|
| P1 the usual create (cost 2.19) | 1, and a second create | Order: list, `create-intent.json`, POST /pods, `create-result.json`, `pod.json`. At the POST the folder holds the intent and the timer settings only. Intent: 5 keys, no `env`, names only. Result: `utc`, `status` 201, `pod` with the 12 record keys. `pod.json`: the 12 keys and `host`, `created_utc`, `cap_stop_utc`. No stop. A second create refuses with no call. |
| P2 the price guard: 14 costs (0, 0.0, -0.0, -1, -0.01, None, absent, 10.01, 12, NaN, inf, True, `'2.19'`, 10**400) x 4 stop results | 56 | Order: ..., `pod.json`, the stop action(s), the read(s), `price-guard-stop.json` (3 keys; `stop` has 5). The exit text is `price <repr>/h is missing, not finite, not above $0 or above $10.00/h; stop confirmed: <True or False>`, and the True or False equals the fake pod's real state in all 56 runs: confirmed (1 action, 1 read); action accepted but the pod stays PROVISIONING (1 action, 12 reads, False); every action 409 (5 actions, 12 reads, False); every action 500 but the pod reads EXITED (True). `pod.json` stays; no orphan record, no new suffix, no delete. The budget goes on counting the pod unless it reads EXITED. |
| P3 a failed reply, no pod afterwards: 19 replies (400, 402, 403, 409, 413, 422, 429, 500, 503 with a gateway page, 202 queued, 200 with a list, with no body, with text, 201 with `{}`, with `id` null, with `id` empty, no reply by URLError, timeout, reset) | 19 | 3 sleeps of 20 s and 3 listings, then `pod creation failed (<status>); see create-result.json`. `create-result.json` holds the status and no reply text (`pod.error` only, or the 12 keys of nulls under 200/201). No `pod.json`, no stop; the intent stays and the budget counts it at $1.85/h until its cap. |
| P4 a failed reply, the pod is there at look 1, 2 or 3: 7 kinds (one pod stopped; one in ERROR; two stopped; two with one in ERROR; two in ERROR; one that reads EXITED already; one TERMINATED) | 21 | One stop sequence and one `orphans.jsonl` line a pod (5 keys; `why` names the reply's status). `attempt.txt` is `-r2`. Exit: `the create reply failed but the pod exists: it was stopped: stop confirmed for N of N (orphans.jsonl)` only when every pod reads EXITED, else `... NOT every stop is confirmed: stop confirmed for K of N (orphans.jsonl)`; K and N equal the fake's state in all 21. |
| P5 the reconcile exits inside create | 7 | `pod.json` exists: refused with no call and no write. A listing that fails or is not whole (500, 429, no reply, a bare list, no pagination, hasNextPage true without a cursor): `cannot list pods (<status>)` before the intent and the POST. |
| P6 the listing fails during the looks | 1 | `cannot list pods (503)`; the intent and the result stay. The text does not say that a create was sent (v1's behaviour; the next reconcile finds the pod). |
| P7 the timer settings child fails; P8 no key | 2 | No intent, no POST; no call at all without the key. |
| `stops_text` by hand | 8 lists | all confirmed: "it was stopped: ... N of N"; some or none: "NOT every stop is confirmed: ... K of N"; zero pods: "NOT every stop is confirmed: stop confirmed for 0 of 0" (not reachable: both callers call `orphan()` only with pods, R: `KIT/host.py:362`, `:421`); only the value `True` counts. |

**No env value in a file or a printout (M):** in every run the reply canary (in each fake pod's `env`, `args`, `cmd`,
`template` and in each error text) is in no file of the kit copy, no stdout, no stderr and no exit text. The request
canary (in every env value sent and in `ssh/key.pub`) is only in my two input files (`ssh/key.pub`,
`timer-settings.json`, which the settings tool itself writes). R: `record_of()` copies `id`, `name`, `gpu`, `cost`,
`startedAt`, `disk` and `mounts.persistent.size` as they are, without a type check (`KIT/host.py:211-215`); `env` is
never read.

## 3. reconcile() and orphan()

Probe `S/scripts/probe_orphan.py` (M, `S/out/probe-orphan.json`: 2,087 cases, 0 failed).

- **R1, 227 listings:** 1 to 8 pods of the host's name in every single status and every pair of 8 statuses (RUNNING,
  PROVISIONING, STARTING, ERROR, EXITED, TERMINATED, an unknown name, null), on pages of 1, 2, 3 and 100, between 8
  pods that must be left alone (another host's name, the next suffix's name, upper case, a trailing blank, no name,
  a longer and a shorter name, the stopped canary). In every listing:
  - each pod of the name gets its stop action (1 when v2 allows the stop, 5 when it answers 409) and one
    `orphans.jsonl` line, in the listing's order, with its own `confirmed`;
  - no other pod gets an action or changes status;
  - every page is read once, with `includeClusterPods=true` and `limit=100` on each;
  - `attempt.txt` moves once;
  - the exit text gives K of N as the fake's state has it, and "it was stopped" only for K = N;
  - the budget goes on counting each pod of the name that is not EXITED or TERMINATED.
- **R2, the suffix:** one move for three pods, from no file, an empty file, `-r2`, `-r9`, `-r10`, `-r41` (to `-r2`,
  `-r2`, `-r3`, `-r10`, `-r11`, `-r42`). The orphan exit does not archive the intent. The next reconcile is clean:
  it archives the intent and stops nothing.
- **R3:** with no pod of the name the three earlier records are renamed, never deleted. With a listing that is not
  whole (page 2 fails, has no pagination, or repeats its cursor) and a pod of the name on the last page: refused,
  nothing archived, nothing stopped.
- **R6, R7:** a pod of the name without an id does not keep the others from being stopped ("1 of 2"); a cluster
  member pod of the name is found.
- **R8, an accepted stop that is never confirmed** (v2's status is the observed state): the action answers 200 and
  the pod stays RUNNING, or goes to STARTING, ERROR or TERMINATED. Reconcile says "NOT every stop is confirmed: ... 1
  of 2"; a create whose reply failed says "... 0 of 1". Right in all 8 cases. No kit test holds this (VM-4).
- **R5 (observation, VM-5):** during the stops, no `orphans.jsonl` line is on disk; all lines are written when the
  last stop ends (M: 0 lines at each of 6 stop actions; the second pod's stop slept 255 s).

My first run of this probe showed 4 failed cases. They were an error in my own case (one of the "other" pods has the
host's NEXT name, so after the suffix moved the kit rightly stopped it). Corrected; the kit's behaviour was right.

## 4. budget.projection(), budget.py check, account.py

**In process, the clock held** (`S/scripts/probe_budget.py`; M, `S/out/probe-budget.json`: 1,225 cases, 0 failed).
Each expected row, the committed sum and the free balance are computed by hand, without `budget.py`'s functions.

- **B1, 1,134 cases:** 21 statuses x 11 prices x 10 caps (the full price list on three caps). Counted: every status
  but the exact texts EXITED and TERMINATED. That includes ERROR, an unknown name, null, no status, `exited`,
  ` EXITED`, `EXITED `, `Terminated`, the empty text, 0, False, a list, an object, QUEUED, STOPPED and DEAD. Hours: the
  remaining cap for a cap 2, 8.5, 15.5, 20, 40 and 100 h ahead (caps above 15 h count in full); 15 h for no record
  and for a cap one second ago, at this second or four days ago. Price: the rule of section 1.
- **B4, 84 cases:** 14 forms of `cap-override.json` x the `+00:00` and `Z` form of the recorded cap x 3 status and
  price pairs. Later (the `Z` form, the `+00:00` form, one second later, 40 h over a 20 h cap, another zone at the same
  instant, later over a passed cap): the override counts. Earlier, equal, no `stop_at_utc`, null, empty: the recorded
  cap counts. A passed override over a passed cap: 15 h.
- **B2:** 10 folders beside this kit, 6 that are kits (`gate-b-olmo`, `gate-b-olmo-3`, `stage1-olmo`,
  `stage1-olmo-copy2`, `family-probe-x`, `family-probe-s78-llama31-8b-0`) and 4 that are not (`other-kit`,
  `stage1-78b`, `probe-family-x`, `Family-Probe-y`), and a file named `family-probe-a-file`. Each folder holds a pod
  with a recorded cap (one with a later override) and four intents (a cap ahead, no cap, a passed cap, one with a
  `pod.json` beside it). 30 rows on pages of 3: committed 923.63 USD, by hand 923.63. A kit's pod counts to its cap; a
  pod recorded in a folder that is no kit counts 15 h; a kit's intent counts at $1.85/h (to its cap, 15 h without a
  cap, 0 h after it); no intent of a folder that is no kit, and none with a `pod.json` beside it.
- **B5:** the guard's exit at the cent above and below, and no env text in `budget-checks.jsonl`.

**The scripts' real exit statuses** (`S/scripts/probe_scripts.py` with `S/scripts/drive.py`, which runs the kit's
script as `__main__` in a child process; M, `S/out/probe-scripts.json`: 258 cases, 0 failed).

- **A whole listing:** `budget.py check` exits 0 or 3 with one `budget-checks.jsonl` line. At the exact boundary
  (2 h x $1.50, balance 9.00: exactly the $6 reserve is left) the exit is 0; one cent less gives 3. Exactly 50 pages is
  a whole listing; 51 pages refuses after 50 requests.
- **35 listing faults**, each through four scripts: page 1 with 500, 401, 403, 413, 422, 429, 503 with a gateway
  page, no reply, a timeout, a reply cut short; page 2 of 2 with 500 and with no reply; page 3 of 3 with no reply
  and with 429; a bare list (v1's form); no `pagination`; `pagination` null or a list; `hasNextPage` as the text
  `false`, null, 0 or absent; `hasNextPage` true with a cursor that is null, empty, a number or the same twice; an
  item that is not an object; `pods` null or an object; a whole listing under 206 or 201; a 200 body that is not JSON,
  is empty or is `null`; 60 pods on pages of 1.
  - `budget.py check`: exit 1 in each (never 0, never 3), no `budget-checks.jsonl` line, nothing "allowed" printed.
  - `budget.py`: exit 1, no projection printed.
  - `account.py`: exit 1; `account-latest.json` holds `"pods": null` and a `pods_status` that is not 200; the summary
    prints `"pods": null` and `"running": null`; the text says the pods are NOT known.
  - `host.py create`: exit 1, no POST, no intent.
  - No reply text is printed or saved in any of them.
- **9 GraphQL faults** (500, errors without data, `data` null, `myself` null, `clientBalance` null, a text or
  absent, a body that is not JSON, no reply): `budget.py check` exits 1 (never 0 or 3), no log line.
- **No key:** each script exits 1 with no call.
- **`account.py` on a whole listing:** 4 pods over 2 pages (one a cluster member); `running` is the three that are not
  EXITED, one of them without a price. An empty whole listing gives `"pods": []` and 0.
- **`host.py`'s exits as `launch.py` reads them:** create 0 with `pod.json`; reconcile 1 with the orphan text on
  stderr (and 5 actions, 12 reads, sleeps 5, 10, 20, 40, 60 and 12 x 10 for a pod in ERROR); reconcile 0 with no pod of
  the name; `stop` exits 0 for RUNNING, PROVISIONING, STARTING and for a pod that is EXITED already, 1 for ERROR,
  TERMINATED and a pod that stays RUNNING after an accepted action.

My first run of this probe showed 4 failed cases: my own scenario forced a third page that 3 pods on pages of 2 do
not have, so the listing was whole and the kit rightly answered. Corrected.

## 5. The live facts of 28 Nov replayed

Probe `S/scripts/probe_live.py` (M, `S/out/probe-live.json`: 42 cases, 0 failed). The shapes are exactly those of
`B/lead/live-read-v2-ws.out`: the pagination block `{"hasNextPage": false, "nextCursor": null}` (also as raw bytes
with `pagination` first), one pod with the 25 key names of the live reply, status EXITED, `cost` 2.19 as a float,
`runtime` null, `ssh` with `direct` and `proxy`, `mounts` with `persistent`; the 404 with `title`, `status`, `detail`;
balance 9.41. Run twice: `ssh.direct` null, and `ssh.direct` holding an address (the v2 file says it can stay on a
stopped pod; the lead rightly did not print it).

| Assumption in the code | Result (M) |
|---|---|
| `includeClusterPods=true&limit=100` is one request without a cursor | yes: one request, exactly `/pods?includeClusterPods=true&limit=100` |
| the pagination block ends the listing | yes: `pods_listing()` gives 200 and one record |
| `record_of()` of the live pod | equal to the lead's printed record, key for key (both `ssh.direct` forms: no SSH address for the stopped pod) |
| cost 2.19 on an EXITED pod with runtime null | not counted as running; 2.19 is an allowed price and counts as 2.19 |
| the 404's error fields | `{"error": {"fields": ["title", "status", "detail"]}}`, a `Failure`, no text kept |
| `budget.projection()` | equal to the lead's measured output (balance 9.41, nothing running, committed 0, free 9.41) |
| the guard at balance 9.41 | `check 8.5 1.85` and `check 12.5 1.85` exit 3; the longest cap it allows is 1.84 h |
| reconcile for this kit's host | leaves the canary alone |
| `host.py stop` of the pod that is EXITED already | v2 answers 409 to each of 5 actions (135 s of sleeps), then the read confirms |
| a stop of an id that answers 404 | not confirmed, no status seen |
| a create whose 201 reply has the live shape with cost 2.19, PROVISIONING | kept (2.19 is at most $10); once listed it counts at 2.19/h |

**The price (M, VM-3).** Three sources give $2.19/h for this GPU on the secure cloud:
- the v2 listing's `cost` on the canary (the lead, 28 Nov);
- the v2 catalog's secure price (the lead, 28 Nov);
- the canary's own `create-result.json`, written on 24 Nov over REST v1: status 201, `costPerHr` 2.19, `desiredStatus`
  RUNNING (M: my read-only look, `tmp/family-probe-sp-heldout-canary-20261124/hosts/sp-ho-canary/`, record keys only).

So v2's `cost` equals v1's `costPerHr` for the same pod (this supports R-91's mapping), and the price was 2.19 at
create time on 24 Nov already. R: `KIT/rules_78b.py:82-83` (`PLANNING_PRICE_USD = 1.85`; `RATE_USD = 1.79`, "M: every
create-result.json costPerHr"), `:114` (`GPU_PRICE_USD = 1.79`, "all 17 pods"). M: a new pod's need in the launch
check is 15.73 USD for the 8.5 h cap and 23.12 USD for 12.5 h; at 2.19/h the full caps cost 18.61 and 27.38 USD: 2.88
and 4.26 USD more with rounded terms (E, by hand: 8.5 x 0.34 = 2.89 and 12.5 x 0.34 = 4.25), 18.4%.

## 6. Anything else in the diff; tests and mutants

**The suite (M):** `runkit/stage1-78b/tests` in `C` under the sandbox: 848 passed (145 s), and again 848 as the
baseline of each whole-folder mutant run.

**My 21 mutants** (`S/out/my-mutants.json`; runner `S/scripts/run_my_mutants.py`, which uses the kit runner's own
`prepare`, command and verdict rule). Each shard's baseline ran the same command first and exited 0 (372 passed for
the gated command, 72 for the rules test file, 848 for the whole folder). Killed = exit 1 with a FAILED line and no
ERROR line. No run was invalid.

| Mutant | File | Verdict |
|---|---|---|
| VH1 the price guard's exit text says "stop confirmed: True" whatever the stop gave | host.py:433 | **survived** (the whole folder too) |
| VH2 `price-guard-stop.json` is written only when the stop is confirmed | host.py:431 | **survived** (the whole folder too) |
| VH30 an orphan exit counts a stop as confirmed when its action was accepted (200) | host.py:342 | **survived** (the whole folder too) |
| VH3 one look for the pod after a failed reply; VH4 no wait before a look | host.py | killed (2) |
| VH15 `stops_text` says "it was stopped" for zero pods | host.py | killed |
| VH23 a create whose pod was found and stopped exits "pod creation failed" | host.py | killed |
| VH24 the price guard only acts on a RUNNING reply | host.py | killed |
| VH25, VH26 the orphan check leaves a pod in ERROR, or in PROVISIONING, alone | host.py | killed (2) |
| VH27 the suffix does not move when no stop is confirmed | host.py | killed |
| VH28 a listing that is not whole exits 3 (the guard's own refusal code) | host.py | killed |
| VH29 `hasNextPage` true without a cursor ends the listing as if whole | host.py | killed |
| VB2 the guard refuses at exactly the reserve; VB3 a refused check writes no log line | budget.py | killed (2) |
| VB5 a pod above $10/h counts at $10; VB6 a priced pod counts at the planning price when that is lower | budget.py | killed (2) |
| VB7 the intents are dropped when a listed pod is counted | budget.py | killed |
| VA1 `account.py` exits 0 on a listing that is not whole | account.py | killed |
| VR2, VR3 `rules_78b.price_allowed` allows 0, or a negative price | rules_78b.py | killed (2) |

The lead's `R92-m-rules-price-not-above-zero-allowed`, with the kit's `tests/run_mutants_78b.py`: killed by
`test_10_zero_hold_guard`; baseline exit 0, 72 passed (M, `S/out/mut-lead-r92.json`).

**My probes have teeth (M, `S/out/teeth-*.json`).** 20 runs of a probe against a kit copy with one rule broken:
`probe_create` under VH1, VH2, VH3, VH24, the intent written after the POST, and `price > 0` dropped; `probe_price`
under the lead's mutant and `price > 0` dropped; `probe_live` without `includeClusterPods`; `probe_orphan` under VH25,
VH27, VH30; `probe_scripts` under VA1, VB2 and VH28's change; `probe_budget` under VB5, VB7, v1's "only RUNNING
counts" and "the override is ignored". 19 end with exit 1. One did not at first: `probe_scripts` under VB2 gave exit
0, because my boundary case was a cent away from equality; I added the exact case (balance 9.00, 2 h x $1.50) and it
then fails under VB2. In three runs (VH3, VH25, VH27) my probe stopped on its own error after the broken rule took
away a file or a pod it reads; the exit is 1 for the right reason, but those three are not clean FAIL lists.

**Looked at and found right (R, M where a probe is named):**
- The transport, the record mapping and the stop are as the earlier verifier measured; the bytes of `budget.py` and
  `account.py` are those of round 1 (SHA-256 in section 8).
- `host.py`, `budget.py`, `account.py`, `rules_78b.py` and `RULES-78B.md` in the main checkout are byte-equal to WS's
  (M: `cmp`, read only).
- `orphan()` returns its stops to its two callers only (R: `KIT/host.py:363`, `:422`).
- `rules_78b.price_allowed` has no caller in the kit's code (M: `grep`; only tests and documents name it).
- The cursor is quoted: my fake's cursor holds `&`, `=`, `/`, `+` and `|` and is valid only with the parameters that
  issued it; every multi-page case passes.

**Observed, not findings (M, `S/out/probe-misc.json`; each is older than R-91 and outside the changed lines):**
- `budget.py check 8.5` (one argument short), `budget.py check` and a misspelt `chek` print the projection and exit 0.
  The two callers pass both arguments (R: `KIT/launch.py:292`, `KIT/host.py:616`).
- `budget.py check -100 1.85` and a negative price are "allowed" (the need is negative). `nan` and `inf` hours give 3.
- A `clientBalance` of NaN gives exit 3 and of Infinity exit 0 (Python's JSON reader takes both words; a real server
  does not send them).
- One pod listed on two pages is counted twice (the safe side).
- A stop of a pod that is EXITED already costs 135 s of sleeps before the read confirms it (v2 answers 409; the
  earlier verifier's point).
- With a price guard stop, `pod.json` exists, so `launch.py` logs "created" and starts `orchestrate.py after-create`
  for the stopped pod (R: `KIT/launch.py:303-307`; it reads `pod.json`, not create's exit status). That path ends in
  "no SSH" and a stop of a stopped pod. No money is lost; v1 behaved the same.

## 7. Findings

In every finding below except VM-3 and VM-6 the kit's money rules do the right thing under my probes (M).

| ID | Severity | Where | What | Evidence | Fix |
|---|---|---|---|---|---|
| VM-1 | nit | KIT/rules_78b.py:717-721, :970-976; KIT/RULES-78B.md:169 | The three price rules are not one rule for an integer too large for a float. `rules_78b.price_allowed(10**400)` raises OverflowError; `host.price_allowed` gives False and `budget.counted_price` $10. RULES-78B.md (the line R-92 rewrote) says "never raises". `finite()` lets `math.isfinite`'s OverflowError through, so `launch_allowed(10**400, 1)` raises it too, against its docstring ("never a decimal or type error"). No kit code calls `rules_78b.price_allowed`, so no pod is affected today. | M: `S/out/probe-price.json` (4 failed cases); a direct call of `finite`, `price_allowed`, `launch_allowed`. Python's JSON reader gives such an integer for a 400-digit number. | In `finite()`, catch OverflowError and raise `Refused`. Add `not R.price_allowed(10 ** 400)` to `test_10_zero_hold_guard`. Or correct the two documents. |
| VM-2 | nit | KIT/host.py:377-378; KIT/budget.py:132, :160; KIT/rules_78b.py:974 | A positive price under about $0.00034/h is "a price" for all three rules: the create-time guard keeps the pod, and a 15 h pod at it adds 0.00 USD to the committed spend. The three agree, so this is not a disagreement; it is the one kind of value that counts a listed pod at $0. Not a real reply form (the catalog uses 0 for "no price", which counts at $10). | M: `S/out/probe-price.json` (3 failed cases: 5e-324, 1e-12, 0.0003; 0.00034 counts 0.01). | The lead's decision: leave it, or take a price under $0.01/h as no price in the three rules (the tests' 0.01 stays allowed). |
| VM-3 | minor | KIT/rules_78b.py:82-83, :114; used at KIT/launch.py:292, KIT/host.py:110, :616, KIT/budget.py:38, :106 | Outside the diff; the fixer's open point 1, now with a third source. The live price is $2.19/h. The guard's planning price is $1.85/h and the plan's "measured" price $1.79/h. So the launch check's need for a new pod, each pending intent, each extend-cap check and the funding rule count 18.4% (against 1.85) or 22.3% (against 1.79) too little, until the pod is in the listing, where it counts at 2.19. At the check's margin the last pod launched can take the balance left after full caps from $6.00 down to about $3.11 (8.5 h cap) or $1.75 (12.5 h cap) (E: 6 - cap x 0.34). The funding need's spent terms use $1.79 (`RATE_USD`), so the 1.25 contingency is partly used by the price alone. | M: v2 listing `cost` 2.19 and catalog secure price 2.19 (the lead, 28 Nov); the canary's v1 `create-result.json` of 24 Nov, `costPerHr` 2.19 (my read-only look); `S/out/probe-live.json` L10 (15.73 against 18.61 USD; 23.12 against 27.38 USD). | The lead's and the user's decision, before block 0 launches: a planning price at or above the live price (and the plan's rate), or a recorded acceptance. No code of R-91/R-92 needs to change. |
| VM-4 | minor | KIT/tests/test_gated_78b.py:750-786, :2154, :2302 (code: KIT/host.py:342, :431-433) | Survivors VH1, VH2, VH30. No test holds what a stop that is asked but NOT confirmed gives. (a) The price guard: all its tests end with a confirmed stop, so a text that always says "stop confirmed: True", or a `price-guard-stop.json` that is missing when the stop is not confirmed, passes all 848 tests. That text and file are what tell the operator that a pod without an allowed price is still up. (b) The orphan exits: RX-7's test has the 409 case (a pod in ERROR) only; a stop whose action v2 accepts (200) and whose pod never reads EXITED is not tested, so a count of accepted actions in place of confirmed stops passes all 848 tests. v2's status is the observed state, so this is the likely live form of an unconfirmed stop. | M: `S/out/mut-g0.json`, `mut-g1.json`, `mut-g4.json` (gated command) and `mut-k1.json` to `mut-k3.json` (the whole folder: 848 passed under each). The code is right: `probe_create` P2 (56 runs) and `probe_orphan` R8 (8 cases) hold it, and fail under the three mutants. | In section 4d: (a) a create with cost 0 and with 12 whose fake leaves the pod PROVISIONING after the stop (`after_stop`): the exit text ends "stop confirmed: False", `price-guard-stop.json` has `confirmed` false, `pod.json` stays, the budget counts the pod. (b) a reconcile and a failed-reply create with `after_stop="RUNNING"`: "NOT every stop is confirmed: stop confirmed for 0 of 1". Add the three mutants. |
| VM-5 | nit | KIT/host.py:326-330 | `orphans.jsonl` is written when the last stop ends, not after each stop: the handle is not flushed inside the loop. With v2 a stop that cannot be confirmed takes up to 255 s of sleeps a pod (135 s when the pod is stopped already), so a process that is killed during a later pod's stop loses the earlier pods' lines and the suffix move. No money is lost: the next reconcile finds the pods again. The buffering is older than R-91; v2's 409 made the window longer. | M: `probe_orphan` R5 (0 lines on disk at each of 6 stop actions, 255 s of sleeps). | `handle.flush()` after each line, or open the file for each line. |
| VM-6 | minor | experiments/durability/pod_timer/pod_timer.py:178, :349-356, :358-384; experiments/durability/shutdown_timer.py:342-344; KIT/orchestrate.py:210-219 | Outside the diff; the earlier verifier's "not provable" point 5, made more exact. The in-pod stop timer is the money backstop when the Mac is away. Its routes are `runpodctl` (two spellings), REST v1 (`POST .../v1/pods/ID/stop`: the host name is gone) and GraphQL `podStop`. Its status read after an accepted stop is REST v1 too, so it now always reads "unknown". The start script's fallback loop (when the timer itself is not running) has `runpodctl` and REST v1 only, no GraphQL. `orchestrate.check()` holds that the pod id, the `runpodctl` program and the key are PRESENT, not that a route works. I: the backstop now works only if the image's `runpodctl` does not itself need the removed host, or GraphQL `podStop` takes the pod-scoped key of a v2-created pod. | R: the lines named. M: the canary's `in-pod-stop-proof.json` of 24 Nov says `exited_by_in_pod_timer: true`, but for a pod created over v1 while v1 still resolved, and it does not name the route. Not measured here: no pod. | Before a long cap: repeat the canary's in-pod stop proof on the first v2-created pod with a short cap, and read the timer log's `stop-attempt` lines (method, accepted). The lead decides whether the timer gets a v2 route (`POST /v2/pods/ID/action`). |
| VM-7 | nit | KIT/host.py:373-375; KIT/README.md:193-194 | Both texts say "Measured on [28 Nov]: v2's `cost` is the pod's hourly price in every status ... so a pod that has a price never shows 0". Measured is one pod in one status (EXITED, 2.19). "In every status" is the v2 file's sentence, and "never shows 0" is an inference. Not a money risk: a 0 stops the pod at once. | R: the two texts; `B/lead/live-read-v2-ws.out` (one pod, EXITED). M (more support, v1 only): the canary's create reply of 24 Nov had `costPerHr` 2.19 with `desiredStatus` RUNNING. | Reword: measured for one EXITED pod; the v2 file says every status; the first live 201 reply shows the create-time value. |
| VM-8 | nit | KIT/budget.py:76-91 | Older than R-91 (the function is the stage-1 kit's, unchanged), but `budget.py` is this kit's own file now. "The later of its recorded cap and its override, over every kit" holds inside one host folder only. When the same pod id is recorded in two kit folders, the folder that sorts last wins, not the later cap: a 9 h cap is counted as 2 h. The pod then counts 15 h again once that earlier cap has passed. It needs a second copy of a `hosts` folder under a `family-probe-*`, `gate-b-olmo*` or `stage1-olmo*` name. | M: `S/out/probe-misc.json` (9.0 h and 2.0 h for the two orders). | Keep the later of the two: compare with the cap already in `out` before the assignment at `:90`. One test. |

## 8. Commands run, with exit status; files checked

`PY`, `SB` as in the first brief. Each pytest, probe and mutation command ran under `sandbox-exec -p "$SB"`, in the
foreground, under 10 minutes (the longest: the two whole-folder survivor runs, about 8 minutes).

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the two briefs, the fixer's report, the last section of `rp-verify.md` and its earlier findings read; `git -C WS rev-parse HEAD`, `status --short`, `diff` (read only) | 0 | HEAD 5469c6a; 13 modified, 1 new |
| 2 | the lead's v2 file read for the list, create, read and action operations and the `Pod` schema (inline scripts) | 0, one 1 | first try: my own path key was wrong (`/pods` for `/v2/pods`); corrected |
| 3 | `cp -pR WS C`; `rm C/.git` | 0 | |
| 4 | `PY scripts/probe_price.py` | 1 | 286 cases, 7 failed (VM-1, VM-2) |
| 5 | `PY scripts/probe_create.py` | 0 | 612 cases, 0 failed |
| 6 | `PY scripts/probe_orphan.py` | 1, then 0 | first run 4 failed on my own case; then 2,079 and, with R8 added, 2,087 cases, 0 failed |
| 7 | `PY scripts/probe_budget.py` | 1, then 0 | first run: an error in my own script (a key deleted twice); then 1,225 cases, 0 failed |
| 8 | `PY scripts/probe_scripts.py` | 1, then 0 | first run 4 failed on my own scenario; then 255 and, with the exact boundary added, 258 cases, 0 failed |
| 9 | `PY scripts/probe_live.py` | 0 | 42 cases, 0 failed |
| 10 | `PY -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short runkit/stage1-78b/tests` (in C) | 0 | 848 passed, 145 s |
| 11 | `PY scripts/run_my_mutants.py C … rules VR2,VR3`; `… gated VH1`; three gated shards of 5 at once; `… gated VH28,VH29,VH30` | 0 each | 18 killed, 3 survived; baselines 0 |
| 12 | `PY scripts/run_my_mutants.py C … kit VH1` and `… kit VH2` at once; `… kit VH30` | 0 each | 3 survived; baselines 0 (848 passed) |
| 13 | `PY C/runkit/stage1-78b/tests/run_mutants_78b.py C … R92-m-rules-price-not-above-zero-allowed` | 0 | killed; baseline 0 |
| 14 | `PY scripts/teeth.py …` (five commands, 20 probe runs) | 0 each | section 6 |
| 15 | read-only looks in the main checkout: `ls -d tmp/*canary*`; the canary's `create-result.json`, `pod.json`, `pod-latest.json`, last `stops.jsonl` line (record keys only) and `in-pod-stop-proof.json` | 0 | VM-3, VM-6 |
| 16 | `cmp` of five kit files, WS against the main checkout (read only) | 0 | equal |
| 17 | `PY scripts/probe_misc.py` | 0 | the observations of section 6 |
| 18 | WS checked again (`git status`, one hash over the kit's 64 files in WS and in C, no `__pycache__`); C and the probe and mutation copies deleted | 0 | equal; `S` keeps `scripts/` and `out/` |

Files checked (SHA-256, M; `host.py`, `budget.py`, `account.py`, `README.md`, `test_gated_78b.py` and the gated spec
equal the fixer's table; the other four hold the lead's last change):

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/host.py | 29bf1fe899e5bc75e3909447b4ea21e4610e400d1def941798b287fe4dc249eb |
| runkit/stage1-78b/budget.py | 5b8a9a97a377251d6a4511635a55c71e3a7bb689e54f241089cddf4b7cdb0cb5 |
| runkit/stage1-78b/account.py | 9d03a3d12343c4b69b158912a05c61340fcda14351f2f99cdc85830e94710eee |
| runkit/stage1-78b/rules_78b.py | 6ab50f5a206afe65114e9c77d1e4250661b8459263e1a079876b01efba946a23 |
| runkit/stage1-78b/RULES-78B.md | 4ea2764f38953c8336f45f17680b7319e74dcd103dfb3925757d8fa8912ae129 |
| runkit/stage1-78b/README.md | f109a24e083c0fb767251b7d1eafe0549957492e24e05841324d90fab7b1b6ea |
| runkit/stage1-78b/tests/test_gated_78b.py | c40da0cb8b50a23bcf1b5af04f641f1f55a7ac95e56de3872e9dc8238e3837fe |
| runkit/stage1-78b/tests/test_rules_78b.py | c8bdafb86d962c0415634a1a31729ba6872d059a899b9d2818d0d18fa3ef3622 |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | c59da91ad322c0961721545e8abb17551e8d2f975b1a04c9de514519b1c0d3cd |
| runkit/stage1-78b/tests/mutation_spec_rules_78b.json | f29aaf788846e7b681bcd642f65101a5f55740cefec868514b4f7350ef4f16e3 |

## 9. Not tested by me; not provable here

- The fixer's 15 new gated mutants, the whole gated spec, the runner and scorer specs, the stage-1 kit's suite and the
  scanner: not run by me (the lead's full check run holds them; my lens was money).
- A real create, stop and SSH; `cost` in a live 201 reply while PROVISIONING; how long a live stop takes to read
  EXITED; that a live pod in ERROR answers 409 to `stop`; whether the listing shows TERMINATED pods; a real second
  page; the in-pod stop on a v2-created pod (VM-6).
