# Runpod API inventory — `/private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78/reports/rp-fix7-scratch/scan-copy/runkit/stage1-78b`

| Generation | Call sites | Files |
| --- | --- | --- |
| GraphQL (legacy) | 30 | 5 |
| REST v1 (legacy) | 75 | 6 |
| v1/GraphQL field names | 259 | 17 |
| Possible indirect call sites (review by hand) | 136 | 18 |
| REST v2 (current) | 22 | 7 |

## Verdict

- **9 file(s) need migration.**
- **48 legacy mention(s) are in comments or docs**, not live call sites. Reported below, excluded from the plan — but check for commented-out v1 code.
- **3 legacy call site(s) are kept on purpose** (`rp-migrate: keep-v1`) in 2 file(s) — rollback paths or GraphQL-only calls. Excluded from the plan and from `--fail-on-legacy`.
- **298 hit(s) are marked false positives** (`rp-migrate: ignore`) in 6 file(s) — code that is already correct, not legacy being retained. Excluded from the plan and from `--fail-on-legacy`.
- **7 file(s) are already on REST v2** — leave them alone.
- Scope is `rest`: GraphQL call sites are reported but excluded from the migration plan.

## GraphQL (legacy)

| Location | Match | Action |
| --- | --- | --- |
| `account.py:43` _(kept on purpose)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2<br>Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `account.py:52` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `account.py:56` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `budget.py:45` _(kept on purpose)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `budget.py:178` _(kept on purpose)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/mutation_spec_gated_78b.json:1184` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/mutation_spec_gated_78b.json:1904` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1260` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1290` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1319` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2<br>Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1368` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1374` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1375` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1400` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1408` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1409` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1414` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1416` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1421` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1432` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1630` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1631` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1669` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1671` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1673` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1684` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:3100` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:3101` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_pp10_guard.py:72` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_pp10_guard.py:141` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |

## REST v1 (legacy)

| Location | Match | Action |
| --- | --- | --- |
| `README.md:173` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:174` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:175` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:176` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:75` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:76` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:77` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:235` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:403` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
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
| `tests/test_gated_78b.py:849` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:851` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:852` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:879` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:880` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:881` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:882` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:889` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:896` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:899` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1006` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1018` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1031` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1041` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1080` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1090` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1094` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1188` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1200` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1201` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1202` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1208` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1320` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1347` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1348` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1376` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1377` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1410` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1411` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1477` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1580` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1685` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1744` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1777` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1791` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1792` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1793` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1933` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1944` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1989` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1990` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2251` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2262` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2329` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2423` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:2933` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_round33.py:3` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |

## v1/GraphQL field names

| Location | Match | Action |
| --- | --- | --- |
| `README.md:185` _(comment/doc)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `README.md:186` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `README.md:187` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:188` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `README.md:189` _(comment/doc)_ | `volumeInGb` | → `mounts.persistent.size` |
| `README.md:190` _(comment/doc)_ | `containerDiskInGb` | → `disk` |
| `README.md:192` _(comment/doc)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `README.md:205` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:225` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:228` _(comment/doc)_ | `costPerHr` | → `cost` |
| `account.py:11` _(comment/doc)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `account.py:49` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `account.py:50` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `account.py:57` _(false positive)_ | `costPerHr` | → `cost` |
| `backup_records_stage1.py:35` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `backup_records_stage1.py:375` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `backup_records_stage1.py:381` | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `budget.py:14` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `budget.py:23` _(comment/doc)_ | `costPerHr` | → `cost` |
| `budget.py:133` _(false positive)_ | `costPerHr` | → `cost` |
| `budget.py:157` _(comment/doc)_ | `costPerHr` | → `cost` |
| `budget.py:184` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `budget.py:187` _(false positive)_ | `costPerHr` | → `cost` |
| `budget.py:188` _(false positive)_ | `costPerHr` | → `cost` |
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
| `host.py:226` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:227` _(false positive)_ | `costPerHr` | → `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `host.py:228` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:229` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `host.py:230` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `host.py:311` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:323` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:327` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:388` _(comment/doc)_ | `costPerHr` | → `cost` |
| `host.py:405` _(comment/doc)_ | `dockerStartCmd` | → `args` (a single string). v2 has no separate entrypoint override. |
| `host.py:406` _(comment/doc)_ | `interruptible` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `host.py:407` _(comment/doc)_ | `supportPublicIp` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `host.py:447` _(false positive)_ | `costPerHr` | → `cost` |
| `host.py:450` _(false positive)_ | `costPerHr` | → `cost` |
| `host.py:469` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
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
| `tests/mutation_spec_gated_78b.json:2723` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2724` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/mutation_spec_gated_78b.json:2748` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/mutation_spec_gated_78b.json:2751` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:529` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:530` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:618` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:619` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:759` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:775` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:782` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:793` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:796` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:801` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:909` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:910` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:911` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:914` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/test_gated_78b.py:915` _(false positive)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/test_gated_78b.py:916` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:917` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:918` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size` |
| `tests/test_gated_78b.py:920` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:921` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:922` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:923` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:924` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `tests/test_gated_78b.py:925` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:931` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:932` _(false positive)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/test_gated_78b.py:933` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:937` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:941` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:980` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:993` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:994` _(false positive)_ | `portMappings` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:1008` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1013` _(false positive)_ | `imageName` | → `image`<br>→ `disk`<br>→ `mounts.persistent.size`<br>→ `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md.<br>→ `gpu.count`<br>→ `cloud`<br>Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/test_gated_78b.py:1014` _(false positive)_ | `volumeMountPath` | → `mounts.persistent.path` (or `mounts.network[0].path`)<br>→ `args` (a single string). v2 has no separate entrypoint override.<br>Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/test_gated_78b.py:1072` _(false positive)_ | `gpuCount` | → `gpu.count` |
| `tests/test_gated_78b.py:1091` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1120` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1199` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1210` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1324` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1325` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1327` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1382` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1417` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1418` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1419` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1456` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/test_gated_78b.py:1527` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1539` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1543` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1544` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1547` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1548` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1550` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1551` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1552` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1556` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1593` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1608` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1621` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1748` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1749` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1849` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1850` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1887` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1941` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1942` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1987` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1988` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1996` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2022` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2023` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2024` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2027` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2037` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2050` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2052` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2053` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2070` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2126` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2157` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2193` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2259` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2260` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2332` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2333` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2334` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2361` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2426` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2427` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2428` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2430` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2435` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2456` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2550` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2581` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2602` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2620` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2655` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:2722` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2957` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:3010` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:3011` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:3066` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_rules_78b.py:1253` | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_rules_78b.py:1255` | `gpuTypeIds` | → `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md. |
| `tests/test_stage1_judge_route.py:399` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_stage1_judge_route.py:408` | `costPerHr` | → `cost` |

## Possible indirect call sites (review by hand)

| Location | Match | Action |
| --- | --- | --- |
| `README.md:231` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `README.md:232` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `README.md:233` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:16` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:17` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:18` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:53` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:56` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `host.py:236` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `host.py:248` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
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
| `tests/test_gated_78b.py:858` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1218` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1219` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1220` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1222` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1223` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1224` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1226` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1230` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1231` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1234` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1237` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1274` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1414` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1417` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1421` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1431` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1432` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1472` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1653` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1654` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1660` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1669` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1670` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1673` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1678` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1683` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1684` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:2341` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:3040` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:3043` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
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
| `README.md:163` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `account.py:10` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `budget.py:13` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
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
| `tests/test_gated_78b.py:860` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:861` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:862` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:863` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:864` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:868` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:873` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:1788` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:3100` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |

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

