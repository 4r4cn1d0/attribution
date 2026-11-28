# Runpod API inventory — `/private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78/reports/rp-fix5-scratch/scan-copy/runkit/stage1-78b`

| Generation | Call sites | Files |
| --- | --- | --- |
| GraphQL (legacy) | 30 | 5 |
| REST v1 (legacy) | 75 | 6 |
| v1/GraphQL field names | 251 | 17 |
| Possible indirect call sites (review by hand) | 136 | 18 |
| REST v2 (current) | 22 | 7 |

## Verdict

- **9 file(s) need migration.**
- **48 legacy mention(s) are in comments or docs**, not live call sites. Reported below, excluded from the plan — but check for commented-out v1 code.
- **3 legacy call site(s) are kept on purpose** (`rp-migrate: keep-v1`) in 2 file(s) — rollback paths or GraphQL-only calls. Excluded from the plan and from `--fail-on-legacy`.
- **290 hit(s) are marked false positives** (`rp-migrate: ignore`) in 6 file(s) — code that is already correct, not legacy being retained. Excluded from the plan and from `--fail-on-legacy`.
- **7 file(s) are already on REST v2** — leave them alone.
- Scope is `rest`: GraphQL call sites are reported but excluded from the migration plan.

## GraphQL (legacy)

| Location | Match | Action |
| --- | --- | --- |
| `account.py:43` _(kept on purpose)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2<br>Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `account.py:52` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `account.py:56` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `budget.py:43` _(kept on purpose)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `budget.py:158` _(kept on purpose)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/mutation_spec_gated_78b.json:1184` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/mutation_spec_gated_78b.json:1904` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1259` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1289` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1318` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2<br>Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1367` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1373` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1374` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1399` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1407` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1408` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1413` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1415` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1420` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1431` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1628` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1629` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1667` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1669` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1671` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1682` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:2868` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:2869` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_pp10_guard.py:72` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_pp10_guard.py:141` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |

## REST v1 (legacy)

| Location | Match | Action |
| --- | --- | --- |
| `README.md:171` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:172` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:173` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:174` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:75` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:76` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:77` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:233` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:401` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `seal.py:46` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `seal.py:79` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:1167` _(false positive)_ | `rest.runpod.io/v1` | REST v1 base URL. → https://api.runpod.io/v2 |
| `tests/mutation_spec_gated_78b.json:1596` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array)<br>→ POST /v2/pods/{id}/action with {"action": "start\|stop\|restart"}. v1 `reset` has no direct v2 action. |
| `tests/mutation_spec_gated_78b.json:1599` _(false positive)_ | `/pods/{pod_id}/stop` | → POST /v2/pods/{id}/action with {"action": "start\|stop\|restart"}. v1 `reset` has no direct v2 action. |
| `tests/mutation_spec_gated_78b.json:1787` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:1788` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:1806` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:1932` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:2408` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:2409` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:13` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:630` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:632` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:637` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:638` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:677` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:678` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:779` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:848` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:850` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:851` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:878` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:879` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:880` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:881` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:888` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:895` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:898` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1005` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1017` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1030` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1040` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1079` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1089` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1093` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1187` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1199` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1200` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1201` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1207` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1319` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1346` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1347` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1375` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1376` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1409` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1410` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1476` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1579` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1683` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1742` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1775` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1789` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1790` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1791` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1931` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1942` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1987` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1988` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2249` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2260` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2327` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2420` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2701` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_round33.py:3` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |

## v1/GraphQL field names

