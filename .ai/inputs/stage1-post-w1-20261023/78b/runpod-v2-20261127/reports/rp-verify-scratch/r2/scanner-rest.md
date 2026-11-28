# Runpod API inventory — `/private/tmp/claude-501/-Users-spiderishi-Coding-attribution--claude-worktrees-goofy-jennings-12ae35/2e006469-731b-4a21-8c98-93331af24388/scratchpad/b78/reports/rp-verify-scratch/r2/C/runkit/stage1-78b`

| Generation | Call sites | Files |
| --- | --- | --- |
| GraphQL (legacy) | 27 | 5 |
| REST v1 (legacy) | 65 | 6 |
| v1/GraphQL field names | 223 | 17 |
| Possible indirect call sites (review by hand) | 129 | 17 |
| REST v2 (current) | 21 | 7 |

## Verdict

- **9 file(s) need migration.**
- **48 legacy mention(s) are in comments or docs**, not live call sites. Reported below, excluded from the plan — but check for commented-out v1 code.
- **3 legacy call site(s) are kept on purpose** (`rp-migrate: keep-v1`) in 2 file(s) — rollback paths or GraphQL-only calls. Excluded from the plan and from `--fail-on-legacy`.
- **249 hit(s) are marked false positives** (`rp-migrate: ignore`) in 6 file(s) — code that is already correct, not legacy being retained. Excluded from the plan and from `--fail-on-legacy`.
- **7 file(s) are already on REST v2** — leave them alone.
- Scope is `rest`: GraphQL call sites are reported but excluded from the migration plan.

## GraphQL (legacy)

| Location | Match | Action |
| --- | --- | --- |
| `account.py:42` _(kept on purpose)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2<br>Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `account.py:51` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `account.py:55` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `budget.py:40` _(kept on purpose)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `budget.py:149` _(kept on purpose)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/mutation_spec_gated_78b.json:1184` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/mutation_spec_gated_78b.json:1904` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1216` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1246` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1272` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2<br>Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1321` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1327` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1328` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1353` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1361` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1366` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1368` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1373` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1384` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1580` _(false positive)_ | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_gated_78b.py:1581` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1619` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1621` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1623` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_gated_78b.py:1634` _(false positive)_ | `myself` | Account fields (email, clientBalance, currentSpendPerHr) have no REST v2 equivalent — keep this GraphQL call. If you only use `myself` to reach `pods`/`endpoints`, use GET /v2/pods and GET /v2/serverless instead. |
| `tests/test_pp10_guard.py:72` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |
| `tests/test_pp10_guard.py:140` | `api.runpod.io/graphql` | GraphQL endpoint. → REST v2 https://api.runpod.io/v2 |

## REST v1 (legacy)

| Location | Match | Action |
| --- | --- | --- |
| `README.md:161` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:162` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:163` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `README.md:164` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:64` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:65` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:66` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:218` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `host.py:365` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `seal.py:46` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `seal.py:79` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:1167` _(false positive)_ | `rest.runpod.io/v1` | REST v1 base URL. → https://api.runpod.io/v2 |
| `tests/mutation_spec_gated_78b.json:1596` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array)<br>→ POST /v2/pods/{id}/action with {"action": "start\|stop\|restart"}. v1 `reset` has no direct v2 action. |
| `tests/mutation_spec_gated_78b.json:1599` _(false positive)_ | `/pods/{pod_id}/stop` | → POST /v2/pods/{id}/action with {"action": "start\|stop\|restart"}. v1 `reset` has no direct v2 action. |
| `tests/mutation_spec_gated_78b.json:1787` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:1788` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:1806` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/mutation_spec_gated_78b.json:1932` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:13` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:630` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:632` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:672` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:673` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:768` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:836` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:838` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:839` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:866` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:867` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:868` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:869` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:876` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:883` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:886` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:985` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:997` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1010` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1045` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1055` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1059` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1153` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1165` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1166` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1167` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1172` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1273` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1300` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1301` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1329` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1330` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1362` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1363` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1429` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1531` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1635` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1693` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1726` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1740` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1741` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1742` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1882` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1893` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1938` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_gated_78b.py:1939` _(false positive)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |
| `tests/test_round33.py:3` _(comment/doc)_ | `/pods` | v1 /pods → /v2/pods (response is now {"pods": [...]}, not a bare array) |

