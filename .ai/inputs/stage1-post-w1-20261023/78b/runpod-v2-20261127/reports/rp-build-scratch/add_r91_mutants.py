"""Adds the R-91 mutants to tests/mutation_spec_gated_78b.json (idempotent: R91-m-* entries are replaced)."""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1])
spec_path = kit / "tests" / "mutation_spec_gated_78b.json"
spec = json.loads(spec_path.read_text())
T = "tests/test_gated_78b.py::"
PART = {"host": "R-91 (host.py: the REST v2 transport, the one record mapping, create, read, stop, the paged listing)",
        "budget": "R-91 (budget.py: the count by status; the listing of every page)",
        "account": "R-91 (account.py: the same listing and the same rule for running)"}
M = []


def m(mid, describes, file, find, replace, killed_by):
    M.append({"id": "R91-m-" + mid, "part": PART[file.split(".")[0]], "describes": describes, "file": file, "find": find,
              "replace": replace, "killed_by": T + killed_by})


API = "test_r91_api_calls_rest_v2_with_the_bearer_key_and_keeps_only_the_names_of_an_errors_fields"
REC = "test_r91_record_of_gives_the_kits_record_keys_each_from_its_v2_field"
SSH = "test_r91_the_ssh_address_is_port_22_over_tcp_from_the_v2_ports_and_connection_refuses_without_one"
BODY = "test_r91_the_create_body_is_the_specifications_create_pod_request_with_todays_values"
STOP = "test_r91_stop_sends_the_stop_action_and_only_the_status_exited_confirms"
RETRY = "test_r91_a_refused_stop_action_is_retried_with_the_same_sleeps_and_the_read_still_decides"
NOT2 = "test_r91_a_reply_that_is_not_2xx_refuses_the_read_the_listing_and_the_create"
NOTPOD = "test_r91_a_read_that_is_not_a_pod_object_refuses"
PAGES = "test_r91_the_listing_follows_the_pagination_to_the_last_page"
FAULT = "test_r91_a_listing_that_is_not_complete_refuses_and_never_gives_a_shorter_list"
LIMIT = "test_r91_a_listing_without_an_end_refuses_at_the_page_limit"
BUDGET = "test_r91_the_budget_counts_every_pod_whose_status_is_not_exited_or_terminated"
BPAGES = "test_r91_the_budget_sees_the_pods_of_every_page"
ACCOUNT = "test_r91_account_lists_the_pods_the_same_way_and_prints_the_same_summary_fields"
ENV = "test_r91_nothing_of_a_pods_env_reaches_a_saved_file_or_a_printout"
PRICE = "test_create_refuses_a_missing_non_finite_or_over_ten_dollar_price_and_names_the_78b_pod"
V1PRICE = "test_r91_a_reply_with_only_the_v1_price_key_has_no_price_and_the_pod_is_stopped"

# ----- point 1: the transport ------------------------------------------------------------------------------------
m("rest-v1-base", "the transport is REST v1's base URL again", "host.py",
  'REST = "https://api.runpod.io/v2" ', 'REST = "https://rest.runpod.io/v1" ', PRICE)
m("no-authorization-header", "the calls carry no Authorization header", "host.py",
  'headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json",',
  'headers={"Content-Type": "application/json",', API)
m("budget-script-balance-not-asked", "budget.py's balance is a constant, not the GraphQL reply", "budget.py",
  '    me = call("POST", GRAPHQL, {"query": "query { myself { clientBalance currentSpendPerHr } }"})["data"]["myself"]\n',
  '    me = {"clientBalance": 1000.0, "currentSpendPerHr": 0.0}\n',
  "test_r91_budget_py_run_as_a_script_reads_the_balance_over_graphql_and_the_pods_over_rest_v2")
m("error-text-kept", "an HTTP error's text is returned (it can repeat the request's env)", "host.py",
  '        return exc.code, Failure(error={"fields": error_field_names(exc)})\n',
  '        return exc.code, Failure(error=exc.read().decode("utf-8", "replace")[:500])\n', API)
m("error-any-field-name", "every key of an error body is returned, not only the v2 error fields' names", "host.py",
  '    return [name for name in ERROR_FIELDS if isinstance(body, dict) and name in body]\n',
  '    return [name for name in body] if isinstance(body, dict) else []\n', API)
