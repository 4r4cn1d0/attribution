"""R-91 fix round 1: re-targets two R91-m-* mutants and adds the R91F1-m-* mutants to
tests/mutation_spec_gated_78b.json (idempotent: R91F1-m-* entries are replaced).

    python3 add_fix1_mutants.py KIT [OBSERVED.json]

OBSERVED.json (optional): {mutant id: the first failed test the runner reported}; it sets killed_by from a real run.
"""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1])
observed = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
spec_path = kit / "tests" / "mutation_spec_gated_78b.json"
spec = json.loads(spec_path.read_text())
T = "tests/test_gated_78b.py::"
PART = {"host": "R-91 fix round 1 (host.py: the verifier's RV-3 to RV-9)",
        "budget": "R-91 fix round 1 (budget.py: RV-1, a counted pod's price; RV-6)",
        "account": "R-91 fix round 1 (account.py: RV-2, a listing that is not complete is not 'no pods')"}
M = []

RV1 = "test_r91_f1_a_counted_pod_without_a_price_counts_at_the_ten_dollar_limit_never_at_zero"
RV2 = "test_r91_f1_account_never_shows_a_listing_that_is_not_complete_as_an_account_without_pods"
ACCOUNT = "test_r91_account_lists_the_pods_the_same_way_and_prints_the_same_summary_fields"
RV3 = "test_r91_record_of_gives_the_kits_record_keys_each_from_its_v2_field"
RV4 = "test_r91_f1_a_created_reply_without_an_id_is_not_a_created_pod"
RV5_STOP = "test_r91_f1_a_pod_read_under_a_status_that_is_not_200_confirms_no_stop"
RV5_KEEP = "test_r91_f1_a_failed_read_after_a_good_one_keeps_the_status_that_was_read"
NOTPOD = "test_r91_a_read_that_is_not_a_pod_object_refuses"
STOP = "test_r91_stop_sends_the_stop_action_and_only_the_status_exited_confirms"
BUDGET = "test_r91_the_budget_counts_every_pod_whose_status_is_not_exited_or_terminated"
RV6_ID = "test_r91_f1_the_budget_counts_a_listed_pod_without_an_id_at_the_fallback_cap"
BODY = "test_r91_the_create_body_is_the_specifications_create_pod_request_with_todays_values"
RV8 = "test_r91_f1_a_reply_cut_short_is_no_reply_so_the_stops_tries_go_on_and_a_create_looks_for_its_pod"
PAGES = "test_r91_the_listing_follows_the_pagination_to_the_last_page"


def m(mid, finding, describes, file, find, replace, killed_by):
    full = "R91F1-m-" + mid
    M.append({"id": full, "part": PART[file.split(".")[0]], "describes": f"{finding}: {describes}", "file": file,
              "find": find, "replace": replace, "killed_by": T + observed.get(full, killed_by)})


# ----- RV-1: a counted pod's price (budget.py) ------------------------------------------------------------------------
PRICE_IF = "        if isinstance(price, (int, float)) and not isinstance(price, bool) and math.isfinite(price) and price > 0:\n"
m("rv1-no-price-counts-zero", "RV-1", "a counted pod without a price counts at $0 (the rule before the fix)", "budget.py",
  "    return MAX_PRICE\n", "    return 0.0\n", RV1)
m("rv1-zero-is-a-price", "RV-1", "a cost of 0 is taken as the price", "budget.py",
  PRICE_IF, PRICE_IF.replace("price > 0:", "price >= 0:"), RV1)
m("rv1-negative-is-a-price", "RV-1", "a negative cost is taken as the price (it lowers the committed spend)", "budget.py",
  PRICE_IF, PRICE_IF.replace(" and price > 0:", ":"), RV1)
m("rv1-boolean-is-a-price", "RV-1", "true is taken as a price of $1/h", "budget.py",
  PRICE_IF, PRICE_IF.replace(" and not isinstance(price, bool)", ""), RV1)
m("rv1-non-finite-is-a-price", "RV-1", "an infinite or too large cost is taken as the price", "budget.py",
  PRICE_IF, PRICE_IF.replace(" and math.isfinite(price)", ""), RV1)
m("rv1-too-large-counts-zero", "RV-1", "an integer too large for a float counts at $0", "budget.py",
  "    except OverflowError:                   # an integer too large for a float is not a price either\n        pass\n",
  "    except OverflowError:                   # an integer too large for a float is not a price either\n        return 0.0\n", RV1)
m("rv1-no-price-at-the-planning-price", "RV-1", "a pod without a price counts at the planning price ($1.85/h), not the limit",
  "budget.py", "MAX_PRICE = rules.MAX_PRICE_USD ", "MAX_PRICE = rules.PLANNING_PRICE_USD ", RV1)