## v1/GraphQL field names

| Location | Match | Action |
| --- | --- | --- |
| `README.md:173` _(comment/doc)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `README.md:174` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `README.md:175` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:176` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `README.md:177` _(comment/doc)_ | `volumeInGb` | → `mounts.persistent.size` |
| `README.md:178` _(comment/doc)_ | `containerDiskInGb` | → `disk` |
| `README.md:180` _(comment/doc)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `README.md:191` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:199` _(comment/doc)_ | `costPerHr` | → `cost` |
| `README.md:202` _(comment/doc)_ | `costPerHr` | → `cost` |
| `account.py:10` _(comment/doc)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `account.py:48` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `account.py:49` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `account.py:56` _(false positive)_ | `costPerHr` | → `cost` |
| `backup_records_stage1.py:35` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `backup_records_stage1.py:375` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `backup_records_stage1.py:381` | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `budget.py:12` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `budget.py:18` _(comment/doc)_ | `costPerHr` | → `cost` |
| `budget.py:106` _(false positive)_ | `costPerHr` | → `cost` |
| `budget.py:128` _(comment/doc)_ | `costPerHr` | → `cost` |
| `budget.py:155` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `budget.py:158` _(false positive)_ | `costPerHr` | → `cost` |
| `budget.py:159` _(false positive)_ | `costPerHr` | → `cost` |
| `derive_78b_basis.py:256` | `costPerHr` | → `cost` |
| `host.py:50` _(comment/doc)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `host.py:51` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:52` _(comment/doc)_ | `costPerHr` | → `cost` |
| `host.py:53` _(comment/doc)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:54` _(comment/doc)_ | `portMappings` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:56` _(comment/doc)_ | `volumeInGb` | → `mounts.persistent.size` |
| `host.py:57` _(comment/doc)_ | `containerDiskInGb` | → `disk` |
| `host.py:59` _(comment/doc)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`.<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `host.py:132` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:133` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:209` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:210` _(false positive)_ | `costPerHr` | → `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `host.py:211` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `host.py:212` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `host.py:213` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `host.py:293` _(comment/doc)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:305` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:309` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `host.py:354` _(comment/doc)_ | `costPerHr` | → `cost` |
| `host.py:367` _(comment/doc)_ | `dockerStartCmd` | → `args` (a single string). v2 has no separate entrypoint override. |
| `host.py:368` _(comment/doc)_ | `interruptible` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `host.py:369` _(comment/doc)_ | `supportPublicIp` | Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `host.py:409` _(false positive)_ | `costPerHr` | → `cost` |
| `host.py:412` _(false positive)_ | `costPerHr` | → `cost` |
| `host.py:431` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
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
| `tests/test_gated_78b.py:529` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:530` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:618` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:619` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:749` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:764` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:770` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:780` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:783` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:788` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:896` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:897` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains.<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:898` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:901` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/test_gated_78b.py:902` _(false positive)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/test_gated_78b.py:903` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:904` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:905` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size` |
| `tests/test_gated_78b.py:907` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:908` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:909` _(false positive)_ | `vcpuCount` | → `cpu.id` / `cpu.vcpuCount` |
| `tests/test_gated_78b.py:910` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:911` _(false positive)_ | `containerDiskInGb` | → `disk` |
| `tests/test_gated_78b.py:912` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:918` _(false positive)_ | `dataCenterId` | On network volumes: → `dataCenter`. On pods it stays `dataCenterId`. |
| `tests/test_gated_78b.py:919` _(false positive)_ | `machineId` | Removed in v2. Host identity is no longer exposed; `dataCenterId` is the placement field that remains. |
| `tests/test_gated_78b.py:920` _(false positive)_ | `containerDiskInGb` | → `disk`<br>→ `mounts.persistent.size`<br>→ `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost`<br>→ `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:924` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:928` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size` |
| `tests/test_gated_78b.py:963` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:973` _(false positive)_ | `publicIp` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:974` _(false positive)_ | `portMappings` | → `runtime.ports[]` (`{private, public, type, ip}`), populated only while RUNNING. |
| `tests/test_gated_78b.py:987` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:992` _(false positive)_ | `imageName` | → `image`<br>→ `disk`<br>→ `mounts.persistent.size`<br>→ `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md.<br>→ `gpu.count`<br>→ `cloud`<br>Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/test_gated_78b.py:993` _(false positive)_ | `volumeMountPath` | → `mounts.persistent.path` (or `mounts.network[0].path`)<br>→ `args` (a single string). v2 has no separate entrypoint override.<br>Removed in v2 — no equivalent. Drop it or stay on v1/GraphQL for this call. |
| `tests/test_gated_78b.py:1037` _(false positive)_ | `gpuCount` | → `gpu.count` |
| `tests/test_gated_78b.py:1056` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1085` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1164` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1174` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1277` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1278` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1280` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1335` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1369` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1370` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1371` _(false positive)_ | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_gated_78b.py:1408` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR)<br>→ `cost` |
| `tests/test_gated_78b.py:1479` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1491` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1495` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1496` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1499` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1500` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1502` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1503` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1504` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1508` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1544` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1559` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1572` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1697` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1698` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1798` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1799` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1836` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1890` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1891` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1936` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1937` _(false positive)_ | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_gated_78b.py:1945` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1971` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1972` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1973` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1976` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:1986` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_gated_78b.py:2000` _(false positive)_ | `costPerHr` | → `cost` |
| `tests/test_rules_78b.py:1198` | `volumeInGb` | → `mounts.persistent.size`<br>→ `cost` |
| `tests/test_rules_78b.py:1200` | `gpuTypeIds` | → `gpu.id` (pods, single type) or `gpu.pools` (serverless, pool IDs). v2 takes no fallback list — see breaking-changes.md. |
| `tests/test_stage1_judge_route.py:399` | `desiredStatus` | → `status` (enum gained PROVISIONING, STARTING, ERROR) |
| `tests/test_stage1_judge_route.py:408` | `costPerHr` | → `cost` |