m("error-field-values", "the v2 error fields' values are returned beside their names", "host.py",
  '    return [name for name in ERROR_FIELDS if isinstance(body, dict) and name in body]\n',
  '    return [f"{name}={body[name]}" for name in ERROR_FIELDS if isinstance(body, dict) and name in body]\n', API)
m("no-reply-text-kept", "a call without a reply returns the exception's text", "host.py",
  '        return 0, Failure(error=type(exc).__name__)\n', '        return 0, Failure(error=str(exc))\n', API)
# ----- point 2: the record mapping ----------------------------------------------------------------------------------
m("record-status-v1-key", "the record's desiredStatus is read from v1's key", "host.py",
  '"desiredStatus": pod.get("status"),\n', '"desiredStatus": pod.get("desiredStatus"),\n', REC)
m("record-cost-v1-key", "the record's costPerHr is read from v1's key", "host.py",
  '            "costPerHr": pod.get("cost"), "machineId": None,', '            "costPerHr": pod.get("costPerHr"), "machineId": None,', REC)
m("record-machine-id-from-datacenter", "machineId is filled from dataCenterId (not a host identity)", "host.py",
  '"machineId": None, "lastStartedAt"', '"machineId": pod.get("dataCenterId"), "lastStartedAt"', REC)
m("record-started-from-created", "lastStartedAt is read from createdAt", "host.py",
  '"lastStartedAt": pod.get("startedAt"),', '"lastStartedAt": pod.get("createdAt"),', REC)
m("record-volume-from-disk", "volumeInGb is the container disk", "host.py",
  '"volumeInGb": persistent.get("size") if isinstance(persistent, dict) else None,',
  '"volumeInGb": pod.get("disk"),', REC)
m("record-disk-from-volume", "containerDiskInGb is the persistent volume's size", "host.py",
  '            "containerDiskInGb": pod.get("disk")}\n',
  '            "containerDiskInGb": persistent.get("size") if isinstance(persistent, dict) else None}\n', REC)
m("record-keeps-env", "the record keeps the pod's env", "host.py",
  '            "containerDiskInGb": pod.get("disk")}\n',
  '            "containerDiskInGb": pod.get("disk"), "env": pod.get("env")}\n', REC)
m("record-whole-pod", "the record is the whole v2 pod object under the kit's keys", "host.py",
  '    return {"id": pod.get("id"), "name": pod.get("name"), "desiredStatus": pod.get("status"),\n',
  '    return {**pod, "id": pod.get("id"), "name": pod.get("name"), "desiredStatus": pod.get("status"),\n', ENV)
m("record-port-key", "portMappings is keyed by 22/tcp, not by 22", "host.py",
  '"portMappings": {"22": port} if port else None,', '"portMappings": {"22/tcp": port} if port else None,', SSH)
m("ssh-any-private-port", "the first runtime port is taken, whatever its private port", "host.py",
  'is_port(item.get("private")) and item["private"] == 22\n', 'is_port(item.get("private"))\n', SSH)
m("ssh-any-type", "port 22 of any type (udp) is taken", "host.py",
  '                and isinstance(item.get("type"), str) and item["type"].lower() == "tcp"\n',
  '                and isinstance(item.get("type"), str)\n', SSH)
m("ssh-no-public-port-check", "a runtime port without a public port is taken", "host.py",
  'and item["ip"].strip() and is_port(item.get("public"))):\n', 'and item["ip"].strip()):\n', SSH)
m("ssh-private-port-as-public", "the private port (22) is given as the public port", "host.py",
  '            return item["ip"].strip(), item["public"]\n', '            return item["ip"].strip(), item["private"]\n', SSH)
m("ssh-direct-when-not-running", "ssh.direct is taken on a pod that is not RUNNING (a stopped pod's stale address)", "host.py",
  '    if (pod.get("status") == "RUNNING" and isinstance(direct, dict) and isinstance(direct.get("host"), str)\n',
  '    if (isinstance(direct, dict) and isinstance(direct.get("host"), str)\n', SSH)
m("ssh-no-direct-fallback", "ssh.direct is never read", "host.py",
  '        return direct["host"].strip(), direct["port"]\n', '        return None, None\n', SSH)
m("ssh-port-range-unchecked", "a public port above 65535 is taken", "host.py",
  'not isinstance(value, bool) and 0 < value < 65536\n', 'not isinstance(value, bool) and 0 < value\n', SSH)
