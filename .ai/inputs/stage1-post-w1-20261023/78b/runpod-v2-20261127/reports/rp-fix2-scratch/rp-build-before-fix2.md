# rp-build: the 7-8B kit off RunPod REST v1 (builder report for General Implementation XII)

Status: **DONE in the worktree; nothing committed.** Written 2026-11-27 16:29 UTC. Builder: one agent, no sub-agent.

Tags: M measured, R path:line, E estimate, I inference. Paths are relative to
`WS = /private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78/ws-rp`
unless they start with `/`. `KIT = runkit/stage1-78b`. `SC = B/reports/rp-build-scratch`.

## 0. Summary

- `host.py`, `budget.py` and `account.py` call RunPod REST v2 (`https://api.runpod.io/v2`). The balance stays on
  GraphQL. No REST v1 URL or path call is left in the kit's live code (M: scanner, section 5).
- The kit's records keep their keys. One function, `host.record_of()`, reads a v2 pod object (R: KIT/host.py:194).
- **M: 7-8B suite 749 passed under the network-deny sandbox** (675 at 5469c6a; 74 new test cases, all in
  `tests/test_gated_78b.py`). **M: stage-1 kit suite 762 passed** (unchanged; `runkit/stage1-olmo/` not touched).
- **M: all four mutation specs: 910 mutants, 910 killed, 0 survived, 0 invalid** (gated 214 = 128 + 86 new `R91-m-*`;
  rules 253; runner 151; scorer 292). Every shard's baseline exited 0 with the same command.
- **Three things the lead must know first:**
  1. **One file outside the owned set changed: `KIT/tests/test_stage1_runkit.py`** (8 lines added, 1 changed). Its copy
     pin held `budget.py` and `account.py` to the stage-1 kit's bytes, so R-91 point 6 could not pass the suite without
     it. Section 6, open point 1. Accept it or reject it.
  2. **One new file: `KIT/tests/fixtures/runpod_v2_pods_openapi_extract.json`** (17 kB): the pod schemas of the lead's
     OpenAPI file, structure only. The create-body test needs the specification inside the repository.
  3. **REST v1 sites outside this kit are still live and are not fixed here** (section 8): the judge pod route
     (`scripts/gate_b_mac_judges/pod/podhost.py`, which `judge_units_stage1.py launch` uses) and the in-pod stop
     timer's REST stop route (`experiments/durability/`). The in-pod timer keeps its `runpodctl` and GraphQL routes.
- No network call, no pod, no install, no commit, no git state change. One command ran longer than 10 minutes
  (section 3, command 17).

## 1. Items of R-91

All tests named below are in `KIT/tests/test_gated_78b.py` (section 4b, R: lines 516-1417).

| R-91 point | Status | Code (R) | Tests |
|---|---|---|---|
| 1. One v2 transport; same header; same refusal on non-2xx; status codes and error field names only | done | KIT/host.py:99 (`REST`), :145-157 (`api`), :160-167 (`error_field_names`), :133 (`Failure`) | `test_r91_api_calls_rest_v2_with_the_bearer_key_and_keeps_only_the_names_of_an_errors_fields`; `test_r91_a_reply_that_is_not_2xx_refuses_the_read_the_listing_and_the_create` (10 codes and no reply) |
| 2. One mapping from a v2 pod to the kit's record | done | KIT/host.py:194-208 (`record_of`), :174-191 (`ssh_address`), :128-129 (`SAFE`, unchanged) | `test_r91_record_of_gives_the_kits_record_keys_each_from_its_v2_field`; `test_r91_the_ssh_address_is_port_22_over_tcp_from_the_v2_ports_and_connection_refuses_without_one` (18 cases) |
| 3. Create: `POST /v2/pods`, v2 body from today's values; `create-intent.json` without env | done | KIT/host.py:355-364 (`create_body`), :384-388 | `test_r91_the_create_body_is_the_specifications_create_pod_request_with_todays_values` (both families) |
| 4. Read `GET /v2/pods/{id}`; stop `POST /v2/pods/{id}/action {"action":"stop"}`, then read until EXITED; never delete | done | KIT/host.py:278 (`STOP_ACTION`), :281-301 (`stop_id`), :410-417 (`get`) | `test_r91_stop_sends_the_stop_action_and_only_the_status_exited_confirms` (8 statuses); `test_r91_a_refused_stop_action_is_retried_with_the_same_sleeps_and_the_read_still_decides`; `test_r91_a_read_that_is_not_a_pod_object_refuses` |
| 5. List: `GET /v2/pods`, every page | done | KIT/host.py:211-233 (`pods_listing`), :236-241 (`list_pods`), :304-306 (`named_pods`) | `test_r91_the_listing_follows_the_pagination_to_the_last_page` (3 pages); `test_r91_a_listing_that_is_not_complete_refuses_and_never_gives_a_shorter_list` (11 faults); `test_r91_a_listing_without_an_end_refuses_at_the_page_limit` |
| 6. Budget: every status but EXITED and TERMINATED counts; balance on GraphQL; `account.py` the same way | done | KIT/budget.py:36 (`NOT_RUNNING`), :115-118, :121-126, :129-148; KIT/account.py:18, :39, :46 | `test_r91_the_budget_counts_every_pod_whose_status_is_not_exited_or_terminated` (11 statuses); `test_r91_the_budget_sees_the_pods_of_every_page`; `test_r91_budget_py_run_as_a_script_reads_the_balance_over_graphql_and_the_pods_over_rest_v2`; `test_r91_account_lists_the_pods_the_same_way_and_prints_the_same_summary_fields` |
| 7. Price guard reads `cost` | done | KIT/host.py:400-405 | `test_create_refuses_a_missing_non_finite_or_over_ten_dollar_price_and_names_the_78b_pod` (20 cases, now on the v2 fake); `test_r91_a_reply_with_only_the_v1_price_key_has_no_price_and_the_pod_is_stopped` |
| 8. No rollback flag | done | none exists (R: KIT/host.py:99) | the transport test holds that `rest.runpod.io` and `/v1` are in none of the three files |
| Nothing from env in a file or printout | done | KIT/host.py:385-388, :397, :415 | `test_r91_nothing_of_a_pods_env_reaches_a_saved_file_or_a_printout` |
| The fakes have the specification's form | done | fixture: KIT/tests/fixtures/runpod_v2_pods_openapi_extract.json | `test_r91_the_fakes_have_the_specifications_form` |

Details of each point:

