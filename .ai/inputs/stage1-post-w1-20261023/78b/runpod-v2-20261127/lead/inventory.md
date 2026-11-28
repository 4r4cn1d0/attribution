# Runpod API inventory — `/Users/spiderishi/Coding/attribution/runkit/stage1-78b`

| Generation | Call sites | Files |
| --- | --- | --- |
| GraphQL (legacy) | 6 | 3 |
| REST v1 (legacy) | 13 | 6 |
| v1/GraphQL field names | 46 | 14 |
| Possible indirect call sites (review by hand) | 93 | 13 |

## Verdict

- **13 file(s) need migration.**
- **15 legacy mention(s) are in comments or docs**, not live call sites. Reported below, excluded from the plan — but check for commented-out v1 code.

## GraphQL (legacy)

| Location | Match | Action |
| --- | --- | --- |
| `account.py:27` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2<br>Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `account.py:32` | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `account.py:35` | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `budget.py:104` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2<br>Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_pp10_guard.py:72` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_pp10_guard.py:140` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |

## REST v1 (legacy)

| Location | Match | Action |
| --- | --- | --- |
| `account.py:28` | `rest.runpod.io/v1` | REST v1 base URL. → https://api.runpod.io/v2<br>v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `budget.py:105` | `rest.runpod.io/v1` | REST v1 base URL. → https://api.runpod.io/v2<br>v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:69` | `rest.runpod.io/v1` | REST v1 base URL. → https://api.runpod.io/v2 |
| `host.py:156` | `/pods/{pod_id}/stop` | → POST /v2/pods/{id}/action with {"action": "start\|stop\|restart"}. v1 `reset` has no direct v2 action. |
| `host.py:171` | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:242` | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `seal.py:46` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `seal.py:79` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:513` | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:515` | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:561` | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array)<br>→ POST /v2/pods/{id}/action with {"action": "start\|stop\|restart"}. v1 `reset` has no direct v2 action. |
| `tests/test_gated_78b.py:564` | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_round33.py:3` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |

## v1/GraphQL field names

| Location | Match | Action |
| --- | --- | --- |
| `account.py:29` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `account.py:30` | `volumeInGb` | → `mounts.persistent.size` |
| `account.py:35` | `costPerHr` | → `cost` |
| `backup_records_stage1.py:35` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `backup_records_stage1.py:375` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `backup_records_stage1.py:381` | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `budget.py:89` | `costPerHr` | → `cost` |
| `budget.py:108` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `budget.py:111` | `costPerHr` | → `cost` |
| `budget.py:112` | `costPerHr` | → `cost` |
| `derive_78b_basis.py:256` | `costPerHr` | → `cost` |
| `host.py:27` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:91` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:92` | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:152` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:163` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:167` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:213` _(comment/doc)_ | `costPerHr` | → `cost` |
| `host.py:235` | `imageName` | → `image`<br>→ `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md.<br>→ `gpu.count`<br>→ `cloud` |
| `host.py:236` | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `host.py:237` | `volumeMountPath` | → `mounts.persistent.path` (or `mounts.network[0].path`) |
| `host.py:238` | `dockerStartCmd` | → `args` (a single string). v2 has no separate entrypoint override.<br>Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `host.py:255` | `costPerHr` | → `cost` |
| `host.py:258` | `costPerHr` | → `cost` |
| `host.py:276` | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `judge_units_stage1.py:617` | `costPerHr` | → `cost` |
| `judge_units_stage1.py:622` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `judge_units_stage1.py:628` | `costPerHr` | → `cost` |
| `plan_tool.py:6322` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `plan_tool.py:6336` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `plan_tool.py:6347` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `rules_78b.py:83` _(comment/doc)_ | `costPerHr` | → `cost` |
| `rules_78b.py:113` _(comment/doc)_ | `gpuTypeIds` | → `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md. |
| `rules_78b.py:114` _(comment/doc)_ | `costPerHr` | → `cost` |
| `rules_78b.py:271` _(comment/doc)_ | `containerDiskInGb` | → `disk` |
| `seal.py:221` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `seal.py:272` | `costPerHr` | → `cost` |
| `status.py:24` | `costPerHr` | → `cost` |
| `tests/conftest.py:121` _(comment/doc)_ | `machine (` | The v1/GraphQL `machine` object is gone in v2. Only `dataCenterId` survives. |
| `tests/test_gated_78b.py:516` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:517` | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:520` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_rules_78b.py:1198` | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_rules_78b.py:1200` | `gpuTypeIds` | → `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md. |
| `tests/test_stage1_judge_route.py:399` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_stage1_judge_route.py:408` | `costPerHr` | → `cost` |

## Possible indirect call sites (review by hand)

| Location | Match | Action |
| --- | --- | --- |
| `account.py:32` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:35` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:1069` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:1422` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:1875` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2116` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2120` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2132` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2139` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2155` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2156` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2255` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2266` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2272` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2273` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2276` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2303` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2313` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2393` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2394` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2439` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2440` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:2441` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:3526` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:3538` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:3649` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:3663` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:3671` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `plan_tool.py:4295` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `rules_78b.py:1269` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `seal.py:82` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `stage1_rules.py:833` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `stage1_rules.py:835` | `'pods'` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:146` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:207` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:228` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:231` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:258` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_fix_k_core.py:68` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_fix_k_core.py:184` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_kit_78b_shell.py:218` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:257` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:258` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:262` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:265` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:268` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:269` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:441` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:458` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:717` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:718` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:755` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:769` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:974` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1307` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1312` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1325` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1341` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1347` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1364` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1388` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1389` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1398` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1504` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_planning_ab_78b.py:1856` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_rules_78b.py:113` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_rules_78b.py:116` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_runner_ab_78b.py:1059` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_runner_ab_78b.py:1063` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_runner_ab_78b.py:1070` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_runner_ab_78b.py:1072` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_runner_ab_78b.py:1649` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:448` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:449` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:450` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:452` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:460` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:576` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:578` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:718` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:719` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:733` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:734` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:1267` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:1546` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:1548` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:1623` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:1669` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:1927` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:1959` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_scorer_block_78b.py:1978` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_stage1_runkit.py:409` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_stage1_runkit.py:416` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |

## Migration order

Fewest call sites first — each file is one reviewable commit.

1. `backup_records_stage1.py` — 1 call site(s)
1. `derive_78b_basis.py` — 1 call site(s)
1. `seal.py` — 1 call site(s)
1. `status.py` — 1 call site(s)
1. `plan_tool.py` — 2 call site(s)
1. `tests/test_pp10_guard.py` — 2 call site(s)
1. `tests/test_rules_78b.py` — 2 call site(s)
1. `tests/test_stage1_judge_route.py` — 2 call site(s)
1. `judge_units_stage1.py` — 3 call site(s)
1. `budget.py` — 6 call site(s)
1. `account.py` — 7 call site(s)
1. `tests/test_gated_78b.py` — 7 call site(s)
1. `host.py` — 15 call site(s)