| Location | Match | Action |
| --- | --- | --- |
| `README.md:183` _(comment/doc)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `README.md:184` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `README.md:185` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:186` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `README.md:187` _(comment/doc)_ | `volumeInGb` | → `mounts.persistent.size` |
| `README.md:188` _(comment/doc)_ | `containerDiskInGb` | → `disk` |
| `README.md:190` _(comment/doc)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `README.md:203` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:223` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:226` _(comment/doc)_ | `costPerHr` | → `cost` |
| `account.py:11` _(comment/doc)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `account.py:49` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `account.py:50` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `account.py:57` _(false positive)_ | `costPerHr` | → `cost` |
| `backup_records_stage1.py:35` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `backup_records_stage1.py:375` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `backup_records_stage1.py:381` | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `budget.py:12` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `budget.py:21` _(comment/doc)_ | `costPerHr` | → `cost` |
| `budget.py:115` _(false positive)_ | `costPerHr` | → `cost` |
| `budget.py:137` _(comment/doc)_ | `costPerHr` | → `cost` |
| `budget.py:164` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `budget.py:167` _(false positive)_ | `costPerHr` | → `cost` |
| `budget.py:168` _(false positive)_ | `costPerHr` | → `cost` |
| `derive_78b_basis.py:256` | `costPerHr` | → `cost` |
| `host.py:54` _(comment/doc)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `host.py:55` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:56` _(comment/doc)_ | `costPerHr` | → `cost` |
| `host.py:57` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:58` _(comment/doc)_ | `portMappings` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:67` _(comment/doc)_ | `volumeInGb` | → `mounts.persistent.size` |
| `host.py:68` _(comment/doc)_ | `containerDiskInGb` | → `disk` |
| `host.py:70` _(comment/doc)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`.<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `host.py:144` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:145` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:224` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:225` _(false positive)_ | `costPerHr` | → `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `host.py:226` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:227` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `host.py:228` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `host.py:309` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:321` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:325` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:386` _(comment/doc)_ | `costPerHr` | → `cost` |
| `host.py:403` _(comment/doc)_ | `dockerStartCmd` | → `args` (a single string). v2 has no separate entrypoint override. |
| `host.py:404` _(comment/doc)_ | `interruptible` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `host.py:405` _(comment/doc)_ | `supportPublicIp` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `host.py:445` _(false positive)_ | `costPerHr` | → `cost` |
| `host.py:448` _(false positive)_ | `costPerHr` | → `cost` |
| `host.py:467` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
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
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:172` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:179` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:288` _(false positive)_ | `allowedCudaVersions` | Moved, not removed → `gpu.allowedCudaVersions` / `gpu.minCudaVersion` on pod and endpoint create. Nested under `gpu` so they are unrepresentable on a CPU workload; left at the top level they 422. A non-empty allowedCudaVersions and minCudaVersion are mutually exclusive (400). |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:295` _(false positive)_ | `minCudaVersion` | Moved, not removed → `gpu.allowedCudaVersions` / `gpu.minCudaVersion` on pod and endpoint create. Nested under `gpu` so they are unrepresentable on a CPU workload; left at the top level they 422. A non-empty allowedCudaVersions and minCudaVersion are mutually exclusive (400). |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:364` _(false positive)_ | `templateId` | Still accepted on v2 create and update, but resolved once at request time with no link retained — later template edits no longer reach the resource. If this code edits templates to roll out changes, that rollout silently stops working; inline the container fields instead. See breaking-changes.md Class 2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:378` _(false positive)_ | `templateId` | Still accepted on v2 create and update, but resolved once at request time with no link retained — later template edits no longer reach the resource. If this code edits templates to roll out changes, that rollout silently stops working; inline the container fields instead. See breaking-changes.md Class 2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:444` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:451` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:604` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:682` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/mutation_spec_gated_78b.json:1227` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1229` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1230` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1236` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:1238` _(false positive)_ | `costPerHr` | → `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/mutation_spec_gated_78b.json:1239` _(false positive)_ | `costPerHr` | → `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/mutation_spec_gated_78b.json:1245` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`.<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/mutation_spec_gated_78b.json:1247` _(false positive)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/mutation_spec_gated_78b.json:1248` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`.<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/mutation_spec_gated_78b.json:1263` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/mutation_spec_gated_78b.json:1265` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/mutation_spec_gated_78b.json:1266` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/mutation_spec_gated_78b.json:1272` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `tests/mutation_spec_gated_78b.json:1274` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `tests/mutation_spec_gated_78b.json:1275` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `tests/mutation_spec_gated_78b.json:1283` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `tests/mutation_spec_gated_78b.json:1284` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `tests/mutation_spec_gated_78b.json:1292` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1293` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1299` _(false positive)_ | `portMappings` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/mutation_spec_gated_78b.json:1301` _(false positive)_ | `portMappings` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/mutation_spec_gated_78b.json:1302` _(false positive)_ | `portMappings` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/mutation_spec_gated_78b.json:1383` _(false positive)_ | `imageName` | → `image` |
| `tests/mutation_spec_gated_78b.json:1392` _(false positive)_ | `gpuTypeIds` | → `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md.<br>→ `gpu.count` |
| `tests/mutation_spec_gated_78b.json:1446` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `mounts.persistent.path` (or `mounts.network[0].path`) |
| `tests/mutation_spec_gated_78b.json:1482` _(false positive)_ | `dockerStartCmd` | → `args` (a single string). v2 has no separate entrypoint override. |
| `tests/mutation_spec_gated_78b.json:1486` _(false positive)_ | `interruptible` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/mutation_spec_gated_78b.json:1488` _(false positive)_ | `interruptible` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/mutation_spec_gated_78b.json:1491` _(false positive)_ | `interruptible` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/mutation_spec_gated_78b.json:1551` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:1553` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:1554` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:1634` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1635` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1643` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1644` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1652` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1653` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1659` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1661` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1662` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1886` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:1922` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2004` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2010` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2012` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2013` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2109` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2111` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2112` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2120` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2121` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2129` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2130` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2138` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2139` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2147` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2148` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2201` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2202` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2210` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2211` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/mutation_spec_gated_78b.json:2219` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2220` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2228` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2229` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/mutation_spec_gated_78b.json:2237` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2238` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/mutation_spec_gated_78b.json:2498` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2499` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2669` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2670` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:529` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:530` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:618` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:619` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:759` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:775` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:781` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:792` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:795` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:800` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:908` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:909` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:910` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:913` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/test_gated_78b.py:914` _(false positive)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/test_gated_78b.py:915` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:916` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:917` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size` |
| `tests/test_gated_78b.py:919` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:920` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:921` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:922` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:923` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `tests/test_gated_78b.py:924` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:930` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:931` _(false positive)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/test_gated_78b.py:932` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:936` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:940` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:979` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:992` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:993` _(false positive)_ | `portMappings` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:1007` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1012` _(false positive)_ | `imageName` | → `image`<br>→ `disk`<br>→ `mounts.persistent.size`<br>→ `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md.<br>→ `gpu.count`<br>→ `cloud`<br>Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/test_gated_78b.py:1013` _(false positive)_ | `volumeMountPath` | → `mounts.persistent.path` (or `mounts.network[0].path`)<br>→ `args` (a single string). v2 has no separate entrypoint override.<br>Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/test_gated_78b.py:1071` _(false positive)_ | `gpuCount` | → `gpu.count` |
| `tests/test_gated_78b.py:1090` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1119` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1198` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1209` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1323` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1324` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1326` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1381` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1416` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1417` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1418` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1455` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/test_gated_78b.py:1526` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1538` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1542` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1543` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1546` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1547` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1549` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1550` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1551` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1555` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1592` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1607` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1620` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1746` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1747` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1847` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1848` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1885` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1939` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1940` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1985` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1986` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1994` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2020` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2021` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2022` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2025` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2035` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2048` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2050` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2051` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2068` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2124` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2155` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2191` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2257` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2258` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2329` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2330` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2331` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2358` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2423` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2424` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2425` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2427` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2432` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2453` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2547` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2605` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2725` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2778` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2779` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2834` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_rules_78b.py:1248` | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_rules_78b.py:1250` | `gpuTypeIds` | → `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md. |
| `tests/test_stage1_judge_route.py:399` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_stage1_judge_route.py:408` | `costPerHr` | → `cost` |

## Possible indirect call sites (review by hand)

| Location | Match | Action |
| --- | --- | --- |
| `README.md:229` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `README.md:230` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `README.md:231` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:16` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:17` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:18` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:53` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:56` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `host.py:234` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `host.py:246` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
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
| `rules_78b.py:1284` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `seal.py:82` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `stage1_rules.py:833` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `stage1_rules.py:835` | `'pods'` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:146` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:207` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:228` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:231` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `states_tool.py:258` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:786` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:794` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/mutation_spec_gated_78b.json:2577` _(false positive)_ | `'pods'` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_fix_k_core.py:68` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_fix_k_core.py:184` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:697` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:857` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1217` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1218` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1219` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1221` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1222` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1223` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1225` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1229` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1230` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1233` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1236` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1273` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1413` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1416` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1420` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1430` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1431` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1471` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1651` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1652` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1658` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1667` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1668` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1671` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1676` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1681` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1682` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:2338` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:2808` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:2811` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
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
| `tests/test_stage1_runkit.py:416` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_stage1_runkit.py:423` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |

## REST v2 (current)

| Location | Match | Action |
| --- | --- | --- |
| `README.md:161` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `account.py:10` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `budget.py:11` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `host.py:47` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `host.py:113` | `api.runpod.io/v2` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:7` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:45` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:67` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:89` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:1010` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/mutation_spec_gated_78b.json:1166` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/mutation_spec_gated_78b.json:1905` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:524` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:859` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:860` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:861` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:862` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:863` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:867` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:872` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:1786` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:2868` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |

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