m("ssh-boolean-port", "a boolean is taken as a port", "host.py",
  '    return isinstance(value, int) and not isinstance(value, bool) and 0 < value < 65536\n',
  '    return isinstance(value, int) and 0 < value < 65536\n', SSH)
# ----- point 3: create ----------------------------------------------------------------------------------------------
m("create-v1-image-key", "the create body names the image with v1's key", "host.py",
  '    return {"name": name, "image": IMAGE,', '    return {"name": name, "imageName": IMAGE,', BODY)
m("create-v1-gpu-keys", "the create body names the GPU with v1's keys", "host.py",
  '"gpu": {"id": GPU, "count": 1}, "cloud": "SECURE",', '"gpuTypeIds": [GPU], "gpuCount": 1, "cloud": "SECURE",', BODY)
m("create-two-gpus", "the create body asks for two GPUs", "host.py",
  '"gpu": {"id": GPU, "count": 1},', '"gpu": {"id": GPU, "count": 2},', BODY)
m("create-community-cloud", "the create body asks for the community cloud", "host.py",
  '"cloud": "SECURE",\n            "disk"', '"cloud": "COMMUNITY",\n            "disk"', BODY)
m("create-no-cloud", "the create body leaves the cloud to the API's default", "host.py",
  '"gpu": {"id": GPU, "count": 1}, "cloud": "SECURE",\n', '"gpu": {"id": GPU, "count": 1},\n', BODY)
m("create-disk-from-volume", "the container disk is the plan's volume size", "host.py",
  '            "disk": sizes["container_disk_gb"],\n', '            "disk": sizes["volume_gb"],\n', BODY)
m("create-no-volume", "the create body has no persistent volume (v2: no storage at all)", "host.py",
  '            "mounts": {"persistent": {"size": sizes["volume_gb"], "path": "/workspace"}},\n', '', BODY)
m("create-v1-volume-keys", "the volume is sent with v1's keys", "host.py",
  '            "mounts": {"persistent": {"size": sizes["volume_gb"], "path": "/workspace"}},\n',
  '            "volumeInGb": sizes["volume_gb"], "volumeMountPath": "/workspace",\n', BODY)
m("create-volume-other-path", "the volume is mounted somewhere else than /workspace", "host.py",
  '"mounts": {"persistent": {"size": sizes["volume_gb"], "path": "/workspace"}},',
  '"mounts": {"persistent": {"size": sizes["volume_gb"], "path": "/volume"}},', BODY)
m("create-no-ssh-port", "the create body exposes no port (v2 has no default ports)", "host.py",
  '            "ports": ["22/tcp"], "env": env, "cmd": start_cmd}\n', '            "ports": [], "env": env, "cmd": start_cmd}\n', BODY)
m("create-cmd-joined-as-args", "the start command is joined into one args string (bash -c loses its script)", "host.py",
  '"env": env, "cmd": start_cmd}\n', '"env": env, "args": " ".join(start_cmd)}\n', BODY)
m("create-v1-start-key", "the start command is sent with v1's key", "host.py",
  '"env": env, "cmd": start_cmd}\n', '"env": env, "dockerStartCmd": start_cmd}\n', BODY)
m("create-interruptible-key", "the create body keeps v1's interruptible key (not in v2's schema)", "host.py",
  '            "ports": ["22/tcp"], "env": env, "cmd": start_cmd}\n',
  '            "ports": ["22/tcp"], "env": env, "cmd": start_cmd, "interruptible": False}\n', BODY)
m("create-no-env", "the create body sends no env (no stop timer, no key)", "host.py",
  '            "ports": ["22/tcp"], "env": env, "cmd": start_cmd}\n', '            "ports": ["22/tcp"], "env": {}, "cmd": start_cmd}\n', BODY)
m("intent-keeps-env", "create-intent.json records the request with its env", "host.py",
  '"request_without_env": {k: v for k, v in request.items() if k != "env"},', '"request_without_env": dict(request),', BODY)
m("create-result-raw-reply", "create-result.json holds the reply as it came (with env)", "host.py",
  '                                        "pod": created if status in (200, 201) else\n',
  '                                        "pod": pod if status in (200, 201) else\n', ENV)
m("create-result-raw-unexpected", "a reply that is not a created pod (202) is saved as it came", "host.py",
  '(pod if isinstance(pod, Failure) else Failure(error="not a created pod"))})\n', 'pod})\n', ENV)
