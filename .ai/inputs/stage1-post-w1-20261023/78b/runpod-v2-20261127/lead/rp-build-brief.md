# Builder brief: move the 7-8B kit off RunPod REST v1 (lead: General Implementation XII, 27 Nov 2026)

## Why
`rest.runpod.io` is NXDOMAIN on public DNS (M: `dig @1.1.1.1`, `dig @8.8.8.8`, 2026-11-27). So every REST v1 call in
`runkit/stage1-78b/` fails: the budget check, pod list, pod create, pod read and pod stop. Block 0 cannot launch.
RunPod's REST v2 at `https://api.runpod.io/v2` works with the account's key (M: the lead's read-only `GET /v2/pods`
replied 200 with top-level keys `pagination` and `pods`; each pod's keys: actions, args, cloud, cmd, cost, createdAt,
cudaVersion, dataCenterId, disk, env, globalNetworking, gpu, id, image, locked, mounts, name, ports, registry, runtime,
ssh, startedAt, status, tags, template). The GraphQL `myself { clientBalance currentSpendPerHr }` call still works and
has no v2 equivalent: it stays.

## Paths and rules
- MAIN = /Users/spiderishi/Coding/attribution (branch stageb-costs-and-recovery-safeguards-20261003, HEAD 5469c6a).
  READ-ONLY.
- B = /private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78
- WS = B/ws-rp: your worktree, detached at 5469c6a. Write only there and under B/reports/ (report
  `B/reports/rp-build.md`; scratch `B/reports/rp-build-scratch/`).
- The v2 OpenAPI spec, downloaded by the lead: `B/lead/rp-v2-openapi.json` (sha256 61739e732dc832c8…). The scanner's
  inventory: `B/lead/inventory.md`.
- RunPod's migration guide and mapping tables, on the Mac:
  `/Users/spiderishi/.claude/plugins/cache/runpod/runpod/1.4.0/skills/runpod-migrate/` (`SKILL.md`,
  `reference/rest-v1-to-v2.md`, `reference/breaking-changes.md`, `scripts/rp_api_inventory.py`). Precedence: observed live
  behavior > the spec > the tables.
- Python: PY = /Users/spiderishi/Coding/attribution/tmp/minimal-experiment-20261002/venv/bin/python, run with -B.
  SB = '(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'. The 7-8B kit suite and its mutation
  runners run under `sandbox-exec -p "$SB"`. If the stage-1 kit's suite needs `tmp/engine-y-34bfd288`, copy it from MAIN
  into WS's tmp/ with `cp -pR` and check it by shasum.
- **No network** (the spec is local), no pod, spend, install, download, agent, git state change, commit or message.
  Never open `tmp/hlc*`, `tmp/v3-prepared/`, `tmp/stage1-olmo/`, `tmp/stage1b/`, `tmp/scale-78b-*`, hidden or
  selector banks, sealed edits, judge outputs or answers. Never print or save a pod's `env` or any token.
- Run `date -u` in its own command before writing a time. Every command in the foreground, under 10 minutes; split
  long runs into shards. Mutation runs: a kill needs a real test failure; an error is an invalid run; the baseline uses
  the same command. Write your report first as a skeleton, then update it after each item.
- Tag claims M (measured), R (path:line), E (estimate), I (inference). Do not decide open design questions: list them.

## Owned files (runkit/stage1-78b/)
`host.py`, `budget.py`, `account.py`, the tests that fake the RunPod API (`tests/test_gated_78b.py` and any other that
does), `tests/mutation_spec_gated_78b.json` (and another spec only if a re-targeted mutant lives there), `README.md`
and `RULES-78B.md` lines that name the API. Nothing else. `runkit/stage1-olmo/` is frozen: do not touch it, and list
its REST v1 sites in the report as a known limit.

## The lead's ruling R-91: translate at the boundary; behavior unchanged
1. **One v2 transport.** `REST = "https://api.runpod.io/v2"`. The same Authorization header, the same refusal on any
   non-2xx, the same retry and sleep counts. Print status codes and v2 error field names only. Never print a response
   body that could hold `env`.