## Possible indirect call sites (review by hand)

| Location | Match | Action |
| --- | --- | --- |
| `README.md:205` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `README.md:206` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `README.md:207` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:15` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:16` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:17` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:52` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `account.py:55` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `host.py:219` _(comment/doc)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `host.py:230` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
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
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:786` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:794` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_fix_k_core.py:68` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_fix_k_core.py:184` | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:688` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:845` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1182` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1183` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1184` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1186` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1187` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1188` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1190` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1194` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1230` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1366` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1369` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1373` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1383` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1384` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1424` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1603` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1604` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1610` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1619` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1620` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1623` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1628` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1633` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
| `tests/test_gated_78b.py:1634` _(false positive)_ | `"pods"` | Resource name used as a bare string. If a helper joins it onto a base URL, it is a hidden call site — check how the path is built. |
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
| `README.md:155` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `account.py:9` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `budget.py:11` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `host.py:45` _(comment/doc)_ | `api.runpod.io/v2` | Already on REST v2. |
| `host.py:101` | `api.runpod.io/v2` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:7` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:45` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:67` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:89` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/fixtures/runpod_v2_pods_openapi_extract.json:1010` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/mutation_spec_gated_78b.json:1166` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/mutation_spec_gated_78b.json:1905` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:524` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:847` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:848` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:849` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:850` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:851` _(false positive)_ | `/v2/pods` | Already on REST v2. |
| `tests/test_gated_78b.py:855` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:860` _(false positive)_ | `api.runpod.io/v2` | Already on REST v2. |
| `tests/test_gated_78b.py:1737` _(false positive)_ | `/v2/pods` | Already on REST v2. |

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