m("create-202-is-created", "a 202 reply (a queued pod) is taken as a created pod", "host.py",
  '    if status not in (200, 201) or not isinstance(pod, dict) or not created["id"]:\n',
  '    if status not in (200, 201, 202) or not isinstance(pod, dict) or not created["id"]:\n', ENV)
m("pod-json-raw-reply", "pod.json holds the reply as it came (with env)", "host.py",
  '    record = {**created, "host": host,', '    record = {**pod, **created, "host": host,', ENV)
# ----- point 7: the price guard -----------------------------------------------------------------------------------
m("price-from-reply-v1-key", "the price guard reads v1's costPerHr from the reply, not the record's (v2's cost)", "host.py",
  '    price = created["costPerHr"]\n', '    price = pod.get("costPerHr", created["costPerHr"])\n', V1PRICE)
m("price-guard-off", "a pod without an allowed price is kept running", "host.py",
  '    if not price_allowed(price):        # [D20]', '    if False and not price_allowed(price):        # [D20]', PRICE)
# ----- point 4: read and stop ---------------------------------------------------------------------------------------
m("get-status-unchecked", "a pod read that is not 200 is saved as a record", "host.py",
  '    if status != 200 or not isinstance(pod, dict) or isinstance(pod, Failure):\n', '    if False:\n', NOT2)
m("get-non-object-ok", "a 200 read that is not a pod object is saved as a record", "host.py",
  '    if status != 200 or not isinstance(pod, dict) or isinstance(pod, Failure):\n', '    if status != 200:\n', NOTPOD)
m("get-raw-reply", "pod-latest.json holds the reply as it came (with env)", "host.py",
  '    latest = {**record_of(pod), "utc": now()}\n', '    latest = {**pod, **record_of(pod), "utc": now()}\n', SSH)
m("stop-v1-path", "stop is v1's POST /pods/ID/stop", "host.py",
  '        status, _ = api("POST", f"/pods/{pod_id}/action", dict(STOP_ACTION))\n',
  '        status, _ = api("POST", f"/pods/{pod_id}/stop")\n', STOP)
m("stop-no-body", "the stop action is sent without a body", "host.py",
  '        status, _ = api("POST", f"/pods/{pod_id}/action", dict(STOP_ACTION))\n',
  '        status, _ = api("POST", f"/pods/{pod_id}/action")\n', STOP)
m("stop-terminates", "the action sent is terminate (a delete)", "host.py",
  'STOP_ACTION = {"action": "stop"} ', 'STOP_ACTION = {"action": "terminate"} ', STOP)
m("stop-restarts", "the action sent is restart", "host.py",
  'STOP_ACTION = {"action": "stop"} ', 'STOP_ACTION = {"action": "restart"} ', STOP)
m("stop-confirms-not-running", "any status but RUNNING confirms a stop (PROVISIONING, STARTING, ERROR, unknown)", "host.py",
  '"desiredStatus": seen, "confirmed": seen == "EXITED"}\n', '"desiredStatus": seen, "confirmed": seen != "RUNNING"}\n', STOP)
m("stop-confirms-terminated", "TERMINATED confirms a stop", "host.py",
  '"desiredStatus": seen, "confirmed": seen == "EXITED"}\n',
  '"desiredStatus": seen, "confirmed": seen in ("EXITED", "TERMINATED")}\n', STOP)
m("stop-confirms-by-action-reply", "an accepted stop action confirms the stop without the read", "host.py",
  '"desiredStatus": seen, "confirmed": seen == "EXITED"}\n',
  '"desiredStatus": seen, "confirmed": seen == "EXITED" or status == 200}\n', STOP)
m("stop-read-v1-status-key", "the confirmation reads v1's desiredStatus from the reply", "host.py",
  '        seen = record_of(pod)["desiredStatus"] if code == 200 and isinstance(pod, dict) else seen\n',
  '        seen = pod.get("desiredStatus") if code == 200 and isinstance(pod, dict) else seen\n', STOP)
m("stop-one-try", "a refused stop action is not retried", "host.py",
  '        SLEEP(min(60, 5 * 2 ** attempt))\n', '        break\n', RETRY)
m("stop-409-is-accepted", "a 409 to the stop action ends the retries as if accepted", "host.py",
  '        if status in (200, 201, 204):\n            break\n        SLEEP(min(60, 5 * 2 ** attempt))\n',
  '        if status in (200, 201, 204, 409):\n            break\n        SLEEP(min(60, 5 * 2 ** attempt))\n', RETRY)
