# rp-verify: adversarial check of the 7-8B kit's move to RunPod REST v2

Status: **DONE.** Started 2026-11-27 16:31 UTC, written 17:10 UTC. Verifier: one agent, no sub-agent. No write in any
worktree, no network call to RunPod or any outside host, no pod, no spend, no install, no git state change.

Tags: M measured (by me, this run), R path:line, E estimate, I inference.
`B` = `/private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78`.
`WS = B/ws-rp` (read only). `VS = B/reports/rp-verify-scratch` (my scripts and result files).
`KIT = runkit/stage1-78b`. Line numbers are those of WS's files (SHA-256 in section 8).

## 0. Verdict

**VERIFIED_WITH_MINOR.** No major defect found. The money rules, the create body, the record mapping and the stop
hold under my own probes (M). There are 10 findings: 4 minor, 6 nit (section 7).

- **Suites (M):** 7-8B kit 749 passed; stage-1 kit 762 passed; both under the network-deny sandbox.
- **Mutants (M):** 18 of my own. 9 killed, **9 survived**, 0 invalid. Each survivor is a test gap. In each case the
  code is correct (M: my probes), but no test holds the rule.
- **The builder's mutants (M):** 10 of the 86 `R91-m-*` re-run with the kit's own runner: 10 killed. The 48 shard
  reports hold 910 mutants, each run once, 910 killed, every baseline 0, and their hashes equal the final files.
- **Scanner (M):** 0 REST v1 URL or path call sites in live code.

Two findings need the lead's decision before block 0: **RV-1** (a counted pod without a price adds $0) and **RV-2**
(`account.py` shows a listing that is not complete as an account with no pods; this matters for the first live step).

## 1. Money: the budget counts every non-EXITED pod, on every page

Probe: `VS/scripts/probe_money.py` (my own fake behind `urlopen`; it checks each URL, method and header). Result file:
`VS/probe-money.json`. 92 cases, all expected cases pass (M).

- **Every status counts.** 23 status values: PROVISIONING, STARTING, RUNNING, ERROR, PAUSED, STOPPING, TERMINATING,
  QUEUED, UNKNOWN, `exited`, `Exited`, ` EXITED`, `EXITED `, `EXITED\n`, an empty string, null, no status, 0, 1, true,
  false, a list and an object. For each one:
  - a pod with a recorded cap in 4 h at $2/h is counted at 7.9 to 8.0 USD;
  - a pod without a cap at $3/h is counted at 15 h, 45.00 USD;
  - `budget.py check` allows a 500 h pod and refuses a 510 h pod (exit 3). The refusal comes only from the counted pods.
- **EXITED and TERMINATED are not counted** (the exact strings only).
- **Every page is read.** 2,501 pods at 1,000 a page give 3 pages; 7, 49 and 50 pods at 1 a page give 7, 49 and 50
  pages; 1,001 pods give 2 pages. Each page has a different cursor, and each request carries
  `includeClusterPods=true`. The STARTING pod at the end of the last page is counted every time. 51 pages refuse.
- **A listing that is not whole refuses.** 12 faults: the server ignores the cursor; page two answers 429; page two is
  cut JSON; page two times out; `hasNextPage` true without a cursor; `hasNextPage` as a string or as 0; no
  `pagination`; `pods` null; a bare v1 list; an empty body; status 204. Each time the guard exits non-zero, never 3,
  and writes no `budget-checks.jsonl` line.
- `budget.py` run as a script (`__main__`) gives the same result: exit 0 with a whole listing, a text exit (status 1)
  with a broken one.

**The one gap (RV-1, M):** the price of a counted pod. A PROVISIONING pod with `cost` null, 0 or absent is counted at
$0. A negative `cost` lowers the committed spend (-5 gives -75.00 USD, and a 539 h pod is then allowed). Text or a
list crashes (non-zero exit: a refusal). NaN and infinity refuse with exit 3. The line is R: KIT/budget.py:140-141
(`p.get("costPerHr") or 0.0`, the v1 code). The builder listed this as open point 3 and did not change it.

## 2. The create body against CreatePodRequest

Probes: `VS/scripts/probe_create.py` with my own schema reader `VS/scripts/v2schema.py` (it resolves `$ref`, `allOf`,
`anyOf`, `if`/`then`, `not`, `unevaluatedProperties` by the 2020-12 rule, and raises on a keyword it does not know).
The body is the one `host.py create` sends, built from the **real** stop-timer settings (made offline with
`experiments.durability pod-timer-settings`). Result files: `VS/probe-create-v2.json`, `VS/probe-create-v1.json`.

- **Valid (M):** 0 errors against `CreatePodRequest` of the lead's file (SHA-256 61739e73…). The reader refuses, on
  this same body, each of the 11 v1 keys and one invented key, a missing `name`, a missing `image`, and 8 broken forms.
- **Size and form (M):** 12,010 bytes (limit 102,400). `env` holds 7 names, every value text. `cmd` is a list of 3
  text items, equal to the settings' `docker_start_cmd`.
- **Same values as v1 (M).** I ran the v1 `host.py` (from 5469c6a, `git show`) and the v2 one on the same settings:

| Value | v1 body | v2 body | Same |
|---|---|---|---|
| name | `attribution-s78-olmo2-7b-0-1` | the same | yes |
| image | `imageName` | `image`: `runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404` | yes |
| GPU | `gpuTypeIds: [NVIDIA A100-SXM4-80GB]` | `gpu.id` | yes |
| count | `gpuCount: 1` | `gpu.count: 1` | yes |
| secure cloud | `cloudType: SECURE` | `cloud: SECURE` | yes |
| container disk | `containerDiskInGb: 60` | `disk: 60` | yes |
| volume | `volumeInGb: 50`, `volumeMountPath: /workspace` | `mounts.persistent {size: 50, path: /workspace}` | yes |
| port | `ports: [22/tcp]` | the same | yes |
| env | SHA-256 965143ef… | SHA-256 965143ef… | yes |
| start command | `dockerStartCmd`, SHA-256 0e65bab0… | `cmd`, SHA-256 0e65bab0… | yes |
| on demand | `interruptible: false` | no field | see below |
| public IP | `supportPublicIp: true` | no field | see below |