**Point 1.** `api()` is the old function with the new base URL. The header, the timeout (60 s) and the status-0 rule
for "no reply" are unchanged. On an HTTP error it returns the status code and `{"error": {"fields": [...]}}`: the
names of the v2 error fields present (`title`, `status`, `detail`, `errors`, `code`), never a value. Without a reply it
returns `{"error": "<exception class name>"}` (as before). `Failure` is a `dict` subclass made only in `api()`; a
caller saves a failed reply only when it is a `Failure`, so no reply text can reach a file.

**Point 2.** The mapping (also in host.py's docstring, R: KIT/host.py:44-61, and in the README):

| Record key | From the v2 pod |
|---|---|
| `id`, `name`, `gpu` | the same keys |
| `desiredStatus` | `status` |
| `costPerHr` | `cost` |
| `publicIp`, `portMappings` | `runtime.ports[]` item with `private` 22 and `type` tcp: its `ip`, and `{"22": public}`. Without one, and only while the status is RUNNING, `ssh.direct`'s `host` and `port`. Else `None`. |
| `volumeInGb` | `mounts.persistent.size` |
| `containerDiskInGb` | `disk` |
| `lastStartedAt` | `startedAt` (I: the brief did not name this key; see open point 5) |
| `machineId`, `lastStatusChange` | `None` |

No key was added. The test holds the key tuple, each key's source, that 24 other pod fields (env, args, cmd, the v1
key names) do not move the record, and that a reply that is not an object gives every key as `None`.