# ----- point 5: the listing ---------------------------------------------------------------------------------------
m("list-first-page-only", "the listing stops after the first page", "host.py",
  '        if not page["hasNextPage"]:\n            return 200, records\n', '        if True:\n            return 200, records\n', PAGES)
m("list-cursor-not-sent", "the next page is asked for without the cursor", "host.py",
  '("" if cursor is None else "&cursor=" + urllib.parse.quote(cursor, safe=""))\n', '""\n', PAGES)
m("list-cursor-not-quoted", "the cursor is put in the URL without quoting", "host.py",
  '"&cursor=" + urllib.parse.quote(cursor, safe=""))\n', '"&cursor=" + cursor)\n', PAGES)
m("list-no-cluster-pods", "the listing leaves cluster member pods out (v2's default)", "host.py",
  '        query = "?includeClusterPods=true" + ("" if cursor is None else "&cursor="',
  '        query = "?limit=1000" + ("" if cursor is None else "&cursor="', PAGES)
m("list-short-on-failed-page", "a page that fails gives the pods read so far", "host.py",
  '                or not isinstance(page, dict) or not isinstance(page.get("hasNextPage"), bool)):\n            return status, None\n',
  '                or not isinstance(page, dict) or not isinstance(page.get("hasNextPage"), bool)):\n            return 200, records\n', FAULT)
m("list-status-unchecked", "a page whose status is not 200 is read as a page", "host.py",
  '        if (status != 200 or not isinstance(pods, list) or', '        if (not isinstance(pods, list) or', FAULT)
m("list-missing-pagination-is-last-page", "a page without a pagination block is taken as the last page", "host.py",
  '        page = body.get("pagination") if isinstance(body, dict) else None\n',
  '        page = body.get("pagination", {"hasNextPage": False}) if isinstance(body, dict) else None\n', FAULT)
m("list-has-next-not-boolean-is-last-page", "a hasNextPage that is not a boolean is taken as false", "host.py",
  'or not isinstance(page, dict) or not isinstance(page.get("hasNextPage"), bool)):\n', 'or not isinstance(page, dict)):\n', FAULT)
m("list-non-object-item-kept", "an item that is not an object is listed as an empty record", "host.py",
  'or not all(isinstance(p, dict) for p in pods)\n', '\n', FAULT)
m("list-no-cursor-is-last-page", "a next page without a cursor ends the listing with the pods read so far", "host.py",
  '        if not isinstance(cursor, str) or not cursor or cursor in used:\n            return status, None\n',
  '        if not isinstance(cursor, str) or not cursor or cursor in used:\n            return 200, records\n', FAULT)
m("list-page-limit-gives-list", "at the page limit the pods read so far are given", "host.py",
  '        used.add(cursor)\n    return 200, None\n', '        used.add(cursor)\n    return 200, records\n', LIMIT)
m("list-bare-list-accepted", "a bare list (v1's form) is taken as the whole listing", "host.py",
  '        status, body = api("GET", "/pods" + query)  ',
  '        status, body = api("GET", "/pods" + query)\n        if isinstance(body, list):\n            return 200, [record_of(p) for p in body]\n        #', FAULT)
m("list-refusal-is-empty-list", "a listing that failed gives no pods instead of a refusal", "host.py",
  '    if records is None:\n        raise SystemExit(f"cannot list pods ({status})")\n    return records\n',
  '    return records or []\n', NOT2)
m("named-pods-raw-first-page", "the orphan check reads the first page's reply itself", "host.py",
  '    return [p for p in list_pods() if p.get("name") == name_of(host)]\n',
  '    return [record_of(p) for p in (api("GET", "/pods")[1] or {}).get("pods", []) if p.get("name") == name_of(host)]\n', PAGES)
# ----- point 6: the budget and account.py ---------------------------------------------------------------------------
m("budget-running-only", "the budget counts a pod only when its status is RUNNING (a starting pod is left out)", "budget.py",
  '    return not (isinstance(status, str) and status in NOT_RUNNING)\n', '    return status == "RUNNING"\n', BUDGET)
m("budget-error-not-counted", "a pod in ERROR is left out of the committed spend", "budget.py",
  'NOT_RUNNING = ("EXITED", "TERMINATED") ', 'NOT_RUNNING = ("EXITED", "TERMINATED", "ERROR") ', BUDGET)