m("rv1-committed-from-the-raw-price", "RV-1", "the row shows the counted price but the money uses the reply's price or 0",
  "budget.py", '                        "committed_usd": round(hours * price, 2)})\n',
  '                        "committed_usd": round(hours * (p.get("costPerHr") or 0.0), 2)})\n', RV1)
m("rv1-row-shows-the-raw-price", "RV-1", "the row's costPerHr is the reply's value, not the price that was counted",
  "budget.py", '"costPerHr": price, "hours_left_upper"', '"costPerHr": p.get("costPerHr"), "hours_left_upper"', RV1)
# ----- RV-2: account.py and a listing that is not complete --------------------------------------------------------------
m("rv2-incomplete-keeps-200", "RV-2", "a listing that is not complete under status 200 is saved with pods_status 200",
  "account.py", 'pods_status = s2 if listed or s2 != 200 else "incomplete"\n', "pods_status = s2\n", RV2)
m("rv2-not-listed-is-no-rows", "RV-2", "a listing that gave no records is saved as an empty list of pods", "account.py",
  "for p in pods] if listed else None\n", "for p in (pods if listed else [])]\n", ACCOUNT)
m("rv2-printed-pods-zero", "RV-2", "the summary prints 0 pods for a listing that gave no records", "account.py",
  '"pods": len(rows) if listed else None,\n', '"pods": len(rows or []),\n', ACCOUNT)
m("rv2-printed-running-empty", "RV-2", "the summary prints an empty running list for a listing that gave no records",
  "account.py", "for r in running] if listed else None}, indent=1))\n", "for r in running or []]}, indent=1))\n", ACCOUNT)
m("rv2-exit-zero", "RV-2", "account.py exits 0 although the pods are not known", "account.py",
  "if not listed:\n    raise SystemExit(", "if False:\n    raise SystemExit(", ACCOUNT)
# ----- RV-8: a reply cut short -----------------------------------------------------------------------------------------
m("rv8-cut-reply-not-caught", "RV-8", "api() lets a reply cut short (IncompleteRead) through as a traceback", "host.py",
  "    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:\n",
  "    except (urllib.error.URLError, OSError, ValueError) as exc:\n", RV8)
m("rv8-cut-error-body-not-caught", "RV-8", "an HTTP error whose body is cut short is a traceback", "host.py",
  "    except (OSError, ValueError, AttributeError, http.client.HTTPException):",
  "    except (OSError, ValueError, AttributeError):", RV8)
# ----- RV-9: the listing's page size -----------------------------------------------------------------------------------
QUERY_1 = '        query = f"?includeClusterPods=true&limit={LIST_PAGE_SIZE}" + \\\n'
QUERY_2 = '            ("" if cursor is None else "&cursor=" + urllib.parse.quote(cursor, safe=""))\n'
m("rv9-no-limit", "RV-9", "the listing sends no limit (v2's default page of 1000)", "host.py",
  QUERY_1, '        query = "?includeClusterPods=true" + \\\n', PAGES)
m("rv9-limit-first-page-only", "RV-9", "limit is sent on the first page only (a cursor needs the same parameters)", "host.py",
  QUERY_1 + QUERY_2, '        query = "?includeClusterPods=true" + \\\n'
  '            (f"&limit={LIST_PAGE_SIZE}" if cursor is None else "&cursor=" + urllib.parse.quote(cursor, safe=""))\n', PAGES)
m("rv9-page-size-default", "RV-9", "the page size is v2's default of 1000", "host.py",
  "LIST_PAGE_SIZE = 100 ", "LIST_PAGE_SIZE = 1000 ", PAGES)
# ----- RV-3 to RV-7: the verifier's nine surviving mutants (V01, V03-V06, V11, V13, V17, V18) and two beside them ------
m("rv3-record-status-falls-back-to-v1-key", "RV-3 (V01)", "a pod without status takes v1's desiredStatus", "host.py",
  '"desiredStatus": pod.get("status"),\n', '"desiredStatus": pod.get("status") or pod.get("desiredStatus"),\n', RV3)
STOP_READ = 'seen = record_of(pod)["desiredStatus"] if code == 200 and isinstance(pod, dict) else seen\n'
m("rv5-stop-read-any-2xx", "RV-5 (V03)", "the stop confirmation reads a pod under any 2xx status", "host.py",
  STOP_READ, STOP_READ.replace("code == 200", "200 <= code < 300"), RV5_STOP)
m("rv5-stop-read-status-unchecked", "RV-5 (V04)", "the stop confirmation reads any object, whatever the status code",
  "host.py", STOP_READ, STOP_READ.replace("code == 200 and ", ""), RV5_STOP)
