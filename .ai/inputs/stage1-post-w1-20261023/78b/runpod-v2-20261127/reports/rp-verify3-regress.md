> **Lead's note (General Implementation XII, 28 Nov 2026 11:03 UTC).** The lead's decisions on these findings bind fix round 4. They are in the round-3 brief, `B/lead/rp-fix3-brief.md`, section "Round 4: the lead's decisions on the round-3 verifiers' findings" (ruling R-93). Read that section before you fix anything.

# rp-verify3-regress: verification 3 of the R-91 / R-92 change, lens: regressions, documentation, integration

Status: **DONE.** Started 2026-11-28 09:42 UTC, written 2026-11-28 10:34 UTC. One verifier, no sub-agent. No write in
`B/ws-rp` or in the main checkout. Probes ran only in my copy `S/C` (`S = B/reports/rp-verify3-regress-scratch`,
`C` = `cp -pR` of WS without its `.git` file). No network call, pod, spend, install, download, git state change,
commit or message. No pod env and no token was printed or saved.

Tags: M measured, R path:line, E estimate, I inference. `KIT = runkit/stage1-78b`, `WS = B/ws-rp`,
`SPEC = B/lead/rp-v2-openapi.json` (SHA-256 61739e73…, M). Finding ids: VR-n.

`CANARY` = `/Users/spiderishi/Coding/attribution/tmp/family-probe-sp-heldout-canary-20261124`: a kit of 24 Nov 2026 in
the main checkout's `tmp/` that already ran one pod through REST v2 (create 201, SSH, job, in-pod stop, confirmed
stop). I read its records only (status codes, key names, the kit's safe record keys; no env value). It is evidence
for sections 4 and 5. The two briefs and the three earlier reports do not name it.

## 0. Verdict

**VERIFIED_WITH_MINOR.** I found no major defect and no regression in the code of the change.

- **Suites (M):** 7-8B kit **848 passed**; stage-1 kit **762 passed**; both under the network-deny sandbox.
  `runkit/stage1-olmo/` has no diff against 5469c6a.
- **Test and record changes outside the first owned set (M):** each is correct. None weakens a check for a file other
  than `budget.py` and `account.py` (a changed copied file still fails the byte check).
- **Readers of the records (M, R):** every reader gets the same keys. No code reads a changed exit text.
- **Scanner (M):** 0 REST v1 call sites in live code.
- **`git status` (M):** 13 modified files and 1 new file, all inside the two briefs' owned sets, the accepted
  `tests/test_stage1_runkit.py` and the lead's four files.
- **Findings: 11 (3 minor, 8 nit).** One minor is a false statement about the v2 API in six places (VR-1). Two minors
  are money points that are NOT regressions of this change and need the lead's decision: the planning price is below
  the account's price (VR-2), and the in-pod stop timer has no REST v2 route although the project's own port of
  24 Nov added one (VR-3).

## 1. Suites and the frozen stage-1 kit

Under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, in `C`, `PY -B`:

| Suite | Result (M) | Seconds |
|---|---|---|
| `runkit/stage1-78b/tests` | **848 passed** (and three more times as a mutation baseline) | 112 |
| `runkit/stage1-olmo/tests` | **762 passed** | 78 |

- `git -C WS diff --quiet 5469c6a -- runkit/stage1-olmo`: exit 0; no untracked and no ignored file there (M).
- After every run the 100 files of both kits in `C` are byte-equal to WS's (M: one hash over both kits,
  6072bbfe91f23c0b…). WS: HEAD 5469c6a, no `__pycache__` outside `tmp/` (M).
- The files' SHA-256 equal the fixer's table (rp-fix3.md section 5) for `host.py`, `budget.py`, `account.py`,
  `README.md`, `COPY-MANIFEST.json`, `tests/test_gated_78b.py`, the gated spec, `tests/test_pp10_guard.py`,
  `tests/test_stage1_runkit.py` and the fixture (M). `tests/test_rules_78b.py` differs from the fixer's bytes by
  exactly the lead's one assertion (M: without that line the hash is the fixer's 565dc8f5…).
- The lead's mutant `R92-m-rules-price-not-above-zero-allowed`: **killed**, baseline exit 0, with the kit's own
  runner (M: `S/mut/rules-r92.json`). Every find text of the four specs occurs exactly once and no id is twice
  (M: gated 275, rules 254, runner 151, scorer 292).

## 2. Test and record changes outside the first brief's owned set