m("budget-provisioning-not-counted", "a pod that is PROVISIONING is left out of the committed spend", "budget.py",
  'NOT_RUNNING = ("EXITED", "TERMINATED") ', 'NOT_RUNNING = ("EXITED", "TERMINATED", "PROVISIONING") ', BUDGET)
m("budget-starting-not-counted", "a pod that is STARTING is left out of the committed spend", "budget.py",
  'NOT_RUNNING = ("EXITED", "TERMINATED") ', 'NOT_RUNNING = ("EXITED", "TERMINATED", "STARTING") ', BUDGET)
m("budget-terminated-counted", "a deleted pod (TERMINATED) is counted for ever", "budget.py",
  'NOT_RUNNING = ("EXITED", "TERMINATED") ', 'NOT_RUNNING = ("EXITED",) ', BUDGET)
m("budget-exited-counted", "a stopped pod (EXITED) is counted", "budget.py",
  'NOT_RUNNING = ("EXITED", "TERMINATED") ', 'NOT_RUNNING = ("TERMINATED",) ', BUDGET)
m("budget-missing-status-not-counted", "a pod without a status is left out of the committed spend", "budget.py",
  '    return not (isinstance(status, str) and status in NOT_RUNNING)\n',
  '    return isinstance(status, str) and status not in NOT_RUNNING\n', BUDGET)
m("budget-status-case-folded", "a status in another case (exited) is taken as EXITED", "budget.py",
  '    return not (isinstance(status, str) and status in NOT_RUNNING)\n',
  '    return not (isinstance(status, str) and status.upper() in NOT_RUNNING)\n', BUDGET)
m("budget-status-v2-key", "the budget reads v2's key status from the kit's record (always missing: every pod counts)", "budget.py",
  '        if not counts_as_running(p.get("desiredStatus")):\n', '        if not counts_as_running(p.get("status")):\n', BUDGET)
m("budget-failed-listing-is-no-pods", "a listing that failed is read as no pods", "budget.py",
  '    import host\n    return host.list_pods()\n', '    import host\n    return host.pods_listing()[1] or []\n', FAULT)
m("budget-balance-not-graphql", "the balance is asked of REST v2 (no such field)", "budget.py",
  'GRAPHQL = "https://api.runpod.io/graphql" ', 'GRAPHQL = "https://api.runpod.io/v2/account" ', BUDGET)
m("account-running-only", "account.py's running list holds RUNNING pods only (a starting pod is not shown)", "account.py",
  'running = [r for r in rows if budget.counts_as_running(r["status"])]\n',
  'running = [r for r in rows if r["status"] == "RUNNING"]\n', ACCOUNT)
m("account-status-v2-key", "account.py reads v2's key status from the kit's record", "account.py",
  '"status": p.get("desiredStatus"),', '"status": p.get("status"),', ACCOUNT)
m("account-first-page-only", "account.py lists the first page's reply itself", "account.py",
  's2, pods = host.pods_listing()\n',
  's2, pods = host.api("GET", "/pods")\npods = [host.record_of(p) for p in pods["pods"]] if s2 == 200 else None\n', ACCOUNT)

for entry in M:
    text = (kit / entry["file"]).read_text()
    assert text.count(entry["find"]) == 1, (entry["id"], text.count(entry["find"]))
    assert entry["find"] != entry["replace"], entry["id"]
assert len({e["id"] for e in M}) == len(M)
kept = [e for e in spec["mutants"] if not e["id"].startswith("R91-m-")]
spec["mutants"] = kept + M
note = (" R-91 (27 Nov 2026; the lead's ruling: RunPod REST v1's host name no longer resolves): the R91-m-* mutants for "
        "host.py's REST v2 transport, the one record mapping (record_of, ssh_address), create_body, the stop action and "
        "its confirmation, the paged listing, budget.py's count by status and account.py; the K3 host.py mutants' find "
        "texts did not change (none re-targeted). For RunPod's inventory scanner: rp-migrate: ignore file (the mutants' "
        "replace texts hold REST v1 forms on purpose; no kit code reads them).")
spec["note"] = spec["note"].split(" R-91 (27 Nov 2026")[0] + note
spec_path.write_text(json.dumps(spec, indent=1) + "\n")
print(len(kept), len(M), len(spec["mutants"]))