2. **One mapping from a v2 pod to the kit's record.** Every pod object goes through one function. It gives the kit's
   existing `SAFE` keys with their old meaning:
   - `desiredStatus` from `status`;
   - `costPerHr` from `cost`;
   - `publicIp` and `portMappings` (`{"22": <public port>}`) from v2's SSH or port fields (check the spec: `runtime.ports[]`
     items `{private, public, type, ip}`, and the `ssh` field), taking private port 22 over TCP;
   - `volumeInGb` from the persistent mount's size;
   - `containerDiskInGb` from `disk`;
   - `gpu`, `id` and `name` as they are;
   - `machineId`: v2 has no host identity, so `None`, documented. Add no new key unless a test shows it is needed.

   So `pod.json`, `pod-latest.json`, `create-result.json` and every reader of them stay unchanged: `judge_units_stage1.py`,
   `plan_tool.py`, `backup_records_stage1.py` and `derive_78b_basis.py` keep working, and so do the frozen tests. A
   test holds the record's key set and each key's mapping. Document the mapping in host.py and the README: these keys
   are the kit's record fields, not RunPod's field names.
3. **Create.** `POST /v2/pods` with v2's create body, built from exactly today's values: the name, the image, GPU
   `NVIDIA A100-SXM4-80GB` with count 1, secure cloud, on-demand (no spot), the container disk, a persistent volume of
   `volume_gb` mounted at `/workspace`, port 22/tcp public, the same env, and the start command (v1 `dockerStartCmd` to
   v2's field; check how the spec takes it and keep the same command).

   A test validates the built body against the spec's `CreatePodRequest`, with `allOf` resolved (the skill's merge
   script): every required field present, no field the schema lacks. `create-intent.json` keeps recording the request
   without env.
4. **Read and stop.**
   - Read with `GET /v2/pods/{id}`.
   - Stop with `POST /v2/pods/{id}/action` `{"action": "stop"}`, then read until the status is EXITED, with the same
     tries and sleeps. Never delete.
   - An unknown or new status (PROVISIONING, STARTING, ERROR or any other) is never "EXITED" for the stop confirmation.
5. **List.** `GET /v2/pods`, following `pagination` to the last page. Orphan detection and the budget must see every
   pod. A test uses two pages.
6. **Budget (money safety).** A pod counts as running, at its full remaining cap (or the fallback cap), unless its
   status is EXITED or a terminal status the spec defines. That includes PROVISIONING, STARTING and any unknown status:
   a starting pod must never be left out of the committed spend. Add a test per status value. The balance stays on
   GraphQL. `account.py` lists pods the same way and prints the same summary fields.
7. **Price guard.** `costPerHr` is read from v2's `cost`. A missing, non-finite or over-limit price still stops the pod
   at once.
8. **No rollback flag.** v1 is gone, so there is nothing to roll back to.

## Tests and mutants
- Fakes only. Move the fake API to v2 paths and the `{"pods": [...], "pagination": ...}` envelope.
- New tests:
  - pagination;
  - each status value in the budget and in the stop confirmation;
  - the record mapping key by key;
  - the create body against the spec;
  - the stop action body;
  - `connection()` from v2 ports;
  - a missing SSH port while starting, which must refuse;
  - a non-2xx reply, which must refuse;
  - nothing from `env` reaching any saved file or printout.
- Mutants for every new rule. Existing gated mutants whose find text changed are re-targeted with the same mutation,
  and noted.

## Acceptance
- **Suites:** the 7-8B kit suite passes under the network-deny sandbox (675 at 5469c6a; give before and after counts),
  and the stage-1 kit's 762 is unchanged.
- **Mutation specs:** all four kit specs, in shards under 10 minutes. Every mutant is killed and none is invalid; give
  the lead the full-run commands.
- **Scanner:** `rp_api_inventory.py runkit/stage1-78b --scope rest` on WS shows no REST v1 URL or path call site left in
  live code. Field-name hits in files outside the owned set read the kit's own records: list them with that reason, and
  add no markers there.
- **Report:**
  - each item done, partial or not done, with R: path:line and test names;
  - every file changed, with its SHA-256;
  - the commands run, with exit status;
  - open points;
  - what could not be tested without a live pod: create, stop and SSH against the real API.