- **On demand and public IP (M: the lead's file):** the strings `interruptible`, `spot`, `supportPublicIp` and
  `publicIp` occur 0 times. The resolved `CreatePodRequest` has these properties only: name, cloud, cpu,
  dataCenterIds, globalNetworking, gpu, mounts, startJupyter, startSsh, templateId, queue, args, cmd, entrypoint,
  disk, env, image, ports, registry. No property selects a spot price. The body sends no `queue`, so the reply cannot
  be 202.
- **`cmd`, not `args` (I):** RunPod's table says `args` (one string); the file has `cmd` (a list), and the lead's live
  pod keys hold `cmd`. The list keeps `["bash", "-c", SCRIPT]` as three arguments. I agree with the builder's choice.
- **The test fixture is faithful (M):** all 40 schemas of
  `KIT/tests/fixtures/runpod_v2_pods_openapi_extract.json` equal the lead's file after descriptions and examples are
  removed; the 40 are exactly the schemas reachable from the 5 roots; the source hash and size match.

## 3. The record mapping

- **Key sets (M):** `pod.json` has the same 15 keys from the v1 and the v2 code. `create-result.json` has `utc`,
  `status`, `pod` with the same 12 `pod` keys. `pod-latest.json` has the 12 keys and `utc`.
- **Readers (R):** `plan_tool.py:6336` (`desiredStatus` of `pod-latest.json`), `judge_units_stage1.py:617-628`,
  `backup_records_stage1.py:381`, `derive_78b_basis.py:256`, `seal.py:272`, `status.py:24`, `budget.py:74-84`,
  `finisher.py:84`, `orchestrate.py:361`. Each reads a key that `record_of()` fills. No file reads `machineId`,
  `lastStartedAt` or `lastStatusChange` (M: grep). No file reads `request_without_env` (its inner keys are now v2's).
- **SSH address (M):** the specification's own example pod gives `publicIp` 195.26.233.3 and `portMappings`
  `{"22": 34446}` (its `runtime.ports[]` item and its `ssh.direct` agree). Over real HTTP, `host.py get` writes
  `pod-latest.json` with these values and `connection()` returns them.
- **Meaning (I):** `desiredStatus` now holds v2's observed status, not the requested one. That is stricter for
  `plan_tool.py confirm-stopped` and for the stop confirmation. See section 9 for the one question it opens.
- **Frozen tests (M):** `runkit/stage1-olmo/` is unchanged (`git diff --quiet`), and its 762 tests pass. In the 7-8B
  kit only `tests/test_gated_78b.py` and `tests/test_stage1_runkit.py` changed. The lines removed from the earlier
  gated tests are the v1 fake and the byte-for-byte assertion on `budget.py`; no other assertion was weakened (M: I
  read the removed lines).

## 4. Stop

Probe: `VS/scripts/probe_stop_transport.py`. It points `host.REST` at a server on 127.0.0.1 in the same process, so
the kit's real `api()` and the real `urllib` do a real HTTP exchange. The sandbox for this probe allows the loopback
address only. Result files: `VS/probe-stop-transport.json`, `.out`. 193 cases, all expected cases pass (M).

- **The action:** every stop sends `POST /v2/pods/ID/action` with the body `{"action": "stop"}` and the key, then
  `GET /v2/pods/ID`. No other method, path or body reached the server in any case. No DELETE, no `terminate`.
- **Only EXITED confirms.** 19 status values stay not confirmed after exactly 12 reads, with exit 1: PROVISIONING,
  STARTING, RUNNING, ERROR, TERMINATED, `exited`, `Exited`, ` EXITED`, `EXITED `, `EXITED\n`, STOPPED, STOPPING, an
  empty string, null, no status, 0, true, a list and an object.
- **A read that is not the pod does not confirm:** a v1 pod (`desiredStatus: EXITED`, no `status`); a wrapped pod; a
  list; the bare text; null; text that is not JSON; an EXITED pod under 202, 203, 206, 404 or 409; a 500.
- **A refused action:** 11 codes (400, 401, 403, 404, 409, 413, 422, 429, 500, 502, 503), 5 tries each, with sleeps of
  5, 10, 20, 40 and 60 s; then the read decides. 409 on a pod that is EXITED already is confirmed by the read.
- **`host.py get`:** 17 statuses that are not 200 refuse and write no `pod-latest.json`. No reply at all refuses.
- **Create over HTTP:** 12 error codes refuse and save field names only; 202, 204, a 201 without an id and a 201 list
  refuse; a price over the limit, absent, as text or infinite stops the pod at once and never deletes it; a pod found
  in the listing after a failed reply is stopped as an orphan; a pod of the host's name in the listing (PROVISIONING)
  is stopped and no create is sent.
- **Nothing from env:** each reply carried a canary in `env`, `args`, `cmd` and in every error text. It is in no saved
  file and no printed line, in every case. With the real settings (section 2), the only env value in a kit record is
  the cap time (`cap_stop_utc`, the kit's own field, the same as with v1). `timer-settings.json` is the timer tool's
  own output, as before.

Observed, the same as before R-91 (not regressions): a reply cut short raises `IncompleteRead`, which `api()` does not
catch (RV-8). `urllib` follows a 302 and sends the Authorization header to the new address (v1 code did the same).

## 5. Tests and mutants

**Suites (M), under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`:**

| Suite | Result | Seconds |
|---|---|---|
| `runkit/stage1-78b/tests` | 749 passed | 52 |
| `runkit/stage1-olmo/tests` | 762 passed | 40 |

**My 18 mutants** (`VS/my-mutants.json`; runner `VS/scripts/run_my_mutants.py`, the gated runner's rule and command;
reports `VS/mut-a.json`, `mut-b.json`). The baseline ran the same command and exited 0. Then I ran the 9 survivors
again with the kit's whole test folder (`mut-c.json`, `mut-d.json`; the baseline 0): all 9 survived again.

| Mutant | File | Verdict | What survives |
|---|---|---|---|
| V01 status falls back to v1's `desiredStatus` | host.py:203 | **survived** | a pod without `status` and with `desiredStatus: EXITED` is left out of the budget and confirms a stop |
| V02 cost falls back to v1's `costPerHr` | host.py:204 | killed | |
| V03 the stop reads a pod under any 2xx | host.py:296 | **survived** | |
| V04 the stop reads any object, whatever the code | host.py:296 | **survived** | |
| V05 a stop confirmed after case folding | host.py:300 | **survived** | `exited` confirms |
| V06 a 201 reply without an id is a created pod | host.py:389 | **survived** | `pod.json` with `id` null; the orphan check is then blocked |
| V07 a used cursor is followed again | host.py:230 | killed | |
| V08 an empty page ends the listing | host.py:227 | killed | |
| V09 a counted pod that is not RUNNING at 0 h | budget.py:139 | killed | |
| V10 a listing not complete under 200 is empty | host.py:239 | killed | |
| V11 `host.py get` accepts any 2xx | host.py:413 | **survived** | |
| V12 `api()` reports every reply as 200 | host.py:153 | killed | |
| V13 `create-intent.json` saves `PUBLIC_KEY` | host.py:382 | **survived** | one env value in a saved file |
| V14 the orphan check sees RUNNING pods only | host.py:306 | killed | |
| V15 `includeClusterPods` on the first page only | host.py:219 | killed | |
| V16 a missing price is 0.0 | host.py:400 | killed | |
| V17 the budget strips spaces from the status | budget.py:118 | **survived** | ` EXITED` is not counted |
| V18 the budget skips a pod without an id | budget.py:137 | **survived** | |

No run was invalid. A kill is exit 1 with a FAILED line and no ERROR line.

**The builder's mutants.** Re-run with the kit's runner (`VS/mut-builder-sample.json`, baseline 0): 10 of 10 killed.
The builder's 48 shard reports (read only): gated 214, rules 253, runner 151, scorer 292; each mutant once; 910
killed; every baseline 0; each report's spec hash and the hashes of the five changed code and test files equal the
final files; every kill is exit 1 with a FAILED line and no ERROR line. I did not run the 910 again.

## 6. Scanner

`PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` on my copy of WS, under the
sandbox: exit 0 (markdown and `--json`; `VS/scanner-rest.md`, `VS/scanner-rest.json`).

- **REST v1 hits in live code without a marker: 0. With a marker, outside tests: 0** (M).
- REST v1 hits in comments or documents: 12 (host.py:64, 65, 66, 212, 356; README.md:161-164; seal.py:46, 79;
  tests/test_round33.py:3). Each is the text `/pods`.
- The two call lines `host.py:220` and `host.py:384` give no hit. That result depends on their marker comments
  (M: on a copy of `host.py` without the two comments the scanner reports both lines as REST v1, because it reads a
  bare `"/pods"` path as v1). The markers are true: my probes saw the full URLs of those two calls,
  `https://api.runpod.io/v2/pods?includeClusterPods=true` and `https://api.runpod.io/v2/pods`.
- Markers: 3 kept on purpose (the GraphQL balance: account.py:37, budget.py:35, :131), 176 marked false positives in
  6 owned files. I read each marked line in the three tools: each is a key of the kit's record.
- Field-name hits outside the owned set, without a marker: 13 lines in 8 files, the same list as the builder's
  (section 5 of `rp-build.md`). Each reads the kit's own records.
- With `--fail-on-legacy` the exit is 1, because of those 13 lines. That is expected under the brief ("add no markers
  there").

## 7. Findings

| ID | Severity | Where | What | Fix |
|---|---|---|---|---|
| RV-1 | minor | KIT/budget.py:140 | A counted pod whose `cost` is null, 0 or absent adds $0 to the committed spend; a negative `cost` lowers it (M: -5 gives -75.00 USD and a 539 h pod is allowed). So a starting pod without a price is in the list but not in the money. The builder's open point 3; not decided. | Count a pod without a finite price above 0 at `rules.MAX_PRICE_USD` (no kit pod can cost more), or exit non-zero. Add one test per case. |
| RV-2 | minor | KIT/account.py:39 (and host.py:225, :231, :233) | A listing that is not complete under status 200 (no `pagination`, `hasNextPage` without a cursor, a bare list, more than 50 pages) is saved as `pods_status: 200, pods: []` and printed as `"pods": 0, "running": []` (M: with two running pods behind it). It reads as an account with no pods. The builder names `account.py` as the first live step, where the live form is the unknown. | When the listing gives no records: save `pods: null` and a `pods_status` that is not 200 (for example `"incomplete"`), print `"pods": null`, and exit non-zero. The keys stay the same. |
| RV-3 | minor | KIT/tests/test_gated_78b.py:876 (and :1228) | Survivor V01. No test has a pod without `status` and with v1's `desiredStatus`. A fallback to the v1 key would leave such a pod out of the budget and confirm a stop. The cost key has this test (:766); the status key does not. | Add the case to the record test, the budget's status list and the stop confirmation: `status` absent, `desiredStatus: "EXITED"` gives a record status of None, is counted, and never confirms. Add the mutant. |
| RV-4 | minor | KIT/tests/test_gated_78b.py:1359 (code: host.py:389) | Survivor V06. No test holds `not created["id"]`. Without it a 201 reply with no id writes `pod.json` with `id` null; `reconcile` then refuses ("a pod was already created") and the orphan check never runs for a pod that may exist. | Add a test: a 201 reply with an object without `id` gives no `pod.json`, the three looks at the listing, and "pod creation failed (201)". Add the mutant. |
| RV-5 | nit | KIT/tests/test_gated_78b.py:1025, :1111 | Survivors V03, V04, V11. No test sends a pod under a 2xx status that is not 200 to the stop confirmation or to `host.py get`, and none has a good read followed by failed reads. | Add reads of an EXITED pod under 202 and 206 (not confirmed; `get` refuses), and RUNNING then 500s (the record keeps RUNNING). Add the three mutants. |
| RV-6 | nit | KIT/tests/test_gated_78b.py:1025, :1228 | Survivors V05, V17, V18. The stop confirmation's status list has no `exited`; the budget's has no status with spaces and no pod without an id. | Add `exited` and `Exited` to the stop list, ` EXITED` to the budget list, and a pod without `id` (counted at the fallback cap). Add the three mutants. |
| RV-7 | nit | KIT/tests/test_gated_78b.py:712, :1007, :1404 | Survivor V13. The request's canary is in one env variable only, and no test holds `create-intent.json`'s key set. A saved `PUBLIC_KEY` is not seen. | Put a canary in every env value of the fake settings and in `ssh/key.pub`; assert the intent's five keys. Add the mutant. |
| RV-8 | nit | KIT/host.py:156 (and :165) | Not a regression (the v1 code is the same). A reply cut short raises `http.client.IncompleteRead`, which is not caught. `host.py stop` then ends with a traceback, without its retries and without a `stops.jsonl` line (M). v2's stop reply is the whole pod with its 12 kB env, so a cut reply is not less likely than before. | Add `http.client.HTTPException` to the two `except` lists; it then counts as "no reply" (status 0) and the tries go on. |
| RV-9 | nit | KIT/host.py:219 | The listing sends no `limit`. The file defines 413 for this call ("lower `limit`"). Each kit pod's listing entry holds its 10.6 kB timer variable, so the reply grows by about 12 kB a pod. On a 413 the kit can only refuse: no create, no budget check. | Send `limit=100`; the paging code already follows the pages. One string and the test paths. (E: not needed at today's pod count; the lead's live read answered 200.) |
| RV-10 | nit | KIT/tests/test_stage1_runkit.py:361-385 | A file outside the owned set was changed (the builder said so). The change is needed (without it the suite fails by design) and small, and the two-line check holds what the old hash line guarded. Two statements outside the owned set are now out of date: `COPY-MANIFEST.json`'s note ("the rest stay byte-identical") and `tests/test_pp10_guard.py:131` ("account.py … byte-identical to the stage-1 kit's"). | The lead's decision. I recommend: accept the change, and correct the two statements in the same commit. |

## 8. Files checked (SHA-256, M; equal to the builder's table)

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/host.py | 15d82c9a14214db911b9be2038ddd91c9c45d6f822d55000a9e7ee6791ec3456 |
| runkit/stage1-78b/budget.py | 97682fc2046597cdb33a3bf21779be4e4a006b2b0e6a733780f82a2f0a65ac09 |
| runkit/stage1-78b/account.py | 33cfb74f51cfb0e55ccc75cd88857d1a152bd6905eb7777f0d8ce6461fa4a793 |
| runkit/stage1-78b/README.md | 4f1f1f9e82fecd6232ba6a1ce508281baa100c4ec7f5ad079596f6f1ac5a66b5 |
| runkit/stage1-78b/tests/test_gated_78b.py | 446eff494ffe1af0ea71803855cc792eab9d32a518a758c7cdecc643507b6efd |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | e3ddf9042ae5d1f8d1ace1eae2b816c9bb0973e8849071f189d7b87fb7cfb091 |
| runkit/stage1-78b/tests/test_stage1_runkit.py | 3b2f5d6c0ec8215ad031e52cd370eaf6184128b4536832cdfcbb9aa2c9ae1926 |
| runkit/stage1-78b/tests/fixtures/runpod_v2_pods_openapi_extract.json | 68f6a67e0295917048dd126379721a96c35533fe5b2b240461c0d00fb49b3462 |

WS at the end of my run: HEAD 5469c6a, `git status --short` the same 7 changed files and 1 new file, the hashes
above, no `__pycache__` outside `tmp/` (M).

## 9. Not provable without a live pod (for the lead's first live steps)

1. **Does EXITED always mean the compute is released?** v2's `status` is the observed state (RunPod's notes, class 2
   point 7). The file says EXITED is "container exited (stopped)" and that a stopped pod is not billed for compute.
   If a pod whose container ended by itself could read EXITED while it still holds its GPU, the budget would leave it
   out and a stop would be confirmed too soon. A second signal is in the same reply: `actions` holds `stop` only while
   the pod holds compute. (I: unlikely; the lead ruled EXITED as stopped. Check it on the first pod.)
2. **How long a stop takes to read EXITED.** The confirmation waits 12 x 10 s. An observed status may come later
   than v1's requested one. A late EXITED gives exit 1 (loud, not unsafe).
3. **`cost` in the 201 reply.** If it were absent, the price guard would stop every new pod at once.
4. **SSH:** sshd from the request's own `PUBLIC_KEY` without `startSsh`; a public address in `runtime.ports[]`.
5. **The in-pod stop timer** (the money backstop; outside this change): it needs `RUNPOD_POD_ID` and `RUNPOD_API_KEY`
   in a v2-created pod, and `runpodctl` or GraphQL. Its REST route is v1 and cannot work
   (R: `experiments/durability/shutdown_timer.py:342-344`, `experiments/durability/pod_timer/pod_timer.py:178`).
6. `includeClusterPods=true` on the live API; a real second page; rate limits (429) during the reads.
7. Whether a pod in ERROR is billed, and whether the listing shows TERMINATED pods (the builder's open points 4, 10).

Other limits the builder named, which I confirm by reading (R): the judge pod route
(`scripts/gate_b_mac_judges/pod/podhost.py`) and `runkit/stage1-olmo/` still call REST v1.

## 10. Commands run, with exit status

`PY` = the project's venv Python, with `-B`. `SB` = the network-deny profile. `SBL` = `SB` plus
`(allow network-outbound (remote ip "localhost:*"))`, used for one probe only.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | `git -C WS status --short`, `rev-parse HEAD`, `diff` (read only) | 0 | 7 changed, 1 new, HEAD 5469c6a |
| 2 | `cp -pR WS VS/ws-copy`; removed the copy's `.git` file; 8 hashes compared | 0 | equal |
| 3 | `SB PY -m pytest -p no:cacheprovider -q -rfE runkit/stage1-78b/tests` (in the copy) | 0 | 749 passed, 52 s |
| 4 | the same on `runkit/stage1-olmo/tests` | 0 | 762 passed, 40 s |
| 5 | `SB PY scripts/probe_money.py` | 0 | 92 cases, 0 expected failed |
| 6 | `SB PY -m experiments.durability pod-timer-settings … --out VS/…` (offline) | 0 | the file was deleted after the probes |
| 7 | `SB PY scripts/probe_create.py` on the v2 copy, then on a v1 copy (`git show 5469c6a:` for 3 files) | 0, 0 | section 2 |
| 8 | `SBL PY scripts/probe_stop_transport.py` | 0 | 193 cases, 0 expected failed |
| 9 | `PY scripts/make_my_mutants.py` | 0 | 18 mutants, each find text exactly once |
| 10 | `SB PY scripts/run_my_mutants.py … gated` (two shards of 9) | 0, 0 | 9 killed, 9 survived |
| 11 | `SB PY scripts/run_my_mutants.py … kit` on the 9 survivors (shards of 5 and 4) | 0, 0 | 9 survived |
| 12 | the fixture against the lead's file (inline script) | 0 | 40 of 40 equal |
| 13 | `SB PY -I rp_api_inventory.py runkit/stage1-78b --scope rest` (markdown, `--json`, `--fail-on-legacy`) | 0, 0, 1 | section 6 |
| 13b | the same scanner on `host.py` alone, with and without the two marker comments (copies in VS, deleted after) | 0, 0 | section 6 |
| 14 | `SB PY scripts/probe_account.py` (v2), and an inline v1 run | 0, 0 | RV-2 |
| 15 | the builder's 48 shard reports checked (inline script, read only) | 0 | section 5 |
| 16 | `SB PY KIT/tests/run_mutants_gated_78b.py …` on 10 builder mutants | 0 | 10 killed |
| 17 | WS checked again (`git status`, 8 hashes); scratch deleted (the copies, the pytest folders, the settings file) | 0 | VS is 484 kB |

Every command ran in the foreground and under 10 minutes. The longest was a mutant shard (about 280 s).

## 11. Acceptance criteria

| Criterion | Result |
|---|---|
| The budget counts every non-EXITED pod at its cap | passed (M), except a pod without a price: RV-1 |
| The budget sees every page | passed (M) |
| The create body matches `CreatePodRequest`, with v1's values | passed (M) |
| The records keep their key set and meaning; the SSH address from v2's fields | passed (M, R) |
| Stop: the action body, only EXITED confirms, never delete, refusals on non-2xx, nothing from env | passed (M) |
| At least 10 own mutants, same command as the baseline | 18 run: 9 killed, 9 survived, 0 invalid (RV-3 to RV-7) |
| The two suites under the sandbox | 749 and 762 passed (M) |
| The scanner on a copy of WS | passed: 0 REST v1 call sites in live code (M) |
| The 910 mutants of the four specs | not run again by me; reports checked and 10 re-run (M) |

---

# Re-verification 1

Status: **DONE.** Started 2026-11-27 18:00 UTC, written 18:37 UTC. Verifier: one agent, no sub-agent. No write in any
worktree (probes ran in my own copies under `VS`, deleted at the end), no network call to RunPod or any outside
host, no pod, no spend, no install, no git state change.

Input: the builder's "Fix round 1" in `B/reports/rp-build.md` (sections F1.0 to F1.6) and my 10 findings above.
Tags and short names as above. `R1 = VS/r1` (this round's result files); this round's scripts are in `VS/scripts`
(`*_r1.py`, `make_my_mutants_r1*.py`). Line numbers are those of WS's final files (SHA-256 in R1.11, equal to the
builder's table F1.3).

## R1.0 Verdict

**VERIFIED_WITH_MINOR.** No major defect. Nine of my ten findings are fixed (RV-1 to RV-9; M: my own probes and
mutants). RV-10 is not changed and stays open for the lead. This round has **6 findings: 1 minor, 5 nit** (R1.8); one
of the nits is RV-10 again. In every finding the kit's code does the right thing under my probes: three are test gaps
(RW-1, RW-2, RW-3), one is a missing sentence in the README (RW-4), one is a rule the lead must decide (RW-5), and
one is RV-10's two statements that are out of date.

- **Suites (M):** 7-8B kit **808 passed**; stage-1 kit **762 passed**; both under the network-deny sandbox.
- **My mutants (M):** 37 this round (the 9 survivors of round 0 again, and 28 new). **33 killed, 4 survived, 0
  invalid.** The 9 earlier survivors are all killed now. The 4 new survivors survive the kit's whole test folder too.
- **The builder's mutants (M):** the 10 final shard reports hold the 244 gated mutants, each once, 244 killed, every
  baseline 0, hashes equal to the final files. 12 re-run with the kit's own runner: 12 killed.
- **Scanner (M):** 0 REST v1 URL or path call sites in live code.

## R1.1 My earlier findings, re-checked

| ID | Now | Evidence (M unless marked) |
|---|---|---|
| RV-1 | **fixed** | `KIT/budget.py:127-136`, `:158`. A counted pod without a price counts at $10/h, never $0; a negative price does not lower the spend. 441 status and price pairs without a cap, 147 with a recorded cap (R1.2). Residual test gap: RW-1. |
| RV-2 | **fixed** | `KIT/account.py:44-59`. 16 listing faults give `"pods": null`, a `pods_status` that is not 200, a printed `null` and a non-zero exit; the balance is still saved. A whole empty listing gives `[]`, `0` and exit 0 (R1.5). |
| RV-3 | **fixed** (test) | V01 is killed (`test_r91_record_of_gives_the_kits_record_keys_each_from_its_v2_field`). |
| RV-4 | **fixed** (test) | V06 is killed (`test_r91_f1_a_created_reply_without_an_id_is_not_a_created_pod`). |
| RV-5 | **fixed** (test) | V03, V04, V11 are killed. |
| RV-6 | **fixed** (test) | V05, V17, V18 are killed. |
| RV-7 | **fixed** (test) | V13 is killed. |
| RV-8 | **fixed** | `KIT/host.py:162`, `:171`. Over real HTTP, six kinds of broken reply are "no reply" (status 0): the stop's tries go on, a read refuses, a create looks for its pod (R1.5). Residual test gap: RW-3. |
| RV-9 | **fixed** | `KIT/host.py:103-105`, `:227-228`. `limit=100` and `includeClusterPods=true` are on every page; 5,000 pods are read, 5,001 refuse (R1.2). |
| RV-10 | **not changed** | The two statements are still out of date: `KIT/tests/test_pp10_guard.py:131` and the `note` of `KIT/COPY-MANIFEST.json`. Both files are outside the owned set. No test and no kit code holds `COPY-MANIFEST.json`'s own hash (grep over `runkit/`; its hash is only in tree lists of earlier mutation reports under `.ai/inputs/`, which are records of past runs). The lead's decision. |

## R1.2 Money: every non-EXITED pod at its cap, on every page

Probe: `VS/scripts/probe_money_r1.py`, a new fake of my own. It keeps v2's listing rules from the lead's file:
`limit` 1 to 1000 (422 outside), and a cursor is valid only with the parameters that issued it (422 otherwise).
Result: `R1/probe-money-r1.json`, 30 cases, 0 expected cases failed (M). Each money case is an exact decision at a
boundary: with balance 1,000 USD and the 6 USD reserve, the last allowed hour of a new $1/h pod is allowed (exit 0)
and the next hour is refused (exit 3). A pod left out, or counted at a lower price, moves that boundary.

- **Status and price together (441 pairs).** 21 status values (PROVISIONING, STARTING, RUNNING, ERROR, two unknown
  names, `exited`, `Exited`, ` EXITED`, `EXITED `, `EXITED\n`, `terminated`, empty text, null, no status, 0, 1, true,
  false, a list, an object) with 21 price values (2.0, 0.01, 9.99, 25.0, the integer 3, null, no cost, 0, 0.0, -0.0,
  -5, -0.01, text, true, false, a list, an object, NaN, +infinity, -infinity, 10^400). In each pair the pod is counted
  for 15 h at its price, or at $10/h when it has none; the EXITED and the TERMINATED pod of the same listing are not
  counted; the decision changes exactly at the boundary.
- **A pod with a recorded cap (147 pairs).** 7 counted statuses (RUNNING too) with the 21 prices: 4 h at the price,
  or at $10/h.
- **A pod past its cap** (ERROR, no price): 15 h at $10/h, 150.00 USD.
- **Every page.** 250 pods give 3 pages; 100 give 1; 101 give 2; 4,999 and 5,000 give 50; with a server page of 1, 37
  and 50 pods give 37 and 50 pages; with a server page of 7, 300 pods give 43 pages. Every request carries
  `includeClusterPods=true` and `limit=100` and no other parameter but the cursor; the cursors are distinct. The
  PROVISIONING pod without a price at the very end of the last page is counted (150.00 USD) every time.
  5,001 pods, and 51 pages of one pod, refuse after 50 requests and write no log line.
- **A listing that is not whole refuses** (11 faults; never exit 0, never exit 3, no `budget-checks.jsonl` line):
  page two answers 429; the last page answers 500; page two is cut short; `hasNextPage` true without a cursor;
  `hasNextPage` null; no `pagination`; one item that is not an object; `pods` as an object; a `{"data": ...}`
  wrapper; the server refuses `limit` (422); the server answers 413 above 10 items.
- **The log line** shows the counted price (10.0) for a pod without one, the four row keys, and no env text.
- My round 0 probe (`probe_money.py`, 92 cases) passes on the new code too (`R1/probe-money-old.json`).
- **Fuzz** (`VS/scripts/fuzz_r1.py`, `R1/fuzz-r1.json`): 30,000 random pod objects. `record_of()` always gives the 12
  keys; the budget counts the pod unless its status is exactly EXITED or TERMINATED, at its price or at $10/h; the
  stop confirmation is true only for the exact status EXITED. 0 cases against these rules.

## R1.3 The create body

`probe_create.py` again, with new real stop-timer settings made offline (deleted after the run).
`R1/probe-create-v2.json` (names, lengths and hashes only).

- 0 errors against the resolved `CreatePodRequest` of the lead's file (SHA-256 61739e73…); the reader still refuses
  each of the 11 v1 keys, an invented key, a missing `name`, a missing `image` and 8 broken forms (M).
- The values are those of round 0: the name, `image`, `gpu {id: NVIDIA A100-SXM4-80GB, count: 1}`, `cloud: SECURE`,
  `disk: 60`, `mounts.persistent {size: 50, path: /workspace}`, `ports: [22/tcp]`, `env` (7 names, every value text,
  equal to the settings' env plus the three the kit adds), `cmd` equal to the settings' `docker_start_cmd` (SHA-256
  0e65bab0…, the same as the v1 body's `dockerStartCmd` in round 0). 12,010 bytes. `create_body()` did not change
  in the fix round (R: `KIT/host.py:364-373`).
- The stop action `{"action": "stop"}` has 0 errors against `PodActionRequest` (M).
- New this round (R: the lead's file): the action's text says `stop` is valid for a RUNNING, PROVISIONING or STARTING
  pod, and `cmd` is "Container CMD in exec form" (v1's `dockerStartCmd` had the same role). See RW-4 for ERROR.

## R1.4 The record mapping

`record_of()`, `ssh_address()`, `get()` and `connection()` did not change in the fix round (R: the diff against
5469c6a; I read all of it again).

- `pod.json` has the same 15 keys, `create-result.json` has `utc`, `status`, `pod` with the 12 keys, and
  `pod-latest.json` has the 12 keys and `utc` (M: `R1/probe-create-v2.json`, `R1/probe-stop-old.json`).
- The SSH address of the specification's example pod is `195.26.233.3` and `{"22": 34446}` over real HTTP (M).
- The readers are unchanged, and `runkit/stage1-olmo/` is unchanged (`git diff --quiet`); its 762 tests pass. No
  kit file other than `budget.py` and `account.py` calls `host.list_pods()`, `pods_listing()` or `api()` (M: grep).
- After a failed create, `launch.py:309` logs the first 160 characters of `create-result.json`. That file now holds
  the status and the error field names only (M), so no error text reaches `launch`'s log. With v1 it held 500
  characters of the error text.

## R1.5 Stop, transport, account.py

Probes over a real HTTP exchange on 127.0.0.1 (the sandbox for these two allows the loopback address only):
`probe_stop_transport.py` (round 0's, 193 cases) and the new `probe_transport_r1.py` (64 cases). Both: 0 expected
cases failed (M). `R1/probe-stop-old.json`, `R1/probe-transport-r1.json`.

- **The stop is as in round 0:** only `POST /v2/pods/ID/action` with `{"action": "stop"}` and `GET /v2/pods/ID`;
  only the exact status EXITED confirms (19 other values do not, after exactly 12 reads); 11 refusal codes give 5
  tries with sleeps of 5, 10, 20, 40, 60 s; no DELETE, no `terminate`; no env text in a file or a printed line.
- **Broken replies (RV-8).** Seven kinds, each as real bytes on the socket: a body shorter than its Content-Length
  (two forms), a chunked body cut in a chunk, a chunk size that is not a number, a status line that is not HTTP
  (`BadStatusLine`), a connection closed without a reply (`RemoteDisconnected`), and a header block cut short.
  - The first six are status 0. The listing refuses; `host.py get` refuses and writes no `pod-latest.json`; a stop
    whose action reply and first two reads are broken makes 3 action tries (sleeps 5, 10), confirms on the third
    read and writes its `stops.jsonl` line; a stop whose every read is broken is not confirmed after 12 reads
    (exit 1), although the cut bytes say EXITED.
  - For the same six, a create whose 201 reply is broken writes `create-result.json` with status 0 and the error's
    class name only, finds its pod on the next look, stops it as an orphan (confirmed) and writes no `pod.json`. If
    the pod never shows, the create refuses after three looks and `create-intent.json` stays, so the budget still
    counts the intent.
  - An HTTP 500 whose body is broken gives the code and no field name.
  - The seventh kind (cut headers) is not status 0: Python's `http.client` reads it as status 200 with an empty
    body. The kit then refuses the listing and the read ("(200)"), and a stop is confirmed only by a later whole
    read of EXITED. Safe; see R1.9.
- **The listing over HTTP.** 250 pods come in 3 pages and 9 pods at a server page of 2 in 5 pages. My fake's cursors
  hold `+ / = & % # ?`, spaces, quotes and a non-ASCII letter, and one holds the text `&limit=1&includeClusterPods=false`.
  Each cursor came back to the server unchanged, and no parameter was added or changed. A cluster member pod (left
  out by v2 without `includeClusterPods=true`) is in the records.
- **`account.py` (RV-2)**, `VS/scripts/probe_account_r1.py`, 19 cases, all pass (`R1/probe-account-r1.json`):
  - a whole listing on one page and on three pages: exit 0, 8 pods, `running` = every status but EXITED and
    TERMINATED (a pod without a price and a pod without a status are in it);
  - a whole listing that is empty: `"pods": []`, `0`, exit 0;
  - 16 faults (401, 403, 413, 422, 429, 500, a timeout, a cut reply, no `pagination`, a next page without a cursor,
    a bare v1 list, a 500 on page two, a cursor that repeats, pages without an end, 204, 206): `"pods": null`,
    `pods_status` the failing code or `"incomplete"`, printed `null`, a non-zero text exit, the balance saved, the
    five file keys unchanged, no env text and no key in the file or the printout.

## R1.6 Tests and mutants

**Suites (M)**, under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, in my
copy of WS:

| Suite | Result | Seconds |
|---|---|---|
| `runkit/stage1-78b/tests` | 808 passed (three times: once alone, twice as a mutation baseline) | 56 |
| `runkit/stage1-olmo/tests` | 762 passed | 39 |

After the runs the kit's files in my copy were byte-equal to WS's (one hash over all files of both kits): the tests
write nothing into the kit.

**My 37 mutants** (`R1/my-mutants-r1.json`, `R1/my-mutants-r1b.json`; runner `VS/scripts/run_my_mutants.py`, the
gated runner's command and rule; reports `R1/mut-r1-a.json`, `-b`, `-c`, `-e`). Each shard's baseline ran the same
command and exited 0 (332 passed). A kill is exit 1 with a FAILED line and no ERROR line. No run was invalid. The 4
survivors ran again with the kit's whole test folder (`R1/mut-r1-d.json`, `-f`; baseline 808 passed): 4 survived.

| Mutant | File | Verdict |
|---|---|---|
| V01, V03, V04, V05, V06, V11, V13 (round 0's survivors, the same text) | host.py | killed (7) |
| V17, V18 (round 0's survivors, the same text) | budget.py | killed (2) |
| X01 a counted pod above $10/h is counted at $10/h | budget.py | killed |
| X02 only a RUNNING pod without a price counts at $10/h | budget.py | killed |
| X03 a RUNNING pod without a price counts at $0 | budget.py:158 | **survived** |
| X04 a pod WITH a recorded cap and without a price counts at $0 | budget.py:158 | **survived** |
| X05 a pod without a recorded cap and without a price counts at $0 | budget.py | killed |
| X06 a pod without a price is committed for one hour | budget.py | killed |
| X07 a pod with a null or absent status is not counted | budget.py | killed |
| X08 a price given as text is parsed as a number | budget.py | killed |
| X09 `account.py` exits 0 when the listing is not complete under 200 | account.py | killed |
| X10 a failed listing's code is saved as `incomplete` | account.py | killed |
| X11 `account-latest.json` is not written when the listing is not complete | account.py | killed |
| X12 past the page limit the listing returns the pods read so far | host.py | killed |
| X13 the cursor is not quoted in the query | host.py | killed |
| X14 a reply cut short is reported as status 200 | host.py | killed |
| X15 a stop action without any reply counts as accepted | host.py | killed |
| X16 a failed call keeps the text of the error fields | host.py | killed |
| X17 a page item that is not an object is skipped | host.py | killed |
| X18 a port 22 that is not tcp gives the SSH address | host.py | killed |
| X19 `create-result.json` saves a reply that is no pod as it came | host.py | killed |
| X20 the pages after the first ask for 1,000 pods | host.py | killed |
| X21 a stop action accepted with 200 confirms the stop | host.py | killed |
| Y01 a pod in ERROR is not counted | budget.py | killed |
| Y02 the budget reads a listing that is not complete as no pods | budget.py | killed |
| Y03 of `http.client`'s errors only `IncompleteRead` is "no reply" | host.py:162 | **survived** |
| Y04 `ssh.direct` gives the address on a pod that is not RUNNING | host.py | killed |
| Y05 `hasNextPage` true without a cursor ends the listing | host.py | killed |
| Y06 `account.py` reads the status from a key the record lacks | account.py | killed |
| Y07 a counted pod whose recorded cap has passed counts 0 h | budget.py:118 | **survived** |

**The builder's mutants.** The 10 final shard reports (`B/reports/rp-fix1-scratch/mut-final/`, read only): 244
mutants, each once, 244 killed (exit 1, a FAILED line, no ERROR line), every baseline 0, each report's spec hash and
the hashes of the 6 changed code and test files equal the final files; every find text of the four specs occurs
exactly once (244, 253, 151, 292). Re-run by me with the kit's own runner (`R1/mut-builder-sample-r1.json`,
baseline 0): 10 `R91F1-m-*` mutants and the two re-targeted ones, 12 of 12 killed. The rules, runner and scorer
specs were not run again by the builder or by me: no mutant of theirs is in a file the fix round changed, except
the runner spec's one `host.py` mutant, which the builder ran (killed), and their test files did not change (M).

## R1.7 Scanner

`PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` in my copy of WS, under the
sandbox: exit 0 for the markdown and the `--json` form (`R1/scanner-rest.md`, `R1/scanner-rest.json`).

- **REST v1 hits in live code without a marker: 0. With a marker, outside tests: 0** (M).
- REST v1 hits in comments or documents: 18, each the text `/pods` (README.md:161-164; host.py:64, 65, 66, 218, 365;
  seal.py:46, 79; tests/test_round33.py:3; 6 lines of tests/test_gated_78b.py).
- Markers: 3 kept on purpose (the GraphQL balance: account.py:42, budget.py:40, :149). The scanner's verdict counts
  223 hits marked as false positives, in 6 owned files (host.py, account.py, budget.py, the gated test file, its
  mutation spec and the fixture). I read the marked lines of the three tools again: each is a key of the kit's
  record or a path joined to the v2 base.
- The verdict line says "9 file(s) need migration", as in round 0: the 8 files of the 13 field-name lines below,
  and `tests/test_pp10_guard.py` (two GraphQL URL strings in a test of the network guard; GraphQL is outside the
  `rest` scope's plan).
- Field-name hits outside the owned set, without a marker: the same 13 lines in 8 files as in round 0
  (backup_records_stage1.py:381; derive_78b_basis.py:256; judge_units_stage1.py:617, 622, 628; plan_tool.py:6336,
  6347; seal.py:272; status.py:24; tests/test_rules_78b.py:1198, 1200; tests/test_stage1_judge_route.py:399, 408).
  Each reads or writes the kit's own records.
- The 129 "possible indirect call sites" are the word `pods` as a key of the kit's own plans, and `host.py:230`
  (v2's `pods` key). None is an API call (M: I read the list).
- With `--fail-on-legacy` the exit is 1, because of the 13 lines. Expected under the brief.

## R1.8 Findings of this round

| ID | Severity | Where | What | Fix |
|---|---|---|---|---|
| RW-1 | minor | KIT/tests/test_gated_78b.py:1462 (code: KIT/budget.py:158) | Survivors X03 and X04. RV-1's rule is tested for one kind of pod only: PROVISIONING, without a recorded cap. No test has a RUNNING pod without a price, and none has a kit's own pod (a recorded cap in `pod.json`) without a price. A change that counts either at $0 passes all 808 tests. The code is right (M: R1.2). The kit's own pod is the usual case in block 0. | Run the RV-1 test for more statuses (RUNNING, STARTING, ERROR, an unknown name, null) and add a case with a recorded cap 3 h ahead: no price gives 3 h at $10/h. Add both mutants. |
| RW-2 | nit | KIT/budget.py:118 (no test) | Survivor Y07. The rule "a counted pod whose recorded cap has passed counts for 15 h" has no test in this kit (M: the mutant passes all 808 tests), and a grep over `runkit/*/tests` finds none in the other kits. It was so before R-91, but `budget.py` is now this kit's own file. The code is right (M: 15 h, 150.00 USD). | One test: a counted pod with a cap one hour ago counts 15 h, with a price and without one. Add the mutant. |
| RW-3 | nit | KIT/tests/test_gated_78b.py:1682 (code: KIT/host.py:162) | Survivor Y03. Of `http.client`'s errors only `IncompleteRead` is tested. A status line that is not HTTP (`BadStatusLine`) is "no reply" too in the code (M: over real HTTP), but no test holds it. | Add a `BadStatusLine` reply to the RV-8 test (the stop action and the listing). Add the mutant. |
| RW-4 | nit | KIT/README.md:187-191 (code: KIT/host.py:290-309) | The lead's file says `stop` is a valid action for a RUNNING, PROVISIONING or STARTING pod; for a pod in ERROR only `start` and `terminate` are valid, and another action answers 409. So `host.py stop` can never confirm a pod in ERROR: 5 refused actions with 135 s of sleeps, 12 reads, exit 1 (M: 409 on every action; M: a status that stays ERROR never confirms). The kit never terminates, and the budget counts that pod for 15 h at each check. The README does not say this. | Add one sentence to the README's "Statuses" paragraph: a pod in ERROR cannot be stopped through REST v2; `host.py stop` exits 1; the user decides on a delete by pod name. The lead decides if more is needed. |
| RW-5 | nit | KIT/host.py:358-359 (and KIT/budget.py:132) | Since RV-1 the kit has two rules for a price. The budget takes `cost` 0 or a negative number as "no price" ($10/h). The create-time guard takes them as an allowed price (M: `price_allowed(0)` and `(-1)` are true; the v1 rule, and brief point 7 names only a missing, non-finite or over-limit price). If the live 201 reply carries `cost` 0 while the pod is PROVISIONING (not measured), the $10/h limit is not applied to that pod, and `pod.json` keeps `costPerHr` 0, which `status.py`, `seal.py` and `derive_78b_basis.py` read. | The lead's decision: make `price_allowed` refuse a price that is not above 0 (one rule for both), or leave it and read `cost` in the first live 201 reply before the launch. |
| RV-10 | nit (again) | KIT/tests/test_pp10_guard.py:131; KIT/COPY-MANIFEST.json (`note`) | Not changed in the fix round (files outside the owned set). Both statements still say `account.py` or "the rest" are byte-identical to the stage-1 kit's. | The lead's decision. The builder's words in F1.1 are right. No test holds `COPY-MANIFEST.json`'s own hash (M). |

## R1.9 Observed, not findings

- **Cut headers.** A reply whose header block is cut is "status 200, empty body" for Python's `http.client`, so
  `api()` returns `(200, None)`, not status 0. The listing and the read refuse; a stop action counts as accepted and
  the stop is then confirmed only by a whole read of EXITED; a create saves `create-result.json` with status 200 and
  a record of nulls, then looks for its pod and stops it as an orphan (M). Safe.
- **A reply nested 200,000 levels deep** raises `RecursionError`, which `api()` does not catch (a traceback, a
  non-zero exit). Not a real reply form.
- **A pod `id` that is a list or an object** crashes the budget with `TypeError` (non-zero exit: a refusal).
- **A price of 1e-9** is "a finite number above 0" and counts as itself.
- **The three looks after a failed create** stop at the first listing that fails ("cannot list pods"); the pod is
  then found by the next create's reconcile. The v1 code did the same.
- **The fixture** keeps each operation's parameter names only. The `limit` range 1 to 1000 in the builder's fake is
  written by hand; it equals the lead's file (M: `minimum` 1, `maximum` 1000).
- **GraphQL calls** (`budget.call`, `account.call`) still let a cut reply through as a traceback (the builder's open
  point 4): a non-zero exit, so a refusal.

## R1.10 Not provable without a live pod (added to section 9)

8. **`cost` in the 201 reply and in the listing while the pod is PROVISIONING.** Null stops every new pod at once
   (section 9, point 3). 0 passes the create-time guard and counts at $10/h in the budget (RW-5; the builder's F1.4,
   point 1).
9. **`limit=100` together with `includeClusterPods=true`** on the live API (the builder's F1.4, point 2). A refusal
   is loud: `account.py` prints `"pods": null` and exits non-zero.
10. **A pod in ERROR:** whether it is billed, and that `stop` answers 409 for it (RW-4).
11. **Queued pods.** v2 can queue a create (`queue` in the body, reply 202, `GET /v2/queued-pods`). The kit sends no
    `queue`, and a 202 is refused (M: round 0). A queued pod made outside the kit is not in `GET /v2/pods`, so the
    budget does not see it until it is a pod.
12. **What `cost` holds.** The lead's file calls it the hourly compute rate. If the disks are billed beside it, the
    committed spend is low by the disk rate (E: cents per hour for each pod; the reserve is 6 USD).
13. **The GPU id.** The file's example ids have the form `NVIDIA GeForce RTX 4090`; `NVIDIA A100-SXM4-80GB` has that
    form (I), but the file names no A100. A wrong id is a 400 or 422: a refusal, no pod.

Section 9's points 1 to 7 are as they were. Point 5 (the in-pod stop timer, the money backstop, outside this
change) still holds: its REST route is v1 and cannot work; it still has `runpodctl` and the GraphQL `podStop` call
(R: `experiments/durability/shutdown_timer.py:342-344`, `experiments/durability/pod_timer/pod_timer.py:178-190`,
`:373-384`; read again this round).

## R1.11 Commands run, with exit status; files checked

`PY`, `SB`, `SBL` as in section 10. `C` = my copy of WS (`cp -pR`, then its `.git` file removed).

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | `git -C WS rev-parse HEAD`, `status --short`, `diff 5469c6a` (read only); 8 hashes | 0 | HEAD 5469c6a; 7 changed, 1 new; equal to F1.3 |
| 2 | `cp -pR WS C`; `rm C/.git`; a copy of the kit as `tmp/family-probe-s78-olmo2-7b-0` for the probes | 0 | |
| 3 | `SB PY -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short runkit/stage1-78b/tests` (in C) | 0 | 808 passed, 56 s |
| 4 | the same on `runkit/stage1-olmo/tests` | 0 | 762 passed, 39 s |
| 5 | `SB PY scripts/probe_money.py` (round 0's) | 0 | 92 cases, 0 expected failed |
| 6 | `SB PY -m experiments.durability pod-timer-settings …` (offline); `SB PY scripts/probe_create.py` | 0, 0 | R1.3; the settings file deleted |
| 7 | `SB PY scripts/probe_money_r1.py` (twice; the second with RUNNING among the capped pods) | 0, 0 | 30 cases, 0 expected failed |
| 8 | `SBL PY scripts/probe_stop_transport.py` (round 0's) | 0 | 193 cases, 0 expected failed |
| 9 | `SBL PY scripts/probe_transport_r1.py` | 1, then 0 | first run: 3 of my own expectations were wrong (cut headers are status 200 for `http.client`, R1.9); corrected, then 64 cases, 0 expected failed |
| 10 | `PY scripts/make_my_mutants_r1.py`, `make_my_mutants_r1b.py` | 0, 0 | 30 and 7 mutants, each find text exactly once |
| 11 | `SB PY scripts/run_my_mutants.py C … gated` (shards of 10, 10, 10, 7) | 0 ×4 | 33 killed, 4 survived, 0 invalid; baselines 0 |
| 12 | the same with `kit` on the 4 survivors (2 and 2) | 0, 0 | 4 survived; baselines 0 (808 passed) |
| 13 | `SB PY -I rp_api_inventory.py runkit/stage1-78b --scope rest` (markdown, `--json`, `--fail-on-legacy`) | 0, 0, 1 | R1.7 |
| 14 | `SB PY scripts/probe_account_r1.py` | 0 | 19 cases, 0 expected failed |
| 15 | the builder's 10 shard reports checked (inline script, read only) | 0 | R1.6 |
| 16 | `SB PY C/runkit/stage1-78b/tests/run_mutants_gated_78b.py C …` on 12 builder mutants | 0 | 12 killed, baseline 0 |
| 17 | `SB PY scripts/fuzz_r1.py` | 0 | 30,000 pods, 0 against the rules |
| 18 | the fixture's four operations against the lead's file; the price rules side by side (inline scripts) | 0, 0 | R1.9, RW-5 |
| 19 | the kit files of C against WS (one hash over both kits); WS checked again (`git status`, 8 hashes, `git diff --quiet -- runkit/stage1-olmo`, no `__pycache__`); C and the scratch folders deleted | 0 | equal; VS is 1.2 MB |

Every command ran in the foreground and under 10 minutes. The longest was a survivor shard (about 180 s).

Files checked (SHA-256, M; equal to the builder's F1.3):

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/host.py | ba333224575a45141ed139a8e250c52a50f3a101d95e81f1ad9f04895c201a2b |
| runkit/stage1-78b/budget.py | 5b8a9a97a377251d6a4511635a55c71e3a7bb689e54f241089cddf4b7cdb0cb5 |
| runkit/stage1-78b/account.py | 9d03a3d12343c4b69b158912a05c61340fcda14351f2f99cdc85830e94710eee |
| runkit/stage1-78b/README.md | 0ea75b6ff4dfc411079e5e09266ac44d14d6099c00eb8361177aa63528ab6077 |
| runkit/stage1-78b/tests/test_gated_78b.py | 8d27c12feffe2aa12f0f4714dd36ad438b4739282e958e95e9afa9f84693788f |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | 152aec8bc2759d63a8c63b29ee8441025554ab93352d5c35f4e9efa41ecd0cd6 |
| runkit/stage1-78b/tests/test_stage1_runkit.py | 3b2f5d6c0ec8215ad031e52cd370eaf6184128b4536832cdfcbb9aa2c9ae1926 |
| runkit/stage1-78b/tests/fixtures/runpod_v2_pods_openapi_extract.json | 68f6a67e0295917048dd126379721a96c35533fe5b2b240461c0d00fb49b3462 |

## R1.12 Acceptance criteria of this round

| Criterion | Result |
|---|---|
| Each earlier finding re-checked | RV-1 to RV-9 fixed (M); RV-10 not changed (the lead's decision) |
| The budget counts every non-EXITED pod at its cap, with a price or without | passed (M: 441 + 147 pairs, the fuzz) |
| The budget sees every page | passed (M: up to 50 pages and 5,000 pods; a listing that is not whole refuses) |
| The create body matches `CreatePodRequest`, with v1's values | passed (M) |
| The records keep their key set and meaning; the SSH address from v2's fields | passed (M, R) |
| Stop: the action body, only EXITED confirms, never delete, refusals on non-2xx, nothing from env | passed (M) |
| At least 10 own mutants, the same command as the baseline | 37 run: 33 killed, 4 survived, 0 invalid (RW-1, RW-2, RW-3) |
| The two suites under the sandbox | 808 and 762 passed (M) |
| The scanner on a copy of WS | passed: 0 REST v1 call sites in live code (M) |
| The 244 gated mutants | reports checked and 12 re-run (M); not all run again by me |
| The rules, runner and scorer specs after the fix round | not tested (696 mutants; none in a file the fix round changed but one, which the builder ran) |

---

# Re-verification 2

Status: **DONE.** Started 2026-11-27 19:58 UTC, written 2026-11-28 08:49 UTC. Verifier: one agent, no sub-agent. No
write in any worktree (probes ran in my own copies under `VS/r2`, deleted at the end), no network call to RunPod or
any outside host, no pod, no spend, no install, no git state change.

The wall time is long because the Mac went to sleep several times during the run (M: `pmset -g log` shows
"Maintenance Sleep" on battery). Two mutation commands passed the 10-minute limit by the wall clock for this reason
and finished in the background (R2.11, commands 7 and 13). Their results are valid (exit codes and FAILED lines);
their `seconds` fields are not test times.

Input: the builder's "Fix round 2" in `B/reports/rp-build.md` (F2.0 to F2.7) and my 6 findings of "Re-verification 1".
Tags and short names as above. `R2 = VS/r2` (this round's result files); this round's scripts are in `VS/scripts`
(`probe_r2.py`, `probe_terminated_r2.py`, `make_my_mutants_r2.py`). Line numbers are those of WS's final files
(SHA-256 in R2.11, equal to the builder's table F2.3).

## R2.0 Verdict

**VERIFIED_WITH_MINOR.** No major defect. `host.py`, `budget.py` and `account.py` are byte-identical to round 1 (M:
the same three SHA-256), and every probe of rounds 0 and 1 passes again on the final files. Round 2 changed one test
section, 16 mutation entries and one README paragraph.

- **Earlier findings (M):** RW-1, RW-2, RW-3 and RW-4 are fixed. RW-5 and RV-10 are not changed (the lead's decisions).
- **Suites (M):** 7-8B kit **825 passed**; stage-1 kit **762 passed**; both under the network-deny sandbox.
- **My mutants (M):** 19 this round (round 1's 4 survivors again, and 15 new). **11 killed, 8 survived, 0 invalid.**
  The 4 earlier survivors are all killed now. The 8 new survivors survive the kit's whole test folder too.
- **For each of the 8 survivors the kit's code is right** (M: my probe `probe_r2.py`, 95 cases, 0 expected cases
  failed; the same probe fails under each of the 8 mutants). So each is a rule without a test, not a code defect.
- **The builder's mutants (M):** the 16 new `R91F2-m-*` re-run with the kit's own runner: 16 killed. 25 more of the
  202 gated mutants that the builder did not run on the final files: 25 killed. 177 of 260 are still not run on the
  final files by anyone (RX-8).
- **Scanner (M):** 0 REST v1 URL or path call sites in live code.

This round has **10 findings: 1 minor, 9 nit** (R2.8). Two of the nits are RW-5 and RV-10 again. The minor one
(RX-1) is a loss of test cover that R-91 itself caused: `budget.py` is now this kit's own file, and the test that
holds its cap rules still loads the stage-1 kit's file.

## R2.1 My earlier findings, re-checked

| ID | Now | Evidence (M unless marked) |
|---|---|---|
| RW-1 | **fixed** (test) | X03 and X04 are killed by `test_r91_f2_the_price_rule_holds_for_every_counted_status_with_a_recorded_cap_and_without_one` (`KIT/tests/test_gated_78b.py:1775`; 7 statuses, each with 20 prices, a pod with a recorded cap and one without). My new mutant Z07 (a pod without a status and without a price counts at $0) is killed by it too. |
| RW-2 | **fixed** (test) | Y07 is killed (`:1816`; four passed caps, the present second among them). |
| RW-3 | **fixed** (test) | Y03 is killed (`:1866`; `BadStatusLine`, `LineTooLong`, `UnknownProtocol`, `ResponseNotReady`). |
| RW-4 | **fixed** (document and test) | `KIT/README.md:193-197`. The paragraph agrees with the lead's file (R: the text of `POST /v2/pods/{id}/action`: RUNNING allows stop, restart, terminate; EXITED and ERROR allow start, terminate; PROVISIONING and STARTING allow stop, terminate; another action answers 409; stop answers 200 with the pod). The test `:1918` holds each statement. One gap is left: RX-7. |
| RW-5 | **not changed** | `host.price_allowed(0)`, `(0.0)`, `(-1)`, `(-0.01)` are true; `budget.counted_price` of the same values is 10.0 (`R2/probe-price-rules.json`). No test has a create-time price of 0 or below (R: `KIT/tests/test_gated_78b.py:741-743`). The lead's decision; the builder's two choices are in F2.4 point 1. |
| RV-10 | **not changed** | `KIT/tests/test_pp10_guard.py:131` and the `note` of `KIT/COPY-MANIFEST.json` still say `account.py` or "the rest" are byte-identical. A third statement of the same kind is in RX-1 (`KIT/tests/test_rules_78b.py:814`). |

## R2.2 Money: every non-EXITED pod at its cap, on every page

Probes run on the final files, each in a new copy of the kit:

| Probe | Cases | Result (M) |
|---|---|---|
| `probe_money.py` (round 0) | 92 | 0 expected cases failed |
| `probe_money_r1.py` (round 1: 441 status and price pairs without a cap, 147 with one, pages, 11 listing faults) | 30 | 0 expected cases failed |
| `fuzz_r1.py` (30,000 random pod objects) | 30,000 | 0 against the rules |
| **`probe_r2.py` (new)** | 95 | 0 expected cases failed |

The new probe has its own fake (v2's listing rules from the lead's file: `limit` 1 to 1000, an opaque cursor that is
valid only with the parameters that issued it). It holds `budget.py`'s clock at one instant, so each expected number
is exact, and I compute it without `budget.py`'s functions. Each money case ends with an exact decision: the last
allowed hour of a new $1/h pod is allowed (exit 0) and the next hour is refused (exit 3).

- **M1, the cap override (49 cases):** 7 forms of `cap-override.json` with 7 counted statuses (RUNNING, PROVISIONING,
  STARTING, ERROR, an unknown name, null, no status). A later override counts (6 h, in the `Z` and the `+00:00`
  form; 40 h); an earlier or equal one, or a file without `stop_at_utc`, leaves the recorded cap (2 h).
- **M2 and M3, the kits beside this one (1 case, 8 rows):** pods whose `pod.json` is in `gate-b-olmo`, `stage1-olmo`
  and `family-probe-x` count at their caps (4 h, 5 h, and 9 h from an override there); a pod of a folder that is no
  kit counts 15 h; intents of those kits count at $1.85/h (3 h, 15 h without a cap, 0 h after it); an intent in a
  folder that is no kit, and one with a `pod.json` beside it, are not counted. Committed 219.05 USD, mine 219.05.
- **M4, a cap above the fallback (35 cases):** caps 15, 15.5, 20, 40 and 100 h ahead count in full, with a price and
  without one ($10/h), for the 7 statuses.
- **M5, three pages:** 250 pods at 100 a page. 8 counted pods (RUNNING; PROVISIONING without a price and with a
  recorded cap; STARTING; ERROR with `cost` 0; an unknown status on a cluster member; null; no status with a
  negative `cost`; and a PROVISIONING pod on the very last line, with a cap and a later override in the stage-1
  folder) among 242 EXITED and TERMINATED ones. Committed 580.00 USD, mine 580.00; 3 requests, each with
  `includeClusterPods=true` and `limit=100`; no env text in `budget-checks.jsonl`.

The probe is not blind to these rules: run against each of the 8 surviving mutants it fails (1 to 35 cases each;
`R2/probe-r2-teeth.json`).

## R2.3 The create body

`probe_create.py` again, with new real stop-timer settings made offline (the file and the kit copy that held them
are deleted). `R2/probe-create-v2.json` (names, lengths and hashes only).

- 0 errors against the resolved `CreatePodRequest` of the lead's file (SHA-256 61739e73…); the reader refuses each of
  the 11 v1 keys, an invented key, a missing `name`, a missing `image` and 8 broken forms (M).
- The values are those of rounds 0 and 1 (M): the name, `image`, `gpu {id: NVIDIA A100-SXM4-80GB, count: 1}`,
  `cloud: SECURE`, `disk: 60`, `mounts.persistent {size: 50, path: /workspace}`, `ports: [22/tcp]`, `env` (7 names,
  every value text, equal to the settings' env and the three the kit adds), `cmd` equal to the settings'
  `docker_start_cmd` (SHA-256 0e65bab0…, the v1 body's `dockerStartCmd` of round 0). 12,010 bytes.
- R (read again in the lead's file): `cmd` is "Container CMD in exec form"; with no `entrypoint` sent, the image's
  own entry point stays, as with v1's `dockerStartCmd` without `dockerEntrypoint`. `startSsh` defaults to false; it
  only injects `PUBLIC_KEY` "unless the request already sets one", and the kit sends its own. The resolved request
  has no property for a spot price or a public IP. Required: `name`, and `image` when no `templateId` is sent.
- `create_body()` did not change (R: `KIT/host.py:364-373`). My mutant H58 (the two sizes swapped) is killed.

## R2.4 The record mapping

- `record_of()`, `ssh_address()`, `get()`, `connection()` did not change. `pod.json` has the same 15 keys,
  `create-result.json` has `utc`, `status`, `pod` with the 12 keys, `pod-latest.json` has the 12 keys and `utc` (M:
  `R2/probe-create-v2.json`, `R2/probe-stop-old.out` line 162).
- R and M (the lead's file, read again): a `runtime.ports[]` item has exactly `private`, `public`, `type`, `ip`;
  `ssh.direct` has `host`, `port`, `username`, `command`. The file's own example pod gives `publicIp` 195.26.233.3
  and `portMappings` `{"22": 34446}` through `record_of()`, and over real HTTP through `host.py get` and
  `connection()`.
- The readers (`judge_units_stage1.py`, `plan_tool.py`, `backup_records_stage1.py`, `derive_78b_basis.py`, `seal.py`,
  `status.py`) and `runkit/stage1-olmo/` are unchanged (M: `git status`, `git diff --quiet -- runkit/stage1-olmo`);
  the stage-1 kit's 762 tests pass.

## R2.5 Stop, transport, account.py

Both HTTP probes ran again over a real exchange on 127.0.0.1 (the sandbox for these two allows the loopback address
only): `probe_stop_transport.py` 193 cases and `probe_transport_r1.py` 64 cases; 0 expected cases failed (M).
`probe_account_r1.py`: 19 cases, 0 failed (M).

- The stop is as in rounds 0 and 1: only `POST /v2/pods/ID/action` with `{"action": "stop"}` and `GET /v2/pods/ID`;
  only the exact status EXITED confirms; a reply that is not 2xx is tried again 5 times; no DELETE and no `terminate`
  reached the server in any case; no env text in a file or a printed line.
- New this round (`probe_r2.py`, M):
  - **M6:** 2, 3 and 4 untracked pods of this host's name, on different pages and in different statuses: every one
    gets a stop action and a line in `orphans.jsonl`; a pod of the next suffix's name is left alone.
  - **M7:** when `POST /pods` reaches the fake, `create-intent.json` is on disk with its five keys and no env value,
    `pod.json` is not, and the budget counts the intent (8.5 h at $1.85). After a 201 it is no intent; after a 500
    it stays and is counted.
  - **M8:** a 200 reply whose body is not JSON (text, cut JSON, bytes that are not UTF-8, two documents) is "no
    reply" (status 0, the error's class name only): the read and the listing refuse, the budget check exits
    non-zero and not 3 and writes no log line, and a stop's tries go on (3 tries, sleeps 5 and 10 s, confirmed by
    the third read).

## R2.6 Tests and mutants

**Suites (M)**, under `sandbox-exec -p '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'`, in my
copy of WS:

| Suite | Result | Seconds |
|---|---|---|
| `runkit/stage1-78b/tests` | 825 passed (once alone, four times as a mutation baseline) | 124 (the Mac was under another load) |
| `runkit/stage1-olmo/tests` | 762 passed | 84 |

After all runs the files of both kits in my copy were byte-equal to WS's (one hash over 100 files).

**My 19 mutants** (`R2/my-mutants-r2.json`; runner `VS/scripts/run_my_mutants.py`, the gated runner's command and
rule; reports `R2/mut-r2-a.json`, `-b`, `-c`). Each shard's baseline ran the same command and exited 0 (349 passed).
A kill is exit 1 with a FAILED line and no ERROR line. No run was invalid. The 8 survivors ran again with the kit's
whole test folder (`R2/mut-r2-k1.json` to `-k4.json`; each baseline 825 passed, exit 0): 8 survived.

| Mutant | File | Verdict |
|---|---|---|
| X03, X04, Y07 (round 1's survivors, the same text) | budget.py | killed (3) |
| Y03 (round 1's survivor, the same text) | host.py | killed |
| Z01 a pod's `cap-override.json` is ignored | budget.py:86 | **survived** |
| Z02 an override EARLIER than the recorded cap replaces it | budget.py:88 | **survived** |
| Z03 the caps are read from this kit's folder only | budget.py:79 | **survived** |
| Z04 the create intents are read from this kit's folder only | budget.py:97 | **survived** |
| Z05 no intent is counted when a listed pod is counted | budget.py | killed |
| Z06 a recorded cap more than 15 h ahead counts 15 h only | budget.py:118 | **survived** |
| Z07 a pod without a status and without a price counts at $0 | budget.py | killed |
| H09 of several untracked pods of one name only the first is stopped | host.py:322 | **survived** |
| H27 `create-intent.json` is written after the create call | host.py:390-393 | **survived** |
| H31 the pods of the listing's last page are left out | host.py | killed |
| H45 a 200 reply that is not JSON is a traceback (`ValueError` not caught) | host.py:162 | **survived** |
| H55 the stop confirmation ends at the first read that fails | host.py | killed |
| H58 the container disk and the volume sizes are swapped | host.py | killed |
| H63 a stop action refused with 409 ends the tries | host.py | killed |
| A07 a listing that is not complete prints `"running": []` | account.py | killed |

**The builder's mutants.**
- The 16 new `R91F2-m-*`, re-run by me with the kit's own runner on the final files
  (`R2/mut-builder-f2-a.json`, `-b`; both baselines 0, 349 passed): **16 killed.**
- The builder's reports (read only): 3 shard reports on the final files (42 mutants) and the two reports of the 16:
  58 mutants, each once, all exit 1 with a FAILED line and no ERROR line, baselines 0, spec hash equal to the final
  file. 10 shard reports from before BW-1's test: 255 of 255 killed, spec hash of that earlier file. So the
  builder's words in F2.0 are right: 202 of 260 were not run on the final files.
- A sample of those 202, run by me with the kit's own runner (every 8th in file order: 25 mutants in `host.py`,
  `tests/conftest.py`, `launch.py`, `budget.py`, `account.py` and the download tool;
  `R2/mut-builder-sample-r2-0.json` to `-2.json`; baselines 0): **25 killed.** 177 are still not run on the final
  files (RX-8; `R2/gated-not-run-on-final.txt` lists the 202).
- Every find text of the gated spec occurs exactly once in its file, and no id is twice (M: 260).
- The rules, runner and scorer specs (696 mutants) were not run in round 2 by the builder or by me. I: their
  results cannot change in this round. Their runners use `test_rules_78b.py`, `test_kit_78b_runner.py`,
  `test_stage1_runner.py`, `test_runner_ab_78b.py` and `test_scorer_block_78b.py` (R: each runner's `TEST` or `TESTS`
  line), and none of these files and no file their mutants change was changed in round 2 (M).

**The new tests (read in full, `KIT/tests/test_gated_78b.py:1745-2003`).** I found no weak assertion and no state
that passes to a later test: the held clock replaces `budget.dt` through `monkeypatch` (undone after each test), and
the broken replies are raised from `urlopen` itself, which is where `http.client` raises them (M: round 1, over
real HTTP).

## R2.7 Scanner

`PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` in my copy of WS, under the
sandbox: exit 0 for the markdown and the `--json` form (`R2/scanner-rest.md`, `R2/scanner-rest.json`).

- **REST v1 hits in live code without a marker: 0. With a marker, outside tests: 0** (M).
- REST v1 hits in comments or documents: 18, each the text `/pods` (the same lines as in round 1).
- Markers: 3 kept on purpose (the GraphQL balance: account.py:42, budget.py:40, :149). The scanner's verdict counts
  249 hits marked as false positives, in the same 6 owned files as before (223 in round 1; the 26 new ones are in
  the test file and the mutation spec). No marker was added or removed in `host.py`, `budget.py` or `account.py`
  (M: their bytes are round 1's).
- New against round 1: 4 `/pods` paths and 14 record keys in `tests/test_gated_78b.py`, and 8 record keys in the
  mutation spec. All are in the two files that carry the file marker since round 0.
- Field-name hits outside the owned set, without a marker: the same 13 lines in 8 files (backup_records_stage1.py:381;
  derive_78b_basis.py:256; judge_units_stage1.py:617, 622, 628; plan_tool.py:6336, 6347; seal.py:272; status.py:24;
  tests/test_rules_78b.py:1198, 1200; tests/test_stage1_judge_route.py:399, 408). Each reads or writes the kit's
  own records.
- With `--fail-on-legacy` the exit is 1, because of the 13 lines. Expected under the brief.

## R2.8 Findings of this round

In every finding the kit's code does the right thing under my probes (M). `KIT` = `runkit/stage1-78b`.

| ID | Severity | Where | What | Fix |
|---|---|---|---|---|
| RX-1 | minor | KIT/budget.py:76-91 (no test); KIT/tests/test_rules_78b.py:804-840 | Survivors Z01, Z02, Z03. Since R-91, `budget.py` is this kit's own file, but no test of the kit holds its cap rules: "the later of the recorded cap and `cap-override.json`" and "the caps of every kit beside this one". The one test of these rules, `test_11_cross_kit_counting`, copies the STAGE-1 kit's `budget.py` into a folder with a 7-8B name (`:830`) and its comment says "the stage-1 kit's budget.py, unchanged, inside a 7-8B working copy" (`:814`). Before R-91 a hash line held the two files equal; the build replaced it by a check of two lines (RV-10). So a change that ignores an extended cap (the pod then counts only to its first cap), that takes an earlier override, or that reads this kit's caps only, passes all 825 tests. `host.py extend-cap` writes that override, and block 0 has two working copies. The code is right (M: 50 cases). | In section 4d, with the held clock and THIS kit's `budget.py`: a pod with a cap 2 h ahead and an override 6 h ahead (the `Z` and the `+00:00` form) counts 6 h; an earlier or equal override counts 2 h; pods whose `pod.json` is in `gate-b-olmo`, `stage1-olmo` and another `family-probe-*` folder count at their caps; a folder that is no kit gives 15 h. Add the three mutants. The lead decides on `test_rules_78b.py` (outside the owned set): load `KIT/budget.py` there, or correct the comment. |
| RX-2 | nit | KIT/tests/test_gated_78b.py:1947 (code: KIT/budget.py:97) | Survivor Z04. BW-1's new test has every intent in this kit's own `hosts` folder. An intent of a kit beside this one (a create in flight, or one that failed, in the other family's working copy) is counted by the code (M), but no test holds it. | Add to BW-1's test: an intent in `gate-b-olmo` and in another `family-probe-*` folder (counted), and one in a folder that is no kit (not counted). Add the mutant. |
| RX-3 | nit | KIT/budget.py:118 (no test) | Survivor Z06. No test has a recorded cap more than 15 h ahead: a change that counts such a cap as 15 h passes all 825 tests. Block 0's caps are 8.5 and 12.5 h (R: `KIT/rules_78b.py:236`, `:259`; the caps from `cap_hours(jobs)` are not checked here), and an extension can pass 15 h. The code counts the full cap (M: 35 cases, up to 100 h). | One case in RW-2's or RW-1's test: a cap 20 h ahead (and an override 40 h ahead) counts in full, with a price and without one. Add the mutant. |
| RX-4 | nit | KIT/host.py:322 (no test) | Survivor H09. Each test of the orphan check has one pod of the host's name. No test holds "every pod of this name is stopped" (the function's own first sentence), now over a listing in pages. The code stops each one (M: 2, 3 and 4 pods on different pages). The rule is older than R-91. | One test: two pods of the host's name on different pages, in different statuses; both get a stop action and a line in `orphans.jsonl`. Add the mutant. |
| RX-5 | nit | KIT/host.py:390-393 (no test) | Survivor H27. No test holds that `create-intent.json` is on disk BEFORE the create call. That order is what makes a create in flight a counted intent (review fix 12, BW-1). The code has the right order (M). | In the create test, let the fake check at `POST /pods` that the intent exists with its five keys and no env value, and that `pod.json` does not. Add the mutant. |
| RX-6 | nit | KIT/host.py:162 (no test) | Survivor H45. No test sends a 200 reply whose body is not JSON. `api()` catches `ValueError` (v1's code did too), so such a reply is "no reply" (M: four kinds). Without that clause a stop would end in a traceback, without its tries and without a `stops.jsonl` line. The same class as RV-8 and RW-3. | Add a 200 reply with a body that is not JSON to RW-3's test (the read, the stop, the listing). Add the mutant. |
| RX-7 | nit | KIT/README.md:193-197 (code: KIT/host.py:318-328, :345-348, :401-404) | RW-4's paragraph names `host.py stop` only. The orphan check has the same limit, and its message does not show it. With a pod of the host's name in ERROR, or TERMINATED if v2 lists deleted pods (not known), and a 409 on each stop: 5 tries and 12 reads (255 s of sleeps), `orphans.jsonl` with `confirmed: false`, the exit text "it was stopped (orphans.jsonl)", and the host moves to the next name suffix (M: `R2/probe-terminated-r2.json`). The text is v1's; the budget goes on counting the pod in ERROR and does not count the TERMINATED one (M). | The lead's decision. I recommend one more sentence in that README paragraph: the orphan check too cannot stop a pod in ERROR; read `confirmed` in `orphans.jsonl`, not the exit text. And in the first live `account.py` run, look for TERMINATED rows. |
| RX-8 | nit | B/reports/rp-build.md (F2.0, F2.4 point 5) | The whole gated spec was not run on the final files. M: 58 of 260 by the builder and 25 more by me, all killed; 177 not run by anyone on these bytes. 255 of 255 were killed on the bytes before BW-1's test. I: an added test cannot turn a kill into a survivor; my sample found no invalid run. | The lead runs the full command of F2.6 once before the commit (about 30 minutes on a Mac that stays awake). |
| RW-5 | nit (again) | KIT/host.py:352-359 (and KIT/budget.py:132) | Not changed. Two rules for a price: the create-time guard allows 0 and a negative number; the budget counts them as "no price" ($10/h). | The lead's decision (F2.4 point 1: choice A, one rule; or choice B, leave it and read `cost` in the first live 201 reply). |
| RV-10 | nit (again) | KIT/tests/test_pp10_guard.py:131; KIT/COPY-MANIFEST.json (`note`); KIT/tests/test_rules_78b.py:814 | Not changed. Three statements outside the owned set now say that `account.py`, "the rest" or the working copy's `budget.py` are the stage-1 kit's bytes. The third is new in my list (RX-1). | The lead's decision. |

## R2.9 Observed, not findings

- **Round 2's two RW-4 mutants are killed first by older tests** (`test_r91_stop_sends_…` and
  `test_r91_a_refused_stop_action_…`), because the runner stops at the first failed test. The builder's
  `teeth-f2.json` shows that the new RW-4 test fails under them too. No defect.
- **A stop on a pod that is EXITED already** answers 409 by the lead's file, so the orphan check spends 135 s of
  sleeps before the read confirms it (M: `R2/probe-terminated-r2.json`). Safe; v1 answered such a stop at once.
- **The fake pod's `actions` list** is `["start", "terminate"]` for PROVISIONING and STARTING; the lead's file says
  `stop` and `terminate` (the builder's F2.4 point 6). No kit code reads `actions`.
- **`cost`** is "the pod's hourly compute rate", given in every status (R: the lead's file). A stopped pod is billed
  for its volume disk only; the budget does not count that (the reserve covers it, as before).
- The observations of R1.9 are as they were.

## R2.10 Not provable without a live pod (added to section 9 and R1.10)

14. **Whether `GET /v2/pods` lists TERMINATED pods.** The lead's file defines the status and does not say. If it
    does, a deleted pod of a host's name costs the first create about 4 minutes and a name suffix (RX-7).
15. **Whether a new pod is in the listing at once after the 201.** Between `pod.json` (the intent ends) and the
    pod's first line in the listing, no rule counts the pod. v1's code had the same gap; the shared lock covers the
    launches of the kits.

Points 1 to 13 are as they were. Point 5 (the in-pod stop timer's REST route is v1) is outside this change and
still holds.

## R2.11 Commands run, with exit status; files checked

`PY`, `SB`, `SBL` as in section 10. `C` = my copy of WS (`cp -pR`, then its `.git` file removed). Each probe ran in
a new copy of the kit named `family-probe-s78-olmo2-7b-0`.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | `git -C WS rev-parse HEAD`, `status --short`, `diff --stat 5469c6a` (read only); 8 hashes | 0 | HEAD 5469c6a; 7 changed, 1 new; equal to F2.3 |
| 2 | `cp -pR WS C`; `rm C/.git` | 0 | |
| 3 | `SB PY -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short runkit/stage1-78b/tests` (in C) | 0 | 825 passed, 124 s |
| 4 | the same on `runkit/stage1-olmo/tests` | 0 | 762 passed, 84 s |
| 5 | `PY scripts/make_my_mutants_r2.py` | 0 | 19 mutants, each find text exactly once; each changed file compiles |
| 6 | `SB PY scripts/run_my_mutants.py C … gated` (three shards at the same time: 7, 6, 6) | 0 ×3 | 11 killed, 8 survived, 0 invalid; baselines 0; 290 s |
| 7 | the same with `kit` on the 8 survivors (four shards of 2) | 0 ×4 | 8 survived; baselines 0 (825 passed, about 175 s each). The Mac slept: wall time 4 h 43 min; the command finished in the background |
| 8 | `SB PY scripts/probe_money.py`, `probe_money_r1.py`, `probe_account_r1.py`, `fuzz_r1.py` | 0 ×4 | 92, 30 and 19 cases, 0 expected failed; 30,000 pods, 0 against the rules |
| 9 | `SB PY -m experiments.durability pod-timer-settings …` (offline); `SB PY scripts/probe_create.py` | 0, 0 | R2.3; the settings file deleted |
| 10 | `SBL PY scripts/probe_stop_transport.py`; `SBL PY scripts/probe_transport_r1.py` | 0, 0 | 193 and 64 cases, 0 expected failed |
| 11 | `SB PY scripts/probe_r2.py` | 1, then 0 | first run: one case failed on an error in my own fake (a wrong argument order); corrected; then 95 cases, 0 expected failed |
| 12 | `probe_r2.py` on 8 kit copies, each with one surviving mutant applied | 1 ×8 | the probe fails under each (1 to 35 cases) |
| 13 | `SB PY C/runkit/stage1-78b/tests/run_mutants_gated_78b.py C …` on the builder's 16 new ids (two shards of 8) | 0, 0 | 16 killed; baselines 0. The Mac slept: wall time 2 h 20 min; finished in the background |
| 14 | `SB PY -I rp_api_inventory.py runkit/stage1-78b --scope rest` (markdown, `--json`, `--fail-on-legacy`) | 0, 0, 1 | R2.7 |
| 15 | the builder's 16 shard reports of round 2 checked (inline script, read only) | 0 | R2.6 |
| 16 | the kit's runner on 25 of the 202 mutants not run on the final files (three shards: 9, 9, 7) | 0 ×3 | 25 killed; baselines 0; 389 s |
| 17 | `SB PY scripts/probe_terminated_r2.py`; the two price rules (inline) | 0, 0 | RX-7; RW-5 |
| 18 | the lead's file read for the action, create, read and list operations and the `Pod` schema (inline scripts) | 0 | R2.1, R2.3, R2.4 |
| 19 | the kit files of C against WS (one hash over both kits, 100 files); WS checked again (`git status`, 8 hashes, `git diff --quiet -- runkit/stage1-olmo`, no `__pycache__`, no file newer than the builder's report); C and the probe copies deleted | 0 | equal; VS is 2.2 MB |

Every command was started in the foreground. E: without the sleep of the Mac the longest was a survivor shard
(about 9 minutes: three runs of the whole kit folder, 175 s each).

Files checked (SHA-256, M; equal to the builder's F2.3):

| File (under WS) | SHA-256 |
|---|---|
| runkit/stage1-78b/host.py | ba333224575a45141ed139a8e250c52a50f3a101d95e81f1ad9f04895c201a2b |
| runkit/stage1-78b/budget.py | 5b8a9a97a377251d6a4511635a55c71e3a7bb689e54f241089cddf4b7cdb0cb5 |
| runkit/stage1-78b/account.py | 9d03a3d12343c4b69b158912a05c61340fcda14351f2f99cdc85830e94710eee |
| runkit/stage1-78b/README.md | 1510eb2574102c5dc06b374ef3c97ef52ba488d29857f4d2704d248fce359a12 |
| runkit/stage1-78b/tests/test_gated_78b.py | d8c258178b0856fe4c1f912ea009ab4334e53aec1ef799f15bf504f19d8c06eb |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | e5ee5919d26b6a912e1fc95dab62b630cfd6824cb3705caf85eb45b8b07b0426 |
| runkit/stage1-78b/tests/test_stage1_runkit.py | 3b2f5d6c0ec8215ad031e52cd370eaf6184128b4536832cdfcbb9aa2c9ae1926 |
| runkit/stage1-78b/tests/fixtures/runpod_v2_pods_openapi_extract.json | 68f6a67e0295917048dd126379721a96c35533fe5b2b240461c0d00fb49b3462 |

`R2/rp-verify-before-r2.md` is this report as it was before this section.

## R2.12 Acceptance criteria of this round

| Criterion | Result |
|---|---|
| Each earlier finding re-checked | RW-1 to RW-4 fixed (M); RW-5 and RV-10 not changed (the lead's decisions) |
| The budget counts every non-EXITED pod at its cap, with a price or without | passed (M: four probes; the cap override, the kits beside this one and caps above 15 h too) |
| The budget sees every page | passed (M) |
| The create body matches `CreatePodRequest`, with v1's values | passed (M) |
| The records keep their key set and meaning; the SSH address from v2's fields | passed (M, R) |
| Stop: the action body, only EXITED confirms, never delete, refusals on non-2xx, nothing from env | passed (M) |
| At least 10 own mutants, the same command as the baseline | 19 run: 11 killed, 8 survived, 0 invalid (RX-1 to RX-6) |
| The two suites under the sandbox | 825 and 762 passed (M) |
| The scanner on a copy of WS | passed: 0 REST v1 call sites in live code (M) |
| The 16 mutants added in round 2 | 16 killed, run again by me (M) |
| The whole gated spec on the final files | **not complete**: 83 of 260 run (the builder's 58 and my 25), all killed; 177 not run (RX-8) |
| The rules, runner and scorer specs in round 2 | not tested (696 mutants; no file of theirs changed in this round) |