CONFIRMED = '"desiredStatus": seen, "confirmed": seen == "EXITED"}\n'
m("rv6-stop-confirms-case-folded", "RV-6 (V05)", "a status that is EXITED only after case folding confirms the stop",
  "host.py", CONFIRMED, CONFIRMED.replace('seen == "EXITED"', 'str(seen).upper() == "EXITED"'), STOP)
m("rv6-stop-confirms-stripped", "RV-6", "a status with spaces around EXITED confirms the stop", "host.py",
  CONFIRMED, CONFIRMED.replace('seen == "EXITED"', 'str(seen).strip() == "EXITED"'), STOP)
m("rv4-create-reply-without-id-is-created", "RV-4 (V06)", "a 201 reply whose object has no id is a created pod", "host.py",
  'if status not in (200, 201) or not isinstance(pod, dict) or not created["id"]:\n',
  "if status not in (200, 201) or not isinstance(pod, dict):\n", RV4)
m("rv5-get-any-2xx", "RV-5 (V11)", "host.py get accepts a pod under any 2xx status", "host.py",
  "    if status != 200 or not isinstance(pod, dict) or isinstance(pod, Failure):\n",
  "    if not 200 <= status < 300 or not isinstance(pod, dict) or isinstance(pod, Failure):\n", NOTPOD)
m("rv7-intent-saves-the-public-key", "RV-7 (V13)", "create-intent.json holds the request's PUBLIC_KEY", "host.py",
  '"request_without_env": {k: v for k, v in request.items() if k != "env"},',
  '"request_without_env": {k: v for k, v in request.items() if k != "env"}, "public_key": env["PUBLIC_KEY"],', BODY)
m("rv7-intent-saves-a-settings-env-value", "RV-7", "create-intent.json holds one value of the stop timer's env", "host.py",
  '"env_names": sorted(env)})\n', '"env_names": sorted(env), "cap_minutes": env["POD_TIMER_CAP_MINUTES"]})\n', BODY)
STATUS_RULE = "    return not (isinstance(status, str) and status in NOT_RUNNING)\n"
m("rv6-budget-status-stripped", "RV-6 (V17)", "a status with spaces around EXITED is not counted", "budget.py",
  STATUS_RULE, STATUS_RULE.replace("status in NOT_RUNNING", "status.strip() in NOT_RUNNING"), BUDGET)
m("rv6-budget-skips-a-pod-without-id", "RV-6 (V18)", "a listed pod without an id is left out of the committed spend",
  "budget.py", '        if not counts_as_running(p.get("desiredStatus")):\n',
  '        if not counts_as_running(p.get("desiredStatus")) or not p.get("id"):\n', RV6_ID)

# ----- the two R91-m-* mutants whose find text the fixes changed: the same mutation on the new line ---------------------
RETARGET = {
    "R91-m-list-no-cluster-pods": (QUERY_1, '        query = f"?limit={LIST_PAGE_SIZE}" + \\\n'),
    "R91-m-account-running-only": ('running = [r for r in rows if budget.counts_as_running(r["status"])] if listed else None\n',
                                   'running = [r for r in rows if r["status"] == "RUNNING"] if listed else None\n'),
}
kept = [e for e in spec["mutants"] if not e["id"].startswith("R91F1-m-")]
for entry in kept:
    if entry["id"] in RETARGET:
        entry["find"], entry["replace"] = RETARGET[entry["id"]]
assert {e["id"] for e in kept} >= set(RETARGET)
for entry in kept + M:
    text = (kit / entry["file"]).read_text()
    assert text.count(entry["find"]) == 1, (entry["id"], text.count(entry["find"]))
    assert entry["find"] != entry["replace"], entry["id"]
assert len({e["id"] for e in kept + M}) == len(kept + M)
spec["mutants"] = kept + M
note = (" R-91 fix round 1 (27 Nov 2026; the verifier's RV-1 to RV-9): the R91F1-m-* mutants for budget.py's "
        "counted_price (a counted pod without a price counts at MAX_PRICE), account.py (a listing that is not complete "
        "is null and a non-zero exit, never 'no pods'), host.py's IncompleteRead handling and the listing's limit, and "
        "the verifier's nine surviving mutants (V01, V03, V04, V05, V06, V11, V13, V17, V18). Re-targeted with the same "
        "mutation, because the fixes changed the line: R91-m-list-no-cluster-pods (the query now holds limit) and "
        "R91-m-account-running-only (the line now ends 'if listed else None').")
spec["note"] = spec["note"].split(" R-91 fix round 1 (27 Nov 2026")[0] + note
spec_path.write_text(json.dumps(spec, indent=1) + "\n")
print(len(kept), len(M), len(spec["mutants"]))