| Change | Correct? | Evidence |
|---|---|---|
| `tests/test_stage1_runkit.py`: `ADAPTED_BY_R91 = {"account.py", "budget.py"}` | yes | M: both files differ from the manifest's source hash. M: a changed byte in `compare_c1.py` or `secret_scan.py` (copied, not adapted) still fails `test_the_kit_compiles_holds_no_secret_and_keeps_the_copied_files_byte_for_byte` (mutants VT01, VT04). So the union weakens nothing for another file. |
| the same file: the `KITS_GLOB` / `LOCK_NAME` line check in place of the hash of `budget.py` | yes | M: a `KITS_GLOB` with one more pattern (VT02) and another `LOCK_NAME` (VT03) each fail this test and `test_11`. |
| `tests/test_rules_78b.py` `test_11_cross_kit_counting`: the 7-8B copy loads THIS kit's `budget.py` | yes | M: the test fails when this kit's `budget.py` ignores the override, reads this kit's caps only, or has a `kit_folders()` without the glob. The stage-1 kit's file, unchanged, in its own folder still finds the 7-8B pod (`b1`); every earlier assertion on `R.WORKING_COPY_PREFIX`, `R.LOCK_NAME` and the patterns is kept (R: `:806-814`). `STAGE1_PINS` (the stage-1 kit's files by SHA-256, `:47-48`) is unchanged. |
| the same file, `test_10`: one more assertion (the lead's) | yes | M: the rule's mutant is killed. |
| `tests/test_pp10_guard.py:130-133`: docstring only | yes | M: the diff is the docstring. M: an import-time spawn added to `account.py` still fails the test. The test's match text (`…/graphql`) is as before: the GraphQL call is still the first call. |
| `COPY-MANIFEST.json`: `note` only | **not fully** | M: `files` and the three `adapted_by_*` lists are unchanged. The corrected note is still false in two points: VR-7. |

**Does a change weaken a check that held before R-91?** For a file other than `budget.py` and `account.py`: no (M).
For those two files the hash pin is gone, as R-91 needs. I ran 16 mutants on them, 14 on lines that R-91 did NOT
change (the pin held those before): 12 killed, 3 survived the kit's whole test folder, 1 is near-equivalent (VR-9).

## 3. Readers of the kit's records; readers of the changed exit texts

**Key set and types (M).** 84 v1-era records of 28 hosts (`tmp/family-probe-sp-*/hosts/*/{pod.json, pod-latest.json,
create-result.json}`, keys and type names only): the same 12 keys as `host.SAFE`; `pod.json` adds `host`,
`created_utc`, `cap_stop_utc`; `pod-latest.json` adds `utc`. `record_of()` gives exactly `SAFE`, in its order (M).
Type changes: `publicIp` was always text under v1 and is `None` without an address now; `machineId` and
`lastStatusChange` were text and are `None` now; `gpu` was `None` and is v2's object now.

| Reader | What it reads | Result |
|---|---|---|
| `judge_units_stage1.py:611-628` | the JUDGE pods' `pod.json` (`costPerHr`, `created_utc`) and `judge-pod-result.json`'s `stop` (podhost.py's records, not host.py's) | not touched by R-91 (R) |
| `plan_tool.py:6332-6347` | `pod-latest.json`: `desiredStatus == "EXITED"`, `utc` | same key, same value (R; v2's `EXITED`) |
| `backup_records_stage1.py:375-381` | every `publicIp` that is non-empty text | `None` is skipped (R) |
| `derive_78b_basis.py:223-256` | `create-result.json`: `utc`, `pod.costPerHr`; `create-intent.json`: `cap_hours` | same keys (R). M: v1's `costPerHr` and v2's `cost` of one pod are both 2.19 (CANARY create-result of 24 Nov; the lead's read of 28 Nov). |
| `seal.py:263-272`, `status.py:15-24` | `pod.json`: `created_utc`, `costPerHr or 0`; `stops.jsonl`: `utc`, `confirmed` | same keys (R; `stop_id()`'s result has its five keys as before) |
| `orchestrate.py:144-213`, `:494-500`, `finisher.py:72-86`, `:217-277` | host.py's exit codes; `pod.json` `cap_stop_utc`; `cap-override.json` `stop_at_utc` | exit codes as before (`stop`: 0 only when confirmed); the kit's own keys (R) |
| `launch.py:268-314` | whether `pod.json` exists; the first 160 characters of `create-result.json` for a log line | works; see VR-11 |
| `scripts/scale78b/` | none of the records, and no `host`, `budget` or `account` import (M: grep) | not touched |
| `research/costs/cost_ledger.py` (not in the brief's list) | an allow-list of pod fields, v1 and v2 names, of its fixed run list | it does not read 7-8B kits (R: `RUNS`, `:65`); not touched |

`create-intent.json`'s `request_without_env` now holds v2's body keys (`image`, `gpu`, `cloud`, `disk`, `mounts`,
`ports`, `cmd`). No kit code reads its inner keys (M: grep; `budget.py` reads `cap_stop_utc` only).

**Exit texts (M: grep over the whole copy without `tmp/` and `.ai/`).** The changed texts ("it was stopped",
"stop confirmed for", "NOT every stop", "is missing, not finite", "not above $0", "not a created pod", "the account's
pods are NOT known") occur only in `KIT/host.py`, `KIT/account.py`, `KIT/README.md`, `KIT/tests/test_gated_78b.py` and
the gated spec. The old forms that other files hold are those files' own texts (other kits' `host.py`;
`experiments/safety_selection/tests/test_ss_gateb_runkit.py:471` tests the Gate B kit's `host.py`). No code or test
holds the SHA-256 of a changed file (M: the old hashes occur only in `.ai/` run reports, in `STAGE1_PINS` and the
manifest for the stage-1 kit's own `budget.py`, and in `research/experiments/2026-10-24-stage1-runkit/` for the
stage-1 kit).

## 4. Documents against the code, the spec and the measured facts

I checked every sentence about the v2 API in `README.md` (the section "The RunPod API", lines 152-218, and lines
20-24, 126-128, 396-407), `RULES-78B.md` (`:88-89`, `:169-170`), and the docstrings and comments of `host.py`,
`budget.py` and `account.py`.

**Right against SPEC and the code (R, M):** the base URL and header; the four calls and their bodies;
`includeClusterPods` (default false), `limit` (1 to 1000, default 1000), the cursor rule and the 413 reply; the
`{pods, pagination}` form; `PodStatus`' six values; the action rules per status and the 409; `ErrorResponse`'s five
field names; `gpu` as `{id, count, vcpuCount, memory}`; `mounts.persistent.size`, `disk`, `startedAt`; no
`machineId`, `lastStatusChange`, `interruptible` or `supportPublicIp` anywhere in SPEC (M: 0 occurrences each);
`cmd` as the exec-form CMD; `ssh.direct` can stay on a stopped pod; the tries and sleeps (5 and 12, unchanged);
the budget's and account.py's rules; the fixture (M: its 40 schemas equal SPEC's without descriptions; its
`source_sha256` is SPEC's). The lead's measured facts of 28 Nov agree with `B/lead/live-read-v2-ws.out` and
`live-catalog-v2.out` (M), except the two overstatements in VR-5.

**False or stale sentences:**

| # | Where | Sentence | Why | Finding |
|---|---|---|---|---|
| 1 | README.md:157; host.py:47; budget.py:16, :40, :148; account.py:41 | "v2 has no balance field" / "REST v2 has no balance" | R: SPEC has `GET /v2/billing/balance` (`getBalance` → `Balance {balanceAmount: "Account balance in USD", billingMode}`) and `GET /v2/account/limits` (`spendRate.current`). The sentence is the migration tables' (5 Oct). | VR-1 |
| 2 | README.md:187 | "A created pod starts as `PROVISIONING`, then `STARTING`, then `RUNNING`." | SPEC says so. M (CANARY `api-trace.jsonl`, 24 Nov): the 201 reply and every read after it said `RUNNING`; the runtime ports came about 33 s later. | VR-4 |
| 3 | host.py:55-57; README.md:176 | "Both are None while the pod starts or after it stops" / "else `None` (then `host.py ssh` refuses…)" | M (the same trace, 12:09:00 to 12:09:04): status `EXITED` with a runtime port 22/tcp that has a public port. M: `record_of()` gives an address in every status when `runtime.ports` has the item; only `ssh.direct` needs `RUNNING`. | VR-4 |
| 4 | README.md:193-194; host.py:373-375 | "Measured on 28 Nov 2026 …: v2's `cost` is the pod's hourly price in every status …, so a pod that has a price never shows 0." | M: the 28 Nov call saw one pod in one status (`EXITED`). "every status" is SPEC's sentence; "never shows 0" is an inference. | VR-5 |
| 5 | RULES-78B.md:89 | "(test 11 exercises the stage-1 `budget.py` unchanged inside such a copy)" | Since R-92 decision 2a the 7-8B copy holds THIS kit's `budget.py` (R: `tests/test_rules_78b.py:834-836`). | VR-6 |
| 6 | COPY-MANIFEST.json:7 | "the rest stay byte-identical (tests/test_kit_78b_shell.py checks), except budget.py and account.py" | M: `judge_units_stage1.py` and `seal.py` differ too. M: `test_kit_78b_shell.py` has no byte check. | VR-7 |
| 7 | README.md:406-407 | the gated runner's mutants: "…R-91's `R91-m-*` and its fix round 1's `R91F1-m-*`" | M: the spec also holds 16 `R91F2-m-*` and 15 `R91F3-m-*`. | VR-8 |
| 8 | README.md:402-403 | "R-91: …, section 4b" | the R-91 tests are in sections 4b, 4c and 4d (R: `:516`, `:1477`, `:1770`; README.md:216-217 says so). | VR-8 |
| 9 | README.md:126 | heading "Money (unchanged from the stage-1 kit)" | R-91 and R-92 changed two money rules of this kit (the budget's count by status and price; the price guard's "above 0"). | VR-8 |
| 10 | host.py:69 | "(list_pods(): the orphan check here, budget.py and account.py all use it)" | R: `account.py:44` calls `host.pods_listing()`. | VR-8 |
| 11 | RULES-78B.md:169-170; rules_78b.py:971-972 | "never raises"; "as in `host.price_allowed` and `budget.counted_price`" | M: `rules_78b.price_allowed(10**400)` raises `OverflowError`; the other two do not. | VR-10 |
| 12 | README.md:128; rules_78b.py:82-83 | "spend rate $1.79/h"; planning price $1.85/h | M: the account's price is 2.19 since 24 Nov at the latest. | VR-2 |

**New measured facts from CANARY (M: its records of 24 Nov 2026).** They close or change points the earlier
reports list as "not provable without a live pod":

- `POST /v2/pods` with a body of the same key set as `host.create_body()` (`name`, `image`, `gpu {id, count}`, `cloud`,
  `disk`, `mounts.persistent {size, path}`, `ports`, `env`, `cmd`; the same image, GPU, cloud, disk 60, `22/tcp` and a
  3-argument start command; volume 20 where this kit sends 50) answered **201** (R: CANARY `host.py:162-186`; M:
  `api-trace.jsonl` line 3, `create-result.json` status 201).
- The 201 reply held `cost` 2.19 and status `RUNNING`. So a create reply's price is not 0 (R-92's inference, now M
  for one create).
- SSH worked without `startSsh` in the body (M: the job ran, the pull and the check finished:
  `finished.json` "verified-and-stopped"). Open point 8.
- `stop` on a pod that is `EXITED` answered **409** ("not valid for status EXITED"). Open point 7.
- The listing held 0 pods before the create (M), on an account that had deleted pods before. R: SPEC's `DELETE
  /v2/pods/{id}` text says a deleted pod "no longer appears in `listPods`". So the listing does not show TERMINATED
  pods (the earlier verifier's point 14: "the lead's file does not say" is not right).
- From inside the pod (M: CANARY `hosts/sp-ho-canary/orchestrate.jsonl` line 2): REST v1 gives `URLError`, REST v2
  reads the pod's own record with the pod's key (200), GraphQL is reachable (200), `runpodctl` is at
  `/usr/bin/runpodctl`.

## 5. Scanner; REST v1 sites on the launch path outside the kit (known limits)

`PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` in `C`, under the sandbox:
exit 0 for the markdown and the `--json` form (`S/scanner-rest.md`, `S/scanner-rest.json`).

- **REST v1 hits in live code without a marker: 0. With a marker, outside tests: 0** (M).
- REST v1 hits in comments or documents: 20 (`tests/test_gated_78b.py` 8, `host.py` 5, `README.md` 4, `seal.py` 2,
  `tests/test_round33.py` 1). With a marker in the two test files: 60.
- Kept on purpose: 3 (the GraphQL balance: `account.py:42`, `budget.py:40`, `:149`). Their reason text is VR-1.
- Field-name hits without a marker outside the marked files: the same 13 lines in 8 files as before
  (`backup_records_stage1.py:381`; `derive_78b_basis.py:256`; `judge_units_stage1.py:617`, `:622`, `:628`;
  `plan_tool.py:6336`, `:6347`; `seal.py:272`; `status.py:24`; `tests/test_rules_78b.py:1208`, `:1210`;
  `tests/test_stage1_judge_route.py:399`, `:408`). Each reads or writes the kit's own records. The two lines of
  `tests/test_rules_78b.py` moved by one (the lead's assertion).

**Known limits: REST v1 sites on the 7-8B launch path outside the kit (M: the scanner and grep on `C`).** They are
not findings against this change.

| File | Line | Site |
|---|---|---|
| `scripts/gate_b_mac_judges/pod/podhost.py` | 77 | `REST = "https://rest.runpod.io/v1"` |
| | 180 | `api("POST", f"/pods/{pod_id}/stop")` |
| | 220 | `api("GET", "/pods")` |
| | 347 | `api("POST", "/pods", request)` |
| | 29 | the docstring's v1 mention |
| `experiments/durability/pod_timer/pod_timer.py` | 178 | `POD_TIMER_REST_URL`, default `https://rest.runpod.io/v1` |
| | 351 | `GET %s/pods/%s` (`pod_status()`, reads `desiredStatus`) |
| | 370 | `POST %s/pods/%s/stop` (the "rest stop" try) |
| | 35 | the docstring's `/v1/pods/<id>/stop` |
| `experiments/durability/shutdown_timer.py` | 344 | the start script's last-resort loop: `curl … "${POD_TIMER_REST_URL:-https://rest.runpod.io/v1}/pods/$RUNPOD_POD_ID/stop"` |

What these mean for a 7-8B pod (R): the judge launcher cannot list, create or stop a judge pod (it refuses). The
in-pod stop timer tries, in order, `runpodctl pod stop`, `runpodctl stop pod` (`pod_timer.py:190`), the REST v1
stop (no reply now) and GraphQL `podStop` (`:373-384`); its `pod_status()` gives "unknown". The start script's loop
tries the two `runpodctl` spellings before the v1 curl (`shutdown_timer.py:342-344`). The timer reads
`POD_TIMER_STOP_COMMANDS` (`pod_timer.py:185`): see VR-3.

## 6. `git diff --stat` and `git status` against the owned sets

`git -C WS status` (M): detached at 5469c6a, nothing staged, 13 modified files, 1 untracked file.
`git -C WS diff --stat` (M): 13 files changed, 3500 insertions, 109 deletions.

| File (under `KIT/`) | Owner |
|---|---|
| `host.py`, `budget.py`, `account.py`, `README.md`, `tests/test_gated_78b.py`, `tests/mutation_spec_gated_78b.json` | the first brief (and round 3) |
| `tests/test_rules_78b.py`, `tests/test_pp10_guard.py`, `COPY-MANIFEST.json` | round 3's brief |
| `rules_78b.py`, `RULES-78B.md`, `tests/mutation_spec_rules_78b.json` (and one line of `tests/test_rules_78b.py`) | the lead's change after round 3; M: each diff is that change only |
| `tests/test_stage1_runkit.py` | outside the first owned set; ACCEPTED by R-92 decision 1; not changed in round 3 (M: hash 3b2f5d6c…) |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json` (untracked) | a new file the first brief's create-body test needs; not ignored by git (M: `check-ignore` exit 1) |

**No change outside the allowed files.** Note for the commit: the fixture is untracked, so it needs its own explicit
`git add` path; `tests/test_gated_78b.py` fails without it.

## 7. Findings

| ID | Severity | Where | What | Evidence | Fix |
|---|---|---|---|---|---|
| VR-1 | minor | KIT/README.md:157 (also host.py:47; budget.py:16, :40, :148; account.py:41) | Six places say that REST v2 has no balance. The lead's own v2 file has a balance route and a spend-rate route. The sentence is also the reason text of the three `keep-v1` markers and the premise of R-91's "has no v2 equivalent". The code is right to keep GraphQL (it works); the stated reason is false. | R: SPEC `paths./v2/billing/balance.get` (`getBalance`, 200 → `Balance {balanceAmount, billingMode}`; "Account balance in USD") and `/v2/account/limits` (`spendRate.current`: "Current spend rate in USD per hour"). R: the claim is in the migration tables (`reference/graphql-to-v2.md:48`, `breaking-changes.md:201`, dated 5 Oct) and the scanner's text; the first brief ranks the spec above the tables. Not measured live by anyone. | Reword the six lines: "the balance stays on GraphQL (R-91; it works). RunPod's v2 file of 27 Nov defines `GET /v2/billing/balance` (`balanceAmount`) and `GET /v2/account/limits` (`spendRate.current`); the kit does not use them and they are not measured." The lead: one read-only `GET /v2/billing/balance` in the next live step, so the fallback is known if GraphQL goes the way of REST v1. |
| VR-2 | minor (not a regression of this change; the lead's decision) | KIT/rules_78b.py:82-83 (README.md:128) | The guard plans a NEW pod at $1.85/h and the kit records $1.79/h as the measured price. The account's price is $2.19/h. So each launch check counts the new pod 0.34 $/h too low for its whole cap. A pod that is in the listing is counted at 2.19 (`budget.counted_price`), so only the pod being launched is under-counted. | M: the account's last create, 24 Nov, HTTP 201, `costPerHr` 2.19 (CANARY `hosts/sp-ho-canary/create-result.json`; `api-trace.jsonl` line 3 `cost` 2.19). M: the lead's read of 28 Nov and the catalog's secure price, 2.19. M: 58 create results under `tmp/family-probe-*`: 4 at 1.59 (7-8 Oct), 53 at 1.79 (8-31 Oct), 1 at 2.19 (24 Nov). So it is a real price rise, seen at create too, not an effect of the v2 mapping. E (from these numbers): the balance at the end of a cap can be below the $6 reserve by 0.34 × cap: $2.89 (8.5 h), $4.25 (12.5 h), $5.61 (16.5 h, `A1_PASS_CAP_H_MAX`). The need printout ($56.06) is low by the same ratio. rp-fix3.md section 7 point 1 raised it; this adds the 24 Nov evidence and the bound. | The lead's decision on [D20]'s constants: set `PLANNING_PRICE_USD` to at least the listed price (2.19) and `RATE_USD` and README.md:128 with it, then print the need again; or record the bound as a known limit before block 0. |
| VR-3 | minor (a known limit by the brief; new evidence and a remedy inside `host.py`; the lead's decision) | KIT/host.py:405-408 (the env and the start command go to the create unchanged) | The pod's own stop timer is the cap. In a pod this kit creates, its stop tries are `runpodctl` (two spellings), REST v1 (dead) and GraphQL `podStop`. The project's own REST v2 port of 24 Nov did two more things at the create: it set `POD_TIMER_STOP_COMMANDS` to the two `runpodctl` spellings plus a `curl` of `POST /v2/pods/$RUNPOD_POD_ID/action {"action":"stop"}` with the pod's key, and it replaced the dead v1 curl in the start command's last-resort loop. With that, an in-pod stop was proved live. R-91's point 3 ("the same env", "the same command") leaves both out, so the builder followed the ruling; the first live stop of a 7-8B pod by its own timer would be the first one without a v2 route. | R: `experiments/durability/pod_timer/pod_timer.py:185-190` (the variable; the default is the two `runpodctl` commands), `:370` (v1), `:373-384` (GraphQL); `shutdown_timer.py:342-344`. M: CANARY `host.py:86-92`, `:176-182` (the two steps); `hosts/sp-ho-canary/in-pod-stop-proof.json` (`exited_by_in_pod_timer: true`, 24 Nov); `orchestrate.jsonl` line 2 (inside the pod: v1 `URLError`, v2 own-pod read 200, GraphQL 200, `runpodctl` present). Which of the three commands stopped that pod is not in the records. The port's source: `.claude/worktrees/peaceful-jepsen-8b8eee/tmp/sp-heldout-20261124/code/port_runpod_v2.py` (it also holds a `podhost` port for the judge launcher). | The lead decides. (a) In `host.create`: add `POD_TIMER_STOP_COMMANDS` with the v2 stop as a third command, and replace the v1 curl in the start command; a test on the built env and command, and mutants. No file of `experiments/durability` changes. Or (b) keep R-91 as it is and prove the in-pod stop in the first live step, as the canary did: shorten the cap, see `EXITED` before any stop from the Mac. |
| VR-4 | nit | KIT/README.md:187, :176; KIT/host.py:55-57 (code: host.py:182-199) | Two sentences taken from the v2 file do not agree with the project's own live trace. A created pod was `RUNNING` in the 201 reply. A stopped pod still showed its runtime port. `ssh_address()` asks for `RUNNING` only when it reads `ssh.direct`, not when it reads `runtime.ports`, so `record_of()` can give a stopped pod's old address and `connection()` then does not refuse. No money or data effect: `host.py ssh` to a stopped pod ends in ssh's 15 s timeout. | M: CANARY `api-trace.jsonl`: `POST /pods` 201 with `v2_status` `RUNNING`; `runtime_ports` empty until 33 s later; at 12:09:00 to 12:09:04 `EXITED` with `{private: 22, type: tcp, public: set}`; its `pod-latest.json` is `EXITED` with a text `publicIp`. M (probe): with a `runtime.ports` item, `record_of()` gives `publicIp` and `portMappings` for all six statuses. I: whether the item's `ip` was still set is not in the trace. M: the lead's read 4 days later shows `runtime` null. | Reword the two sentences ("the v2 file says …; a live create of 24 Nov answered `RUNNING` at once, and a stopped pod showed its port for some seconds"). Better: one condition more in `ssh_address()` (status `RUNNING` for `runtime.ports` too), one case in the test at `tests/test_gated_78b.py:960`, one mutant. |
| VR-5 | nit | KIT/README.md:193-194; KIT/host.py:373-375 | "Measured … in every status" says more than was measured. The 28 Nov call saw one pod in one status. | M: `B/lead/live-read-v2-ws.out`: one pod, `EXITED`, `cost` 2.19. R: "returned in every status" is SPEC's text (`Pod.cost`). M (CANARY trace): `cost` 2.19 in the 201 reply and in `RUNNING` reads. `PROVISIONING`, `STARTING` and `ERROR` are not measured. | "Measured: `cost` 2.19 on a stopped pod (28 Nov) and in a 201 create reply and `RUNNING` reads (24 Nov). The v2 file says it is returned in every status." |
| VR-6 | nit | KIT/RULES-78B.md:89 | "(test 11 exercises the stage-1 `budget.py` unchanged inside such a copy)" is stale since R-92 decision 2a. | R: `KIT/tests/test_rules_78b.py:815-818`, `:834-836`. | "(test 11 runs this kit's `budget.py` inside such a copy and the stage-1 kit's, unchanged, in its own folder: each finds the other's pods)". |
| VR-7 | nit | KIT/COPY-MANIFEST.json:7 | The corrected `note` is still false in two points. (a) It names `budget.py` and `account.py` as the only exceptions; `judge_units_stage1.py` and `seal.py` (R2 K2) differ too and are in no `adapted_by_*` list. (b) It says `tests/test_kit_78b_shell.py` checks the byte identity; that file has no such check. | M: the four files differ from the manifest's hashes and from `runkit/stage1-olmo/`. R: `tests/test_stage1_runkit.py:359`. M: with a line added to `compare_c1.py` or `secret_scan.py`, `tests/test_kit_78b_shell.py` gives 27 passed, and `tests/test_stage1_runkit.py`'s test fails. | "…the rest stay byte-identical (tests/test_stage1_runkit.py checks), except judge_units_stage1.py and seal.py (R2 K2: ADAPTED_BY_R2_K2 there) and budget.py and account.py (R-91: ADAPTED_BY_R91 there)." |
| VR-8 | nit | KIT/README.md:406-407, :402-403, :126; KIT/host.py:69 | Four stale sentences (section 4, rows 7 to 10): the gated runner's mutant list stops at fix round 1; "section 4b" for all R-91 tests; the heading "Money (unchanged from the stage-1 kit)"; "account.py … use[s] list_pods()". | M: the gated spec: `R91` 86, `R91F1` 30, `R91F2` 16, `R91F3` 15. R: `tests/test_gated_78b.py:516`, `:1477`, `:1770`; `account.py:44`. | Add `R91F2-m-*` and `R91F3-m-*` (and the rules spec's `R92-m-*`); "sections 4b to 4d"; a half sentence under the heading that points to "The RunPod API" for the two changed rules; "pods_listing()" for account.py. |
| VR-9 | nit | KIT/budget.py:46-54 (no test); KIT/account.py:42 (no test) | Before R-91 a hash pin held every line of these two files. Now only tests hold them. Of 16 mutants on the two files (14 on lines R-91 did not change), 3 survive the kit's whole test folder: `lock()` takes a shared lock (VB02); `lock()` takes no lock (VB03); account.py's GraphQL query without `spendLimit` (VA01). The lock is what keeps two launches from passing on the same free balance. The code is right. | M: `S/mut/vr-k1.json` to `-k3.json` (each baseline 848 passed, exit 0; each mutant 848 passed). M: 12 are killed (`S/mut/vr-a.json` to `-d.json`); VB08 (`kit_folders()` without its own folder) survived the wider gated set and changes nothing in a working copy, whose name matches the glob. M (probe): while one process holds `budget.lock()`, a second cannot take the lock; after the release it can; the file is beside the kits. The stage-1 kit's tests do not hold the lock's kind either (R: `runkit/stage1-olmo/tests/test_stage1_runkit.py:692-693`). | One test in section 4: a child process holds `budget.lock()`; `flock(LOCK_EX | LOCK_NB)` on `tmp/family-probe-budget.lock` raises `BlockingIOError`, and succeeds after the release. Two mutants (shared lock; no lock). Optional: the query's three field names in the account.py test. |
| VR-10 | nit | KIT/rules_78b.py:970-976 (KIT/RULES-78B.md:169-170) | `rules_78b.price_allowed` raises `OverflowError` for an integer too large for a float. The document says "never raises", and the new sentence says the rule is that of `host.price_allowed` and `budget.counted_price`, which both handle this input. No kit code calls the function, so nothing fails at run time. The raise is older than R-92. | M: `price_allowed(10**400)` → `OverflowError` (from `finite()`, `:719`); `host.price_allowed` → False; `budget.counted_price` → 10.0. The three agree on the other 24 values I tried. M: grep finds no caller outside tests. | `except (Refused, OverflowError): return False`; add `10**400` to `test_10`'s line. |
| VR-11 | nit (outside the owned sets; the lead's decision) | KIT/launch.py:309-311 | RX-7's new exit text does not reach the launch log on the create path. When `create-result.json` exists, `launch.py` logs its first 160 characters and drops `host.py create`'s stderr. So "NOT every stop is confirmed: stop confirmed for 0 of 1" is seen only when host.py is run by hand. The reconcile path logs it (`:289-290`). The behavior is older than R-91; `orphans.jsonl` holds the fact, and the README says to read it. | R: `launch.py:301-311`; `host.py:413-423` (the file is saved before the orphan exit). | The lead decides: add `result.stderr[-200:]` to the `create-failed` line, or leave it (README.md:204 already points to `orphans.jsonl`). |

## 8. Observed, not findings

- **The frozen kits beside this one** still call REST v1 in `budget.py`, `host.py` and `account.py`
  (`runkit/stage1-olmo`, `gate-b-olmo`, `family-probe`, `family-probe-olmo3`, `kill-test-stage0`): their guard
  cannot list pods, so each refuses. This kit's guard counts every pod of the account from the v2 listing, whatever
  kit made it, and reads the caps from every kit's `pod.json` (M: `test_11`).
- **Working copies.** A launch runs from `tmp/family-probe-s78-<family>-0/`, not from `runkit/stage1-78b/`. A copy
  made before the merge holds the v1 files. M: no 7-8B block-0 copy exists now in the main checkout's `tmp/` (the
  only `family-probe-s78-*` folder there is `family-probe-s78-olmo3-7b-probe`, another kit, on REST v1).
- **The price guard and `launch.py`.** `pod.json` is saved before the price guard, so after a price-guard stop
  `launch.py` logs "created" and starts `orchestrate.py after-create` for a pod that is being stopped (R:
  `host.py:426-433`, `launch.py:303-306`). It is as before R-91; R-92's "above 0" adds no new path, and the 24 Nov
  create shows a real price in the reply.
- **`create-result.json` after a failed create** holds the names of the error fields only (R-91's rule). The launch
  log line then shows no error text (known limit, open point 6).

## 9. Commands run, with exit status

`PY`, `SB` as in the first brief; every pytest, mutation, scanner and probe command ran under `sandbox-exec -p "$SB"`,
from `C` or `S`, in the foreground, each under 10 minutes (the longest: command 14, about 9 min 20 s).

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | the two briefs, rp-fix3.md and the last section of rp-verify.md read | 0 | |
| 2 | `git -C WS rev-parse HEAD`, `status`, `diff --stat`, `diff 5469c6a -- <files>` (read only) | 0 | section 6 |
| 3 | `cp -pR WS S/C`; `rm S/C/.git` | 0 | |
| 4 | `SB PY -B -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short runkit/stage1-78b/tests` | 0 | 848 passed, 112 s |
| 5 | the same on `runkit/stage1-olmo/tests` | 0 | 762 passed, 78 s |
| 6 | `git -C WS diff --quiet 5469c6a -- runkit/stage1-olmo`; `status --short --ignored`; `check-ignore` on the fixture | 0, 0, 1 | no diff; not ignored |
| 7 | SPEC read with inline scripts (paths, `Pod`, `CreatePodRequest`, the list, create, read, action and delete operations, `Balance`, `AccountLimits`); the fixture against SPEC | 0 | section 4 |
| 8 | `PY scripts/make_vr_mutants.py` (20 mutants, each find text once, each file compiles) | 0 | `S/mut/vr-mutants.json` |
| 9 | `SB PY scripts/run_my_mutants.py C … wide <ids>`: four shards of 5, two at a time (gated runner's three files plus `test_rules_78b.py`, `test_stage1_runkit.py`, `test_kit_78b_shell.py`; the same command as each baseline) | 0 ×4 | baselines exit 0; 16 killed, 4 survived, 0 invalid |
| 10 | `SB PY scripts/teeth.py` (11 cases: the changed tests' nodes under one change each, without `-x`; each baseline first) | 0 | section 2 |
| 11 | `SB PY scripts/teeth.py` (2 cases on `tests/test_kit_78b_shell.py`) | 0 | 27 passed under both changes (VR-7) |
| 12 | `SB PY -B -I rp_api_inventory.py runkit/stage1-78b --scope rest` (markdown, `--json`); the same on `scripts/gate_b_mac_judges/pod` and `experiments/durability` (`--json`) | 0 ×4 | section 5 |
| 13 | `SB PY tests/run_mutants_78b.py C … R92-m-rules-price-not-above-zero-allowed` | 0 | killed; baseline 0 |
| 14 | `SB PY scripts/run_my_mutants.py C … kit <one id>` ×3 at the same time (the kit's whole test folder) | 0 ×3 | 3 baselines 848 passed; VB02, VB03, VA01 survived |
| 15 | probes (inline): the three price rules on 26 values; `record_of()` per status; the lock across two processes; the v1-era records' key sets and types; the manifest's hashes | 0 | VR-10, VR-4, VR-9, section 3, VR-7 |
| 16 | grep over `C` for the exit texts, the record keys, the old file hashes, `price_allowed`, `rest.runpod.io`, line citations | 0 | section 3, section 5 |
| 17 | CANARY's records and the 24 Nov port's header read (main checkout `tmp/` and one other worktree's `tmp/`; read only; key names, status codes and the kit's safe record keys) | 0 | sections 4, 5; VR-2, VR-3, VR-4 |
| 18 | WS checked again (`git status`: 14 lines; HEAD; `stage1-olmo` no diff; 100 files equal to `C`; no `__pycache__`; the only kit files newer than rp-fix3.md are the lead's four); `C` and the mutation copies deleted | 0 | |

Mutation rule used: a kill is pytest exit 1 with a FAILED line and no ERROR line; exit 0 is survived; anything else
is invalid. No run was invalid; no run timed out.

## 10. Checks asked for, one line each

| Check | Result |
|---|---|
| 1. The two suites; `stage1-olmo` has no diff | passed: 848 and 762 (M); no diff (M) |
| 2. Each change outside the first owned set is correct; none weakens a check for another file | passed, except the manifest's note (VR-7); `budget.py`'s lock has no test now (VR-9) |
| 3. Readers get the same keys; no reader of a changed exit text | passed (M, R); one log line loses the new text (VR-11) |
| 4. Documents against the code, SPEC and the measured facts | 12 false or stale sentences listed: VR-1, VR-2, VR-4 to VR-8, VR-10 |
| 5. Scanner: 0 REST v1 call sites in live code; the sites outside the kit listed | passed (M); 10 lines in 3 files listed; VR-3 for the timer |
| 6. No change outside the owned files | passed (M) |