**Point 3.** The body (R: KIT/host.py:361-364):
`{"name", "image", "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1}, "cloud": "SECURE", "disk", "mounts": {"persistent": {"size": volume_gb, "path": "/workspace"}}, "ports": ["22/tcp"], "env", "cmd"}`.
- v1 `dockerStartCmd` (an argument list) is v2 **`cmd`** (the container CMD in exec form). The plugin's table says
  `args` (one string). The specification has both; `cmd` takes the same list, so no shell quoting can change
  `["bash", "-c", SCRIPT]`. Precedence: the specification over the table (M: `BaseContainerConfig.cmd` in the lead's
  file; the lead's live pod keys hold `cmd`).
- v1 `interruptible: false` and `supportPublicIp: true` have no v2 field (M: neither name is in the lead's file). A v2
  pod is on demand; 22/tcp in `ports` gives the public mapping.
- The test checks the body against `CreatePodRequest` with `allOf` and `unevaluatedProperties: false` resolved, holds
  the exact values, and shows the reader refuses each of the 11 v1 keys, a missing `name` or `image`, and 12 broken
  forms.
- M: the real body is 12,034 bytes (limit 102,400): timer settings from `experiments.durability pod-timer-settings`
  (offline), a synthetic public key. All env values are strings (v2 requires that).

**Point 4.** The tries and sleeps are unchanged (5 stop tries with 5, 10, 20, 40, 60 s; 12 reads with 10 s). Only
the exact status `EXITED` confirms. PROVISIONING, STARTING, RUNNING, ERROR, TERMINATED, an unknown status and no
status leave `confirmed` False. `get()` now also refuses a 200 reply that is not an object (before: a crash).

**Point 5.** The listing sends `includeClusterPods=true` and follows `pagination.nextCursor` (URL-quoted) while
`hasNextPage` is true. A refusal, never a shorter list, when: a page is not 200; `pods` is not a list; an item is not
an object; there is no `pagination` block; `hasNextPage` is not a boolean; a next page has no cursor or a cursor
already used; more than `LIST_PAGES_MAX` = 50 pages. `named_pods()`, `budget.py` and `account.py` all use it.

**Point 6.** `budget.counts_as_running(status)` is false only for the exact strings `EXITED` and `TERMINATED`.
`budget.py` imports `host` at the call (`host.py` imports `budget` at its top). A listing that fails makes
`budget.py` exit non-zero with "cannot list pods (N)", not 0 and not 3 (the guard's own refusal), so `launch.py`
refuses with or without the guard-off record. `account.py` keeps its file's keys and its printed keys; its
`running` list uses the budget's rule (a starting pod is shown).

**Existing gated mutants.** M: every find text of the 128 earlier gated mutants (7 in host.py) and of the runner
spec's host.py mutant still occurs exactly once. None was re-targeted. No other spec holds a mutant of the three files.

## 2. Files changed, with SHA-256 (M: `shasum -a 256` at 16:28 UTC, after the last run)

| File (under WS) | Lines +/- | SHA-256 |
|---|---|---|
| runkit/stage1-78b/host.py | +173 / -27 | 15d82c9a14214db911b9be2038ddd91c9c45d6f822d55000a9e7ee6791ec3456 |
| runkit/stage1-78b/budget.py | +33 / -3 | 97682fc2046597cdb33a3bf21779be4e4a006b2b0e6a733780f82a2f0a65ac09 |
| runkit/stage1-78b/account.py | +16 / -3 | 33cfb74f51cfb0e55ccc75cd88857d1a152bd6905eb7777f0d8ce6461fa4a793 |
| runkit/stage1-78b/README.md | +50 / -3 | 4f1f1f9e82fecd6232ba6a1ce508281baa100c4ec7f5ad079596f6f1ac5a66b5 |
| runkit/stage1-78b/tests/test_gated_78b.py | +854 / -39 | 446eff494ffe1af0ea71803855cc792eab9d32a518a758c7cdecc643507b6efd |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | +775 / -1 | e3ddf9042ae5d1f8d1ace1eae2b816c9bb0973e8849071f189d7b87fb7cfb091 |
| runkit/stage1-78b/tests/test_stage1_runkit.py (**not in the owned set**) | +8 / -1 | 3b2f5d6c0ec8215ad031e52cd370eaf6184128b4536832cdfcbb9aa2c9ae1926 |
| runkit/stage1-78b/tests/fixtures/runpod_v2_pods_openapi_extract.json (**new**) | 17,005 bytes | 68f6a67e0295917048dd126379721a96c35533fe5b2b240461c0d00fb49b3462 |

- `RULES-78B.md`: unchanged. M: it has no line that names the API (`grep -ci runpod` = 0).
- `runkit/stage1-olmo/`: unchanged (M: `git diff --quiet -- runkit/stage1-olmo`).
- Not a repository file: `WS/tmp/engine-y-34bfd288` (67 MB), copied from MAIN with `cp -pR` for the stage-1 suite.
  M: the two trees' file hashes are equal (3,848 files; combined digest 389c9ecc… on both sides). Git ignores it.
  It is still there for the lead's own run of the stage-1 suite; delete it with the worktree.
- MAIN was only read (the Python, the engine-Y tree).

Scratch scripts (not repository files; kept as evidence, under `SC/`): `make_v2_fixture.py` (builds the extract from
`B/lead/rp-v2-openapi.json`), `add_r91_mutants.py` (writes the 86 mutants; refuses a find text that is not exactly
once), `run_shards.py` (parallel shards, each under `sandbox-exec`).

## 3. Commands run, with exit status

`PY` and `SB` as in the brief. All from `WS` unless said. Each pytest and mutation command ran under
`sandbox-exec -p "$SB"`.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | `PY -B -m pytest -p no:cacheprovider -q runkit/stage1-78b/tests` at 5469c6a | 0 | 675 passed, 49 s |
| 2 | `cp -pR MAIN/tmp/engine-y-34bfd288 WS/tmp/` and two `find … shasum` digests | 0 | equal |
| 3 | `PY -B -m pytest … runkit/stage1-olmo/tests` at 5469c6a | 0 | 762 passed, 40 s |
| 4 | the four runners with `BASELINE` at 5469c6a | 0 each | 8 s, 1 s, 15 s, 20 s |
| 5 | `PY -B SC/make_v2_fixture.py B/lead/rp-v2-openapi.json KIT/tests/fixtures/runpod_v2_pods_openapi_extract.json` | 0 | 40 schemas, source SHA-256 61739e73… |
| 6 | `PY -B -m py_compile host.py budget.py account.py` | 0 | it wrote a `__pycache__` folder; removed at once |
| 7 | pytest on the gated file (several development runs) | 1, then 0 | first run 3 failed (my test data), then 209, later 212 passed |
| 8 | the whole 7-8B suite after the code change | 1 | 1 failed: `test_the_kit_compiles_holds_no_secret_and_keeps_the_copied_files_byte_for_byte` (the copy pin; open point 1) |
| 9 | the same after the pin's edit | 0 | 746, then 747 passed |
| 10 | `PY -B SC/add_r91_mutants.py KIT` | 0 | 128 kept + 86 new = 214 |
| 11 | `run_mutants_gated_78b.py` on the first 84 R-91 mutants (two runs) | 0, then 1 | 42 killed; 41 killed and **1 survived** (`R91-m-list-status-unchecked`) |
| 12 | the same on that one mutant after a new test case (a whole listing under status 206) | 0 | killed |
| 13 | `PY -B -m experiments.durability pod-timer-settings … --out SC/…` (offline, under the sandbox) and a size check | 0 | body 12,034 bytes; the settings file was deleted |
| 14 | **final** 7-8B suite: `PY -B -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short --basetemp SC/pt-final78 runkit/stage1-78b/tests` | 0 | **749 passed, 52 s** |
| 15 | **final** stage-1 suite, the same form on `runkit/stage1-olmo/tests` | 0 | **762 passed, 40 s** |
| 16 | `PY -B SC/run_shards.py WS SC/mut-final gated 27 0 3`, then `… 4 7` | 0, 0 | 108 + 106 killed (411 s, 343 s) |
| 16b | `… rules 64 0 3` | 0 | 253 killed (58 s) |
| 16c | `… runner 10 0 4`, then `… 5 15` | 0, 0 | 50 + 101 killed (98 s, 351 s) |
| 17 | `… scorer 15 0 6`; `… 7 13`; `… 14 16`; `… 17 19` | 0, 0, 0, 0 | 105 + 105 + 45 + 37 killed (224 s, **634 s**, 403 s, 360 s) |
| 18 | a check over the 48 shard reports | 0 | each mutant run once; every baseline 0; each report's spec hash and kit tree hashes equal the final files |
| 19 | `rp_api_inventory.py runkit/stage1-78b --scope rest` (markdown and `--json`), and on `runkit/stage1-olmo` | 0 | section 5 |
| 20 | `shasum -a 256` of the changed files; `git status --short`; `git diff --quiet -- runkit/stage1-olmo` | 0 | section 2 |

**Command 17, second batch, ran 634 s**: over the 10-minute rule by 34 s. The tool moved it to the background at
590 s and it finished there with exit 0. I ran no second copy and waited for it. Seven parallel shards of the slower
scorer mutants were too many; the last two batches used three.

Evidence: `SC/mut-final/{gated,rules,runner,scorer}-NN.json` (48 reports), `SC/mb0-*.json` (baselines at 5469c6a),
`SC/mr91-{a,b,c}.json` (the development runs with the one survivor), `SC/scanner-after.md`, `SC/scanner-after.json`,
`SC/scanner-stage1-olmo.json`.

## 4. Suites and mutation runs

| Suite | Before (5469c6a) | After | 
|---|---|---|
| 7-8B kit, under the sandbox | 675 passed | **749 passed** (74 new cases) |
| stage-1 kit, under the sandbox | 762 passed | **762 passed** |

| Spec | Mutants | Killed | Survived | Invalid |
|---|---|---|---|---|
| mutation_spec_gated_78b.json | 214 (128 + 86 `R91-m-*`) | 214 | 0 | 0 |
| mutation_spec_rules_78b.json | 253 | 253 | 0 | 0 |
| mutation_spec_runner_78b.json | 151 | 151 | 0 | 0 |
| mutation_spec_scorer_78b.json | 292 | 292 | 0 | 0 |
| All | **910** | **910** | 0 | 0 |

A kill is the runner's own rule: pytest exit 1 with a FAILED line and no ERROR line.

The 86 new mutants by rule: transport and error text 6; record mapping 8; SSH address 9; create body and the saved
create records 19; price guard 2; read 3; stop 10; listing 14; budget 12; `account.py` 3 (M: counted from the spec).

**Full-run commands for the lead** (from the checkout root; each is one foreground or background command):

```
PY=/Users/spiderishi/Coding/attribution/tmp/minimal-experiment-20261002/venv/bin/python
SB='(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'
ROOT=<the checkout>; OUT=<a new folder outside it>
cd $ROOT
PYTHONDONTWRITEBYTECODE=1 sandbox-exec -p "$SB" $PY -B -m pytest -p no:cacheprovider -q -rfE runkit/stage1-78b/tests
PYTHONDONTWRITEBYTECODE=1 sandbox-exec -p "$SB" $PY -B -m pytest -p no:cacheprovider -q -rfE runkit/stage1-olmo/tests
sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/run_mutants_gated_78b.py  $ROOT $OUT/gated  $OUT/gated.json  ALL
sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/run_mutants_78b.py        $ROOT $OUT/rules  $OUT/rules.json  ALL
sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/run_mutants_runner_78b.py $ROOT $OUT/runner $OUT/runner.json ALL
sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/run_mutants_scorer_78b.py $ROOT $OUT/scorer $OUT/scorer.json ALL
```

E (from my shard times, run alone, not in parallel): gated about 20 min, rules about 5 min, runner about 15 min,
scorer about 45 min. In shards: `$PY -B SC/run_shards.py $ROOT $OUT SPEC SIZE FIRST LAST` (it adds the sandbox itself;
use at most 4 shards at a time for gated, 3 for scorer).

## 5. Scanner

`PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` on WS, exit 0 (M;
`SC/scanner-after.md`, `SC/scanner-after.json`).

- **REST v1 URL or path hits in live code, not marked: 0.**
- REST v1 hits in the three tools: 5, all in docstrings (KIT/host.py:64, 65, 66, 212, 356: the text "POST /pods",
  "GET /pods"). The scanner tags them comment/doc.
- The scanner reads a bare `"/pods"` path as v1 unless the line names the file's v2 base. The two call lines
  (R: KIT/host.py:220, :384) carry `# rp-migrate: ignore (a path under REST, the v2 base)`. I: the scanner clears them
  because the comment names `REST`, which it knows as this file's v2 base; the marker says the same thing.
- Markers, in owned files only. `rp-migrate: ignore` regions around the kit's record keys in `host.py`, `budget.py`,
  `account.py`. `rp-migrate: keep-v1` on the three GraphQL balance lines (`budget.py`, `account.py`): the scanner's
  own name for "a GraphQL call with no v2 equivalent". File-level `ignore` in `tests/test_gated_78b.py` (the fake of
  v2), the fixture (RunPod's own schema names) and `tests/mutation_spec_gated_78b.json` (the mutants' replace texts
  hold REST v1 forms on purpose). Summary line (M): 3 kept on purpose, 176 marked false positives, 44 mentions in comments or docs.
- **Field-name hits outside the owned set: 13 lines in 8 files. No marker added there.** Each reads the kit's own
  records, which `record_of()` fills:

| File:line | Key | What it reads |
|---|---|---|
| backup_records_stage1.py:381 | publicIp | every `publicIp` saved under `hosts/` (the backup's address scan) |
| derive_78b_basis.py:256 | costPerHr | `create-result.json`'s `pod.costPerHr` |
| judge_units_stage1.py:617, 628 | costPerHr | the judge pod's `pod.json` |
| judge_units_stage1.py:622 | desiredStatus | the stop result's key (`stops.jsonl`) |
| plan_tool.py:6336, 6347 | desiredStatus | `pod-latest.json` (`confirm-stopped`) |
| seal.py:272 | costPerHr | `pod.json` |
| status.py:24 | costPerHr | `pod.json` |
| tests/test_rules_78b.py:1198, 1200 | volumeInGb, gpuTypeIds | a synthetic `create-result.json` and `create-intent.json` of the 17 measured (v1-time) kits |
| tests/test_stage1_judge_route.py:399, 408 | desiredStatus, costPerHr | a synthetic stop result and `pod.json` |

- `tests/test_pp10_guard.py:72, 140`: the GraphQL URL in the guard's tests (not owned; correct as they are).

## 6. Open points (not decided by the builder)

1. **The copy pin (decision needed).** `KIT/tests/test_stage1_runkit.py` (not owned) held every copied file outside
   the `adapted_by_*` lists to `COPY-MANIFEST.json`'s hashes and to the stage-1 kit's bytes, and held `budget.py`'s
   hash by name (R at 5469c6a: lines 371-378). R-91 makes `budget.py` and `account.py` differ. I added
   `ADAPTED_BY_R91 = {"account.py", "budget.py"}` beside `ADAPTED_BY_R2_K2` (the file's own way: "COPY-MANIFEST.json
   is not K2's file, so they are listed here"; R: KIT/tests/test_stage1_runkit.py:361-364, :375) and replaced the hash
   line with a check that `KITS_GLOB` and `LOCK_NAME` are the same lines in both kits' files (R: :384-385), which is
   what that line's comment says it guards. No mutant of any spec depends on those lines (M: all 910 killed).
   Alternative: none that keeps `budget.py` working; the stage-1 kit's file calls the dead host. `COPY-MANIFEST.json`
   (not owned) is unchanged, so its note ("the rest stay byte-identical") is now out of date for these two files; so
   is one docstring line in `tests/test_pp10_guard.py:131`.
2. **`includeClusterPods=true` on the listing.** The lead's live `GET /v2/pods` had no parameter. v2 leaves cluster
   member pods out by default; point 5 says the budget must see every pod, so I send it. The specification defines
   the parameter. Risk (I): if the live API refuses it, the listing refuses (loud, before any create). The first
   live `account.py` run shows it. To drop it: one string at KIT/host.py:219 and five test path strings.
3. **A counted pod without a price counts at $0/h** (R: KIT/budget.py:140-141, `p.get("costPerHr") or 0.0`,
   unchanged from v1). With v2, `cost` is a required field "returned in every status", so this should not happen;
   but if a PROVISIONING pod's `cost` were null or 0, that pod is in the list and adds $0. I did not change the rule.
   A fail-closed choice would count such a pod at `rules.MAX_PRICE_USD` or the planning price.
4. **ERROR counts as running** (the brief's words: EXITED "or a terminal status the spec defines"; the specification
   lets a pod in ERROR be started again, so it is not terminal). Consequence: a pod left in ERROR counts at its
   remaining cap, then at `CAP_FALLBACK_H` = 15 h for ever, until someone deletes it. Whether RunPod bills a pod in
   ERROR is not in the specification.
5. **`lastStartedAt` from `startedAt`.** The brief's mapping list did not name `lastStartedAt` or `lastStatusChange`.
   I mapped the first to v2's `startedAt` and set the second to `None`. No kit file reads either (M: grep).
6. **`ssh.direct` as the second source of the SSH address**, only while RUNNING. The specification says
   `runtime.ports[]` is the live mapping and that `ssh.direct` "can still appear on a stopped pod". If the lead wants
   one source only, remove 5 lines (R: KIT/host.py:186-190) and four test cases.
7. **Error text is dropped.** Per point 1, a failed create records the status code and field names only; the
   `detail` and `errors` texts (which say why a 400 or 422 happened) are not kept anywhere. The specification's table
   by status: 422 the body breaks the contract; 400 a cross-field rule or no capacity; 402 balance; 403 no access
   to the pool; 429 rate limit; 5xx transient. If the lead wants `title` and `code` kept (short, no request text): a
   one-line change in `error_field_names`.
8. **A stop of a pod that is already EXITED** answers 409 (the specification), so the stop is retried 5 times
   (135 s of sleeps) before the read confirms it. The result is right (confirmed), only slow. The tries were to stay
   the same, so I did not shorten this.
9. **`startSsh`.** The body does not send v2's `startSsh` (today's values only). The kit sends its own `PUBLIC_KEY`
   in env, as with v1, and the specification says `startSsh` only injects that variable when the request does not set
   it. Whether sshd comes up the same way on a v2-created pod is a live check (section 7).
10. **Does `GET /v2/pods` list TERMINATED pods?** Not stated. If it does, a deleted pod with a host's exact name
    would be taken as an orphan by `reconcile` (as v1's listing would have). Pod names carry the block and attempt
    suffix, so E: unlikely.

## 7. Not testable without a live pod

- A real `POST /v2/pods`: that the API accepts this body (`cmd` as a list, a 10,620-character env value, the
  persistent mount, which the specification marks deprecated), and returns 201 with `cost`.
- That a pod created this way starts the stop timer's command, starts sshd from `PUBLIC_KEY`, and publishes 22/tcp.
- The live shape of `runtime.ports[]` and `ssh.direct` on a RUNNING pod, and on a STARTING one.
- A real stop action and the status sequence after it; the 409 on a second stop.
- `includeClusterPods=true` and a real second page (the account has few pods; a `limit=1` read would show it).
- Rate limits (429) during the 12 confirmation reads.
- The key's scope: the specification names `pods:read` and `pods:write`; a key without the second gets 403.
- SSH against a v2 pod's address.

A cheap first live step for the lead: `account.py` (read-only: the balance and the listing), then
`budget.py` with no arguments (read-only).

## 8. Known limits: REST v1 sites not fixed here

- **`runkit/stage1-olmo/` (frozen), M (scanner):** `account.py:28`, `budget.py:105`, `host.py:53` (the base URL),
  `host.py:139` (`/pods/{pod_id}/stop`), `host.py:154` and `host.py:222` (`/pods`). That kit cannot list, create,
  read or stop a pod until it is moved.
- **The judge pod route, R: `scripts/gate_b_mac_judges/pod/podhost.py:338-341`** (a v1 create body; the file names
  `rest.runpod.io`). `KIT/judge_units_stage1.py launch` runs it (R: KIT/judge_units_stage1.py:4, :89, :238). The
  7-8B judge pods cannot be created until it is moved. Not in the kit's folder, not in the owned set.
- **The in-pod stop timer, R: `experiments/durability/pod_timer/pod_timer.py:178`** and
  `experiments/durability/shutdown_timer.py:342-344`: its REST stop route is `rest.runpod.io/v1/pods/ID/stop`. Its
  other routes are `runpodctl pod stop`, `runpodctl stop pod` and the GraphQL `podStop` mutation. I: GraphQL still
  answers (the brief), and `runpodctl` in the image may or may not depend on v1 (not measured). The timer is the
  money backstop: check on the first live pod that a stop from inside works.
- Other files that name `rest.runpod.io` (M: grep): `runkit/gate-b-olmo/`, `runkit/family-probe/`,
  `runkit/family-probe-olmo3/`, `runkit/kill-test-stage0/` (host.py, budget.py, account.py each),
  `experiments/durability/{launcher,runpod_provider,shutdown_timer}.py`, `experiments/durability/watchdog/watchdog.py`,
  `research/side-notes/causal-study-20261012/operator-kit/`, `.ai/inputs/headroom-20261005/run-scripts/`.
- The budget guard reads the other kits' `hosts/` folders for caps (unchanged). It no longer shares a file with
  them: each working copy runs its own `budget.py`.

## 9. Alternatives and why this one

- **Where the mapping lives.** In `host.py` (the ruling asks for the mapping to be documented there); `budget.py`
  imports `host` at the call. Alternative: the transport in `budget.py`, which `host.py` already imports. Refused:
  the host tool would then get its API from the budget file.
- **The fake.** Behind `host.api`'s `urlopen`, so the real `api()` builds every request and each test holds the base
  URL and the header. Alternative: replace `host.api` (the old test's way). Refused: it cannot see a wrong URL.
- **The specification in the tests.** An extract in `tests/fixtures/` with the source's SHA-256, made by a script.
  Alternatives: the whole 500 kB file (heavy), or a hand-written property table (not the specification).
- **`cmd`, not `args`.** Above, point 3.
- **Simpler alternative to the whole change:** none. v1's host name does not resolve.

## 10. Acceptance criteria

| Criterion | Result |
|---|---|
| 7-8B suite passes under the sandbox; before and after counts | passed: 675 -> 749 (M) |
| Stage-1 suite 762 unchanged | passed: 762 (M) |
| All four specs, shards under 10 minutes, every mutant killed, none invalid | 910 of 910 killed (M); **one batch of 14 ran 634 s** |
| Full-run commands | section 4 |
| Scanner: no REST v1 URL or path call site in live code | passed (M); field hits outside the owned set listed, no markers there |
| Report: items, hashes, commands, open points, live-only list | sections 1, 2, 3, 6, 7 |
| Nothing written outside WS and B/reports | passed, with the one named exception inside WS (`tests/test_stage1_runkit.py`) and the new fixture |

---

# Fix round 1

Status: **DONE in the worktree; nothing committed.** Written 2026-11-27 17:58 UTC. Builder: one agent, no sub-agent.
Input: `B/reports/rp-verify.md` (its one section, read in full: 10 findings, 4 minor and 6 nit; no major).
Tags and short names as above (`WS`, `KIT`). `F1 = B/reports/rp-fix1-scratch` (this round's scripts and result files).
Line numbers are those of the final files (SHA-256 in F1.3). No network call, no pod, no install, no agent, no commit,
no git state change (M: `git rev-parse HEAD` = 5469c6a; `git status --short` shows the same 7 changed files and 1 new
file as before this round).

## F1.0 Summary

- **RV-1 to RV-9: fixed, each with a test and a mutant. RV-10: not changed** (it needs the lead's decision and two
  files outside the owned set; the proposed words are in F1.1).
- **M: 7-8B suite 808 passed** under the network-deny sandbox (749 before this round; 59 new test cases).
  **M: stage-1 kit suite 762 passed** (unchanged).
- **M: gated spec 244 mutants (214 + 30 new `R91F1-m-*`): 244 killed, 0 survived, 0 invalid**, each run once with the
  final files; every shard's baseline exited 0 with the same command. The verifier's nine survivors (V01, V03, V04,
  V05, V06, V11, V13, V17, V18) are in the spec now, and each is killed.
- **M: scanner: 0 REST v1 URL or path call sites in live code** (the same 13 field-name lines outside the owned set).
- **Three behavior changes the lead should know** (each is the verifier's recommended fix; details in F1.4):
  1. `budget.py`: a counted pod without a price counts at **$10/h** (`rules.MAX_PRICE_USD`), not $0.
  2. `account.py`: a listing that is not complete gives `"pods": null`, `pods_status` not 200 and a **non-zero exit**.
  3. `host.py`: the listing sends **`limit=100`** on every page; a reply cut short counts as "no reply" (status 0).
- The rules, runner and scorer specs were **not** run again in full (no mutant of theirs is in a file this round
  changed, except the runner spec's one `host.py` mutant, which I ran: killed).

## F1.1 Findings

All tests are in `KIT/tests/test_gated_78b.py`. "Killed by" is the first failed test the kit's runner reported (M:
`F1/mf1-a.json`, `F1/mf1-b.json`, `F1/observed-killed-by.json`); the runner uses `-x`, so a later test that would
also fail is not shown.

| ID | Status | Change (R) | Tests (R: line) | Mutants (`R91F1-m-…`), all killed (M) |
|---|---|---|---|---|
| RV-1 | fixed | KIT/budget.py:127-136 (`counted_price`), :42 (`MAX_PRICE`), :158-160 (the row and the money use it), :30 (`math`); docstring :18-21; README.md:193-196 | `test_r91_f1_a_counted_pod_without_a_price_counts_at_the_ten_dollar_limit_never_at_zero` (:1462; 20 cases: 15 values that are no price, 5 prices) | `rv1-no-price-counts-zero`, `rv1-zero-is-a-price`, `rv1-negative-is-a-price`, `rv1-boolean-is-a-price`, `rv1-non-finite-is-a-price`, `rv1-too-large-counts-zero`, `rv1-no-price-at-the-planning-price`, `rv1-committed-from-the-raw-price`, `rv1-row-shows-the-raw-price` |
| RV-2 | fixed | KIT/account.py:45-46 (`listed`, `pods_status`), :48-49 (`rows` is `None`), :54-56 (the printout), :58-59 (the exit); docstring :14-17; README.md:198-201 | `test_r91_f1_account_never_shows_a_listing_that_is_not_complete_as_an_account_without_pods` (:1599; 13 faults); `test_r91_f1_account_shows_no_pods_only_for_a_whole_listing_that_is_empty` (:1627); the 403 case of `test_r91_account_lists_the_pods_the_same_way_and_prints_the_same_summary_fields` (:1375-1384) | `rv2-incomplete-keeps-200`, `rv2-not-listed-is-no-rows`, `rv2-printed-pods-zero`, `rv2-printed-running-empty`, `rv2-exit-zero` |
| RV-3 | fixed (test gap; no code change) | code as it was: KIT/host.py:209 | `test_r91_record_of_gives_the_kits_record_keys_each_from_its_v2_field` (:923-924: no `status`, and `status` null, with `desiredStatus: "EXITED"`); `test_r91_f1_a_pod_with_only_the_v1_status_key_has_no_status_so_it_is_counted_and_confirms_no_stop` (:1494: the budget counts it, 12 reads confirm nothing) | `rv3-record-status-falls-back-to-v1-key` (V01) |
| RV-4 | fixed (test gap; no code change) | code as it was: KIT/host.py:398 | `test_r91_f1_a_created_reply_without_an_id_is_not_a_created_pod` (:1513; id absent, null, empty: no `pod.json`, three looks, "pod creation failed (201)"; then the pod in the listing is stopped as an orphan by the next create) | `rv4-create-reply-without-id-is-created` (V06) |
| RV-5 | fixed (test gap; no code change) | code as it was: KIT/host.py:305 (the stop's read), :422 (`get`) | `test_r91_f1_a_pod_read_under_a_status_that_is_not_200_confirms_no_stop` (:1536; 201, 202, 203, 206); `test_r91_f1_a_failed_read_after_a_good_one_keeps_the_status_that_was_read` (:1551); `test_r91_a_read_that_is_not_a_pod_object_refuses` (:1138-1141: `get` under 201, 202, 203, 206) | `rv5-stop-read-any-2xx` (V03), `rv5-stop-read-status-unchecked` (V04), `rv5-get-any-2xx` (V11) |
| RV-6 | fixed (test gap; no code change) | code as it was: KIT/host.py:309, KIT/budget.py:124, :155 | the stop's status list now has `exited`, `Exited`, ` EXITED`, `EXITED `, `EXITED\n`, `STOPPED` (:1042-1043); the budget's has `Exited`, ` EXITED`, `EXITED `, `EXITED\n`, `terminated` (:1253-1254); `test_r91_f1_the_budget_counts_a_listed_pod_without_an_id_at_the_fallback_cap` (:1564; id absent, null, empty) | `rv6-stop-confirms-case-folded` (V05), `rv6-stop-confirms-stripped`, `rv6-budget-status-stripped` (V17), `rv6-budget-skips-a-pod-without-id` (V18) |
| RV-7 | fixed (test gap; no code change) | code as it was: KIT/host.py:390-392 | the request's canary is in EVERY value of the fake settings' env and in `ssh/key.pub` (:531, :717-729); `create-intent.json`'s five keys are held (:532, :1026, :1411); each value the request's env held is searched for under `hosts/` (:1412-1416) | `rv7-intent-saves-the-public-key` (V13), `rv7-intent-saves-a-settings-env-value` |
| RV-8 | fixed | KIT/host.py:79 (`import http.client`), :160-162 (`api`), :171 (`error_field_names`); docstring :67-68; README.md:184-185 | `test_r91_f1_a_reply_cut_short_is_no_reply_so_the_stops_tries_go_on_and_a_create_looks_for_its_pod` (:1682) | `rv8-cut-reply-not-caught`, `rv8-cut-error-body-not-caught` |
| RV-9 | fixed | KIT/host.py:103-105 (`LIST_PAGE_SIZE = 100`), :227-228 (the query), docstring :66, :222-224; README.md:164 | `test_r91_f1_the_listing_asks_for_pages_of_100_with_both_parameters_on_every_page` (:1730); the 10 path strings of the earlier listing, budget and account tests; the fake now keeps v2's rule for `limit` (:682-686) | `rv9-no-limit`, `rv9-limit-first-page-only`, `rv9-page-size-default` |
| RV-10 | **not changed** | none | none | none |

Notes by finding:

**RV-1.** `counted_price(price)` returns the record's `costPerHr` when it is an `int` or `float` (not a boolean) that
is finite and above 0, else `MAX_PRICE`. So no cost, null, 0, 0.0, -5, -0.01, text, true, false, a list, an object,
NaN, +infinity, -infinity and 10^400 each count at $10/h (M: 15 h gives 150.00 USD in each case); 0.01, 2, 1.85, 10.0
and 25.0 count as they are (25.0: a pod that is not a kit's can cost more than the limit). The row keeps its four
keys; its `costPerHr` is the price that was counted. In each case the guard allows the last whole hour of a new
$1.85 pod that keeps the $6 reserve and refuses the next hour with exit 3. The verifier's case (cost -5, a 539 h pod
allowed) now refuses (M: the case "negative").

**RV-2.** The file's five keys are the same. `pods_status` is the failing code (403, 500, 206, 0), or the text
`"incomplete"` when every reply came under 200 but the listing has no end or is not in v2's form. M: the 11 faults of
`LISTING_FAULTS`, more than 50 pages, and no reply at all, each with five pods (three counted) behind the listing.
The balance (`myself`) is still saved and printed. The exit is a text exit (status 1), after the file is written.

**RV-3 to RV-7.** No kit code changed: in each case the code was right and a test was missing (the verifier's
words). Each of the verifier's nine surviving mutants is now in the spec with the same find and replace text
(M: `B/reports/rp-verify-scratch/my-mutants.json`), and each is killed. Two more beside them: a stop confirmed
after `strip()`, and a settings env value saved in the intent.

**RV-8.** `http.client.HTTPException` (the parent of `IncompleteRead`) is now in both `except` lists. M (the test):
with two cut replies to the stop action and two cut reads, `host.py stop` makes 3 action tries with sleeps of 5 and
10 s, confirms on the third read, and writes its `stops.jsonl` line; a cut listing refuses with
"cannot list pods (0)"; a create whose 201 reply is cut writes `create-result.json` with status 0 and
`{"error": "IncompleteRead"}`, finds its pod in the listing and stops it as an orphan (before this fix: a traceback
after `create-intent.json`, with no look for the pod); an HTTP error whose body is cut gives its code and no field
name. Only the class name of the error is kept: the cut body's bytes are in no file (M: the canary).

**RV-9.** Each page asks for 100 pods. `includeClusterPods=true` and `limit=100` are on every page: the
specification says a cursor is valid only with the parameters that issued it (M: `PaginationCursor` in the lead's
file). `LIST_PAGES_MAX` stays 50, so the listing now refuses past 5,000 pods (before: 50,000). M: 250 pods on a
fake whose own page is 1,000 come in three pages.

**RV-10 (not changed; the lead's decision).** The verifier asks the lead to accept the builder's change to
`KIT/tests/test_stage1_runkit.py` and to correct two statements that are now out of date. Both are in files outside
the owned set (`KIT/COPY-MANIFEST.json`, `KIT/tests/test_pp10_guard.py`), so I did not edit them. Proposed words:
- `KIT/tests/test_pp10_guard.py:131`: "account.py is a script (byte-identical to the stage-1 kit's)" to
  "account.py is a script (since R-91 it reads the pods over REST v2 and is no longer the stage-1 kit's bytes)".
- `KIT/COPY-MANIFEST.json`, the `note`: after "the rest stay byte-identical", add "except budget.py and account.py
  (R-91, 27 Nov 2026: RunPod REST v2; `ADAPTED_BY_R91` in tests/test_stage1_runkit.py)".
  I: check first whether a record or a test pins this file's hash; I did not check.

**Existing mutants re-targeted (the same mutation on the changed line; noted in the spec's `note`):**
- `R91-m-list-no-cluster-pods`: the query line now holds `limit`; the mutation still removes `includeClusterPods`.
- `R91-m-account-running-only`: the line now ends `if listed else None`.
- M: every find text of the four specs occurs exactly once in its file (244, 253, 151, 292).

## F1.2 Commands run, with exit status

`PY` and `SB` as in the brief. Each pytest and mutation command ran under `sandbox-exec -p "$SB"`, from `WS`.

| # | Command (short form) | Exit | Result (M) |
|---|---|---|---|
| 1 | `git status --short`, `git rev-parse HEAD`, `shasum -a 256` of the 8 files (before any edit) | 0 | equal to the verifier's table |
| 2 | edits: `host.py`, `budget.py`, `account.py`, `README.md` (inline scripts, each replacement exactly once); `python3 F1/edit_tests_1.py KIT`; the new tests (`F1/new_tests.py.txt`) | 0 | |
| 3 | `PY -B -m pytest -p no:cacheprovider -q -rfE … KIT/tests/test_gated_78b.py` (development runs) | 1, then 0 | first run 1 failed (my test: `ssh/key.pub` holds the canary by design), then 271 passed |
| 4 | `python3 F1/add_fix1_mutants.py KIT` | 0 | 214 kept (2 re-targeted) + 30 new = 244 |
| 5 | the whole 7-8B suite | 0 | 808 passed, 55 s |
| 6 | `PY -B KIT/tests/run_mutants_gated_78b.py WS F1/mf1-a.scratch F1/mf1-a.json <16 ids>` | 0 | 16 killed, baseline 0 (172 s) |
| 7 | the same, `F1/mf1-b.json`, 14 new ids and `R91-m-list-no-cluster-pods`, `R91-m-account-running-only`, `R91-m-list-cursor-not-sent` | 0 | 17 killed, baseline 0 (145 s) |
| 8 | `PY -B -I …/rp_api_inventory.py runkit/stage1-78b --scope rest` (markdown and `--json`) | 0, 0 | F1.5 |
| 9 | `PY -B B/reports/rp-build-scratch/run_shards.py WS F1/mut-final gated 27 0 3` | 0 | 108 killed (**598 s**; see below) |
| 10 | the same, `… 4 5`; `… 6 7`; `… 8 9` | 0, 0, 0 | 54 + 54 + 28 killed (357 s, 250 s, 253 s) |
| 11 | `PY -B KIT/tests/run_mutants_runner_78b.py WS … K3g-m-host-no-with-base` | 0 | 1 killed, baseline 0 |
| 12 | the stage-1 kit suite (`runkit/stage1-olmo/tests`) | 0 | 762 passed, 40 s |
| 13 | **final** 7-8B suite: `PYTHONDONTWRITEBYTECODE=1 sandbox-exec -p "$SB" $PY -B -m pytest -p no:cacheprovider -q -rfE --show-capture=no --tb=short --basetemp F1/pt-78 runkit/stage1-78b/tests` | 0 | **808 passed, 56 s** |
| 14 | `shasum -a 256` of the 8 files; `git rev-parse HEAD`; `git status --short`; `git diff --quiet -- runkit/stage1-olmo`; `find . -name __pycache__` outside `tmp/`; a check over the 10 shard reports | 0 | F1.3; HEAD 5469c6a; stage-1 kit unchanged; 0 `__pycache__`; each of the 244 mutants once, all killed (exit 1, a FAILED line, no ERROR line), every baseline 0, each report's spec hash and the hashes of `host.py`, `budget.py`, `account.py`, `test_gated_78b.py`, `test_stage1_runkit.py` equal the final files |

**Command 9 ran 598 s**, 3 s past my tool's 595 s limit: the tool moved it to the background at 595 s and it ended
there with exit 0. I ran no second copy and read its result before the next command. Four shards at once are too
many for the longer test file; the later runs used two at a time.

After command 5 no file of `WS` changed: commands 6 to 14 ran on the final bytes (M: the hashes in the shard reports).

Evidence: `F1/mut-final/gated-00.json` … `gated-09.json`, `F1/mf1-a.json`, `F1/mf1-b.json`, `F1/runner-one.json`,
`F1/observed-killed-by.json`, `F1/scanner-fix1.md`, `F1/scanner-fix1.json`. Scripts: `F1/edit_tests_1.py`,
`F1/new_tests.py.txt`, `F1/add_fix1_mutants.py` (it refuses a find text that is not exactly once).

## F1.3 Files changed in this round, with the final SHA-256 (M: after the last run)

| File (under WS) | Lines +/- against 5469c6a | SHA-256 |
|---|---|---|
| runkit/stage1-78b/host.py | +183 / -28 | ba333224575a45141ed139a8e250c52a50f3a101d95e81f1ad9f04895c201a2b |
| runkit/stage1-78b/budget.py | +55 / -6 | 5b8a9a97a377251d6a4511635a55c71e3a7bb689e54f241089cddf4b7cdb0cb5 |
| runkit/stage1-78b/account.py | +30 / -6 | 9d03a3d12343c4b69b158912a05c61340fcda14351f2f99cdc85830e94710eee |
| runkit/stage1-78b/README.md | +61 / -3 | 0ea75b6ff4dfc411079e5e09266ac44d14d6099c00eb8361177aa63528ab6077 |
| runkit/stage1-78b/tests/test_gated_78b.py | +1181 / -39 | 8d27c12feffe2aa12f0f4714dd36ad438b4739282e958e95e9afa9f84693788f |
| runkit/stage1-78b/tests/mutation_spec_gated_78b.json | +1045 / -1 | 152aec8bc2759d63a8c63b29ee8441025554ab93352d5c35f4e9efa41ecd0cd6 |

Not changed in this round (the same hashes as in section 2 and in the verifier's section 8):

| File | SHA-256 |
|---|---|
| runkit/stage1-78b/tests/test_stage1_runkit.py | 3b2f5d6c0ec8215ad031e52cd370eaf6184128b4536832cdfcbb9aa2c9ae1926 |
| runkit/stage1-78b/tests/fixtures/runpod_v2_pods_openapi_extract.json | 68f6a67e0295917048dd126379721a96c35533fe5b2b240461c0d00fb49b3462 |

The hashes of section 2 for the six files above are replaced by this table. `runkit/stage1-olmo/` and every file
outside the owned set: unchanged in this round.

## F1.4 Open points of this round (not decided by the builder)

1. **RV-1, the price for a pod without one.** I took the verifier's first choice ($10/h). Consequences:
   - If REST v2 gives `cost` 0 or null for a pod that is PROVISIONING (the specification says `cost` is returned in
     every status; not measured live), each such pod counts at $10/h until its cap. With today's balance that
     refuses a second launch while the first pod starts. The refusal is exit 3 with a `budget-checks.jsonl` line that
     shows the pod at 10.0.
   - $10/h is an upper bound for a kit's pod only. A pod of another kind without a price could cost more.
   - NaN and +infinity refused every launch before (exit 3, by arithmetic). Now they count at $10/h like any
     other value that is not a price. This is the one place where the new rule is less strict than the old one.
   - The other choice (exit non-zero whenever a counted pod has no price) is stricter and is one line. The lead decides.
2. **RV-9, `limit=100` is a second parameter that the lead's live read did not send** (the first is
   `includeClusterPods=true`, open point 2 of section 6). Both are in the specification. If the live API refuses
   one, the listing refuses, loudly and before any create. The first live `account.py` run shows it, and since
   RV-2 it exits non-zero and prints `"pods": null` in that case.
3. **RV-2, `pods_status` can now be text** (`"incomplete"`). M (grep): no kit file reads `account-latest.json`.
4. **RV-8 covers `host.api()` only.** The GraphQL balance calls (`budget.call`, `account.call`) still let a cut
   reply through as a traceback: a non-zero exit, so a refusal, as before.
5. **RV-10** (above): the lead's decision, and two files outside the owned set.
6. Section 6's open points 1, 2 and 4 to 10 are as they were. Open point 3 of section 6 is RV-1: closed by this round,
   subject to point 1 here.

## F1.5 Scanner (M)

`PY -B -I …/runpod-migrate/scripts/rp_api_inventory.py runkit/stage1-78b --scope rest` on WS, under the sandbox:
exit 0 (`F1/scanner-fix1.md`, `F1/scanner-fix1.json`).
- REST v1 hits in live code without a marker: **0**. With a marker, outside tests: 0.
- REST v1 hits in comments or documents: 18 (`host.py:64, 65, 66, 218, 365`; `README.md:161-164`; `seal.py:46, 79`;
  `tests/test_round33.py:3`; 6 in `tests/test_gated_78b.py`, which also has the file marker). Each is the text `/pods`.
- Field-name hits outside the owned set, without a marker: the same 13 lines in 8 files as in section 5.
- No marker was added or removed in this round. The new lines of `budget.py` and `account.py` that hold a record
  key lie inside the `rp-migrate: ignore` regions that were there.

## F1.6 Acceptance criteria of this round

| Criterion | Result |
|---|---|
| Every major and minor finding fixed, with a test and, for a rule, a mutant | passed: RV-1, RV-2, RV-3, RV-4 (no major finding existed) |
| Every cheap nit fixed | RV-5, RV-6, RV-7, RV-8, RV-9 fixed; **RV-10 not changed** (not the builder's decision; files outside the owned set) |
| The 7-8B suite under the network-deny sandbox | passed: 808 (M) |
| The mutants added in this round | 30 of 30 killed, 0 invalid (M); the whole gated spec: 244 of 244 killed (M) |
| The stage-1 kit's 762 unchanged | passed: 762 (M) |
| The rules, runner and scorer specs in full | **not tested in this round** (696 mutants; none is in a file this round changed, except the runner spec's one `host.py` mutant: killed) |
| No network, pod, install, agent, commit or git state change | passed |

Not testable without a live pod: the list in section 7, and for this round: whether a live PROVISIONING pod's
`cost` is a price (RV-1), and whether the live API takes `limit=100` with `includeClusterPods=true` (RV-9).

Full-run command for the lead (the gated spec, 244 mutants; E: about 25 minutes alone):

```
sandbox-exec -p "$SB" $PY -B runkit/stage1-78b/tests/run_mutants_gated_78b.py $ROOT $OUT/gated $OUT/gated.json ALL
```

In shards: `$PY -B B/reports/rp-build-scratch/run_shards.py $ROOT $OUT gated 27 FIRST LAST`, two shards at a time
(shards 0 to 9).
