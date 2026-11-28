"""R-91 fix round 4 (R-93): adds the R93-m-* mutants to tests/mutation_spec_gated_78b.json and
tests/mutation_spec_rules_78b.json (idempotent: R93-m-* entries are replaced). No earlier entry changes but the
killed_by of entries named in OBSERVED.json (VT-11: the five kills recorded under a case that misleads).

    python3 add_fix4_mutants.py KIT F4 [OBSERVED.json]

OBSERVED.json (optional): {mutant id: the first failed test the runner reported}; it sets killed_by from a real run.
"""
import json, pathlib, sys

kit, f4 = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
observed = json.loads(pathlib.Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else {}
T = "tests/test_gated_78b.py::"
PART = {"host.py": "R-91 fix round 4, R-93 (host.py: VM-4, a stop that is not confirmed; VM-5, orphans.jsonl line by "
                   "line; VT-1, a page without pods; VT-2, the recorded caps' writers; VT-3, the later looks; VT-4, the "
                   "archive; VT-5, a second create; VR-4, runtime.ports in every status)",
        "budget.py": "R-91 fix round 4, R-93 (budget.py: VM-8, one pod id in two kit folders; VR-9, the lock; VT-6, an "
                     "intent's cap above 15 h; VT-7, the check's price; VT-9, this kit's own folder; VT-10, the count "
                     "goes on after a stopped pod)",
        "account.py": "R-91 fix round 4, R-93 (account.py: VT-8, running is the budget's rule; VR-9, the query's fields)"}
M = []
A = "test_r91_f4_a_price_guard_stop_that_is_not_confirmed_says_so_is_recorded_and_the_pod_stays_counted"
B = "test_r91_f4_an_orphan_stop_that_v2_accepts_but_never_confirms_is_not_counted_as_confirmed"
FLUSH = "test_r91_f4_each_orphans_line_is_on_disk_before_the_next_pods_stop_starts"
TWO = "test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap"
LOCK = "test_r91_f4_the_budget_lock_is_exclusive_and_is_released"
LOOK = "test_r91_f4_a_pod_that_shows_only_at_a_later_look_after_a_failed_create_is_stopped"
ARCHIVE = "test_r91_f4_an_earlier_attempts_records_are_renamed_only_after_a_listing_without_the_pod"
SECOND = "test_r91_f4_a_host_that_has_a_pod_record_is_refused_before_any_call"
EXTEND = "test_r91_f4_an_extension_written_by_extend_cap_is_the_cap_the_budget_counts"
CREATED = "test_r91_f4_a_created_pods_record_holds_the_stop_timers_cap_and_the_budget_counts_to_it"
INTENT = "test_r91_f4_a_create_intent_counts_until_its_cap_also_above_fifteen_hours"
PRICE = "test_r91_f4_the_check_counts_the_new_pod_at_the_price_it_is_given"
ACCOUNT = "test_r91_f4_accounts_running_list_is_the_budgets_rule_for_every_status"
QUERY = "test_r91_account_lists_the_pods_the_same_way_and_prints_the_same_summary_fields"
OWN = "test_r91_f4_a_kit_folder_whose_name_matches_no_pattern_still_reads_its_own_hosts"
LISTING = "test_r91_a_listing_that_is_not_complete_refuses_and_never_gives_a_shorter_list"
COUNT = "test_r91_the_budget_counts_every_pod_whose_status_is_not_exited_or_terminated"
SSH = "test_r91_the_ssh_address_is_port_22_over_tcp_from_the_v2_ports_and_connection_refuses_without_one"


def m(mid, finding, describes, file, find, replace, killed_by):
    full = "R93-m-" + mid
    M.append({"id": full, "part": PART[file], "describes": f"{finding}: {describes}", "file": file,
              "find": find, "replace": replace, "killed_by": T + observed.get(full, killed_by)})


# ----- VM-4 (the money verifier's VH1, VH2, VH30; the tests verifier's a03 and a26 are VH1 and VH2) ----------------------
m("vm4-price-guard-exit-always-says-stop-confirmed", "VM-4 (VH1)",
  "the price guard's exit text says 'stop confirmed: True' whatever the stop gave", "host.py",
  "                         f\"stop confirmed: {result['confirmed']}\")\n", "                         \"stop confirmed: True\")\n", A)
SAVE = '        save(root / "price-guard-stop.json", {"utc": now(), "costPerHr": price, "stop": result})\n'
m("vm4-price-guard-stop-recorded-only-when-confirmed", "VM-4 (VH2)",
  "price-guard-stop.json is written only when the guard's stop was confirmed", "host.py",
  SAVE, '        if result["confirmed"]:\n    ' + SAVE, A)
SUM = '    confirmed = sum(1 for stop in stops if stop.get("confirmed") is True)\n'
m("vm4-an-accepted-stop-action-counts-as-confirmed", "VM-4 (VH30)",
  "an orphan exit counts a stop as confirmed when its action was accepted (200), not only when EXITED was read",
  "host.py", SUM, SUM.replace(" is True)", ' is True or stop.get("status") == 200)'), B)
# ----- VM-5 -------------------------------------------------------------------------------------------------------------------
m("vm5-orphans-jsonl-not-flushed-after-each-line", "VM-5",
  "orphans.jsonl is written when the last stop ends, not after each pod's stop (the flush is dropped)", "host.py",
  "            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop\n",
  "", FLUSH)
# ----- VM-8 (budget.py) ---------------------------------------------------------------------------------------------------------
LATER = "            if earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier):\n"
m("vm8-the-kit-folder-read-last-gives-the-cap", "VM-8",
  "a pod id recorded in two kit folders takes the cap of the folder that sorts last (the rule before R-93), not the "
  "later cap", "budget.py", LATER, "            if True:\n", TWO)
m("vm8-the-kit-folder-read-first-gives-the-cap", "VM-8",
  "a pod id recorded in two kit folders takes the cap of the folder that sorts first, not the later cap", "budget.py",
  LATER, "            if earlier is None:\n", TWO)
# ----- VR-9 (the regress verifier's VB02, VB03, VA01; the tests verifier's a15 is VB02) ------------------------------------------
FLOCK = "        fcntl.flock(handle, fcntl.LOCK_EX)\n"
m("vr9-budget-lock-is-shared-not-exclusive", "VR-9 (VB02)",
  "budget.lock() takes a shared lock: two launches can both hold it and both pass on the same free balance",
  "budget.py", FLOCK, FLOCK.replace("LOCK_EX", "LOCK_SH"), LOCK)
m("vr9-budget-lock-takes-no-lock", "VR-9 (VB03)", "budget.lock() opens the file and takes no lock", "budget.py",
  FLOCK, "        pass\n", LOCK)
m("vr9-account-query-drops-spend-limit", "VR-9 (VA01)", "account.py asks GraphQL for the balance without spendLimit",
  "account.py", "clientBalance currentSpendPerHr spendLimit", "clientBalance currentSpendPerHr", QUERY)
# ----- VR-4 (no change to ssh_address(): the lead's decision; the mutant is the change that was NOT made) -------------------------
ITEM = '        if (isinstance(item, dict) and is_port(item.get("private")) and item["private"] == 22\n'
m("vr4-runtime-ports-read-only-while-running", "VR-4",
  "runtime.ports[] is read only while the status is RUNNING (R-93 decided against this change: a stopped pod keeps "
  "its last address in the record, as the v1 records did)", "host.py",
  ITEM, ITEM.replace("if (isinstance(item, dict)", 'if (pod.get("status") == "RUNNING" and isinstance(item, dict)'), SSH)
# ----- VT-1 (b04) -------------------------------------------------------------------------------------------------------------------
PODS = '        pods = body.get("pods") if isinstance(body, dict) and not isinstance(body, Failure) else None\n'
m("vt1-a-page-without-pods-is-an-empty-page", "VT-1 (b04)",
  "a 200 page whose 'pods' is missing or null is read as a page without pods (an account without pods)", "host.py",
  PODS, PODS.replace('body.get("pods") if', '(body.get("pods") or []) if'), LISTING)
# ----- VT-2 (a21, a19) ----------------------------------------------------------------------------------------------------------------
m("vt2-pod-json-cap-is-the-create-time", "VT-2 (a21)",
  "pod.json's cap_stop_utc is the time of the create, not the stop timer's cap (the budget then reads a cap that has "
  "passed)", "host.py", '"created_utc": now(), "cap_stop_utc": settings["cap_stop_utc"]}',
  '"created_utc": now(), "cap_stop_utc": now()}', CREATED)
m("vt2-extend-cap-writes-the-new-stop-under-another-key", "VT-2 (a19)",
  "host.py extend-cap writes cap-override.json without stop_at_utc (the key budget.py reads): the budget counts the "
  "extended pod to its first cap only", "host.py",
  '"stop_at_utc": line["stop_at_utc"], "added_hours": round(added_h, 4),',
  '"stop_utc": line["stop_at_utc"], "added_hours": round(added_h, 4),', EXTEND)
# ----- VT-3 (a09) -------------------------------------------------------------------------------------------------------------------
FOUND = "            found = named_pods(host)\n            if found:\n"
m("vt3-create-finds-its-pod-at-the-first-look-only", "VT-3 (a09)",
  "a create whose reply failed lists the pods three times but takes a pod from the FIRST look only", "host.py",
  FOUND, FOUND.replace("named_pods(host)\n", "[p for p in named_pods(host) if _ == 0]\n"), LOOK)
# ----- VT-4 (a10, a11) ----------------------------------------------------------------------------------------------------------------
RECON = "    found = named_pods(host)\n    if found:                                    # review fixes 11 and 19"
m("vt4-earlier-attempt-archived-before-the-listing", "VT-4 (a10)",
  "reconcile archives the earlier attempt's records BEFORE the listing (a listing that fails then leaves no intent "
  "for the budget to count)", "host.py", RECON, "    archive_attempt(root)\n" + RECON, ARCHIVE)
m("vt4-earlier-attempt-never-archived", "VT-4 (a11)",
  "archive_attempt renames nothing (the next create writes over the earlier attempt's records)", "host.py",
  '    for name in ("create-intent.json", "create-result.json", "timer-settings.json"):\n', "    for name in ():\n", ARCHIVE)
# ----- VT-5 (x01) -------------------------------------------------------------------------------------------------------------------
REFUSE = ('    if (root / "pod.json").exists():\n'
          '        raise SystemExit("a pod was already created for this host; reconcile before creating another")\n')
m("vt5-a-second-create-is-not-refused", "VT-5 (x01)",
  "reconcile does not refuse a host that has pod.json already (its running pod is then stopped as an orphan)", "host.py",
  REFUSE, REFUSE.replace('if (root / "pod.json").exists():', "if False:"), SECOND)
# ----- VT-6 (a12), VT-7 (a14), VT-9 (b15), VT-10 (b01): budget.py ---------------------------------------------------------------------
HOURS = "            hours = hours if hours > 0 else 0.0\n"
m("vt6-intent-cap-above-fifteen-hours-counts-fifteen", "VT-6 (a12)",
  "a create intent whose cap is more than 15 h ahead counts for 15 h only", "budget.py",
  HOURS, "            hours = min(hours, CAP_FALLBACK_H) if hours > 0 else 0.0\n", INTENT)
m("vt7-check-ignores-its-price-argument", "VT-7 (a14)",
  "budget.py check HOURS PRICE counts the new pod at the planning price, whatever PRICE is", "budget.py",
  "        need = hours * price\n", "        need = hours * PLANNING_PRICE\n", PRICE)
m("vt9-this-kits-folder-only-by-the-glob", "VT-9 (b15)",
  "kit_folders() holds this kit's own folder only when its name matches KITS_GLOB", "budget.py",
  "    folders = {HERE.resolve()}\n", "    folders = set()\n", OWN)
SKIP = '        if not counts_as_running(p.get("desiredStatus")):\n            continue\n'
m("vt10-a-stopped-pod-ends-the-count", "VT-10 (b01)",
  "the first EXITED or TERMINATED pod of the listing ends the count (pods listed after it are left out)", "budget.py",
  SKIP, SKIP.replace("continue", "break"), COUNT)
# ----- VT-8 (b14): account.py ---------------------------------------------------------------------------------------------------------
RUNNING = 'running = [r for r in rows if budget.counts_as_running(r["status"])] if listed else None\n'
m("vt8-account-shows-a-deleted-pod-as-running", "VT-8 (b14)",
  "account.py's running list leaves out EXITED only (a TERMINATED pod is shown as running)", "account.py",
  RUNNING, RUNNING.replace('budget.counts_as_running(r["status"])', 'r["status"] != "EXITED"'), ACCOUNT)

spec_path = kit / "tests" / "mutation_spec_gated_78b.json"
spec = json.loads(spec_path.read_text())
kept = [e for e in spec["mutants"] if not e["id"].startswith("R93-m-")]
before = json.loads((f4 / "before/tests/mutation_spec_gated_78b.json").read_text())
changed = []
for entry, old in zip(kept, before["mutants"]):           # VT-11: killed_by of the earlier entries, from a real run
    if entry["id"] in observed:
        entry["killed_by"] = T + observed[entry["id"]]
    if entry != old:
        assert {k: v for k, v in entry.items() if k != "killed_by"} == {k: v for k, v in old.items() if k != "killed_by"}
        changed.append(entry["id"])
assert len(kept) == len(before["mutants"]) and [e["id"] for e in kept] == [e["id"] for e in before["mutants"]]
tests = (kit / "tests" / "test_gated_78b.py").read_text()
for entry in kept + M:
    text = (kit / entry["file"]).read_text()
    assert text.count(entry["find"]) == 1, (entry["id"], text.count(entry["find"]))
    assert entry["find"] != entry["replace"], entry["id"]
for entry in M + [e for e in kept if e["id"] in changed]:
    assert tests.count("\ndef " + entry["killed_by"].split("::")[1].split("[")[0] + "(") == 1, entry["killed_by"]
assert len({e["id"] for e in kept + M}) == len(kept + M)
spec["mutants"] = kept + M
note = (" R-91 fix round 4 (28 Nov 2026; the lead's ruling R-93 on the round-3 verifiers' VM-*, VT-* and VR-* findings): the "
        "R93-m-* mutants. The verifiers' survivors, with their own mutations: VH1, VH2, VH30 (vm4; the tests verifier's a03 "
        "and a26 are VH1 and VH2), VB02, VB03, VA01 (vr9; a15 is VB02), b04 (vt1), a21, a19 (vt2), a09 (vt3), a10, a11 "
        "(vt4), x01 (vt5), a12 (vt6), a14 (vt7), b14 (vt8), b15 (vt9), and b01 (vt10: killed before by one line of another "
        "rule's test). New rules of this round: orphans.jsonl is flushed after each line (vm5) and a pod id recorded in "
        "two kit folders keeps the later cap (vm8, two mutants). vr4 is the change R-93 decided AGAINST (runtime.ports "
        "read only while RUNNING). No earlier mutant was re-targeted: every earlier find text still occurs exactly once. "
        "VT-11: five earlier entries have a new killed_by from a run after the tests were re-arranged (the three "
        "R91F3-m-rw5-* mutants: the one-line check left the 30-case test, so the first failing test is the create case "
        "of that price; R91F3-m-rx1-cap-override-ignored and R91F3-m-rx3-cap-above-the-fallback-counts-fifteen-hours: "
        "the RX-3 block has its own test).")
spec["note"] = spec["note"].split(" R-91 fix round 4 (28 Nov 2026")[0] + note
spec_path.write_text(json.dumps(spec, indent=1) + "\n")
print("gated:", len(kept), "+", len(M), "=", len(spec["mutants"]), "; killed_by changed:", changed)

# ----- the rules spec: VR-10, VM-1 ---------------------------------------------------------------------------------------------------
rules_path = kit / "tests" / "mutation_spec_rules_78b.json"
rules = json.loads(rules_path.read_text())
rules_before = json.loads((f4 / "before/tests/mutation_spec_rules_78b.json").read_text())
rkept = [e for e in rules["mutants"] if not e["id"].startswith("R93-m-")]
assert rkept == rules_before["mutants"], "an earlier rules entry changed"
CATCH = "    except OverflowError:                # R-93: an integer too large for a float is not a finite number\n"
new = [{"id": "R93-m-rules-finite-overflow-not-caught", "part": "money (R-93: VM-1, VR-10)",
        "describes": "finite() lets math.isfinite's OverflowError through for an integer too large for a float (so "
                     "price_allowed(10**400) and launch_allowed(10**400, 1) raise OverflowError again)",
        "file": "rules_78b.py", "find": CATCH,
        "replace": CATCH.replace("except OverflowError:   ", "except ZeroDivisionError:")}]
for entry in rkept + new:
    text = (kit / entry["file"]).read_text()
    assert text.count(entry["find"]) == 1 and entry["find"] != entry["replace"], entry["id"]
rules["mutants"] = rkept + new
rnote = (" R-93 (28 Nov 2026; the lead, on VM-1 and VR-10): R93-m-rules-finite-overflow-not-caught holds that finite() "
         "refuses an integer too large for a float (Refused, never an OverflowError), so price_allowed never raises and "
         "launch_allowed refuses it.")
rules["note"] = rules["note"].split(" R-93 (28 Nov 2026")[0] + rnote
rules_path.write_text(json.dumps(rules, indent=1) + "\n")
print("rules:", len(rkept), "+", len(new), "=", len(rules["mutants"]))
