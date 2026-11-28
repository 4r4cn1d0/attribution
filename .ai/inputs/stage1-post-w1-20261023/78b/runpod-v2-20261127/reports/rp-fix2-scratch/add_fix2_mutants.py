"""R-91 fix round 2: adds the R91F2-m-* mutants to tests/mutation_spec_gated_78b.json (idempotent: R91F2-m-* entries
are replaced). No earlier mutant is changed: this round changed no line of host.py, budget.py or account.py.

    python3 add_fix2_mutants.py KIT [OBSERVED.json]

OBSERVED.json (optional): {mutant id: the first failed test the runner reported}; it sets killed_by from a real run.
"""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1])
observed = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
spec_path = kit / "tests" / "mutation_spec_gated_78b.json"
spec = json.loads(spec_path.read_text())
T = "tests/test_gated_78b.py::"
PART = {"budget": "R-91 fix round 2 (budget.py: RW-1, the price rule for every counted pod; RW-2, a cap that has passed; "
                  "BW-1, a create intent without a pod record)",
        "host": "R-91 fix round 2 (host.py: RW-3, every http.client error is no reply; RW-4, a pod in ERROR is never "
                "stopped or terminated)"}
M = []

RW1 = "test_r91_f2_the_price_rule_holds_for_every_counted_status_with_a_recorded_cap_and_without_one"
RW2 = "test_r91_f2_a_counted_pod_whose_recorded_cap_has_passed_counts_for_the_fallback_fifteen_hours"
RW3 = "test_r91_f2_every_http_client_error_is_no_reply_for_the_read_the_stop_the_listing_and_the_create"
RW4 = "test_r91_f2_a_pod_in_error_is_never_stopped_over_rest_v2_the_stop_exits_1_and_nothing_terminates_it"
BW1 = "test_r91_f2_a_create_intent_without_a_pod_record_is_in_the_committed_spend_until_its_cap"


def m(mid, finding, describes, file, find, replace, killed_by):
    full = "R91F2-m-" + mid
    M.append({"id": full, "part": PART[file.split(".")[0]], "describes": f"{finding}: {describes}", "file": file,
              "find": find, "replace": replace, "killed_by": T + observed.get(full, killed_by)})


# ----- RW-1: the price rule for every counted status, with a recorded cap and without one (budget.py) ------------------
PRICE = '        price = counted_price(p.get("costPerHr"))       # never $0: a pod without a price counts at MAX_PRICE\n'
RAW = '(p.get("costPerHr") or 0.0)\n'
m("rw1-running-pod-without-a-price-counts-zero", "RW-1 (X03)", "a RUNNING pod without a price counts at $0", "budget.py",
  PRICE, '        price = counted_price(p.get("costPerHr")) if p.get("desiredStatus") != "RUNNING" else ' + RAW, RW1)
m("rw1-capped-pod-without-a-price-counts-zero", "RW-1 (X04)",
  "a pod WITH a recorded cap (a kit's own pod) and without a price counts at $0", "budget.py",
  PRICE, '        price = counted_price(p.get("costPerHr")) if p.get("id") not in caps else ' + RAW, RW1)
m("rw1-price-rule-only-while-starting", "RW-1",
  "only a PROVISIONING or STARTING pod without a price counts at the limit (RUNNING, ERROR, unknown: $0)", "budget.py",
  PRICE, '        price = counted_price(p.get("costPerHr")) if p.get("desiredStatus") in ("PROVISIONING", "STARTING") '
  'else ' + RAW, RW1)
m("rw1-price-rule-not-for-an-unknown-status", "RW-1",
  "a pod of an unknown status, or without a status, and without a price counts at $0", "budget.py",
  PRICE, '        price = counted_price(p.get("costPerHr")) if p.get("desiredStatus") in '
  '("PROVISIONING", "STARTING", "RUNNING", "ERROR") else ' + RAW, RW1)
# ----- RW-2: a counted pod whose recorded cap has passed (budget.py) -----------------------------------------------------
PAST = "    return hours if hours > 0 else CAP_FALLBACK_H\n"
m("rw2-past-cap-counts-zero-hours", "RW-2 (Y07)", "a counted pod whose recorded cap has passed counts for zero hours",
  "budget.py", PAST, "    return hours if hours > 0 else 0.0\n", RW2)
m("rw2-past-cap-counts-negative-hours", "RW-2",
  "a counted pod whose recorded cap has passed counts its negative hours (it lowers the committed spend)", "budget.py",
  PAST, "    return hours\n", RW2)
m("rw2-cap-at-this-second-counts-zero-hours", "RW-2", "a cap that is the present second has not passed (0 h, $0)",
  "budget.py", PAST, "    return hours if hours >= 0 else CAP_FALLBACK_H\n", RW2)
# ----- BW-1 (the builder's own finding): a create-intent.json without a pod.json is in the committed spend (budget.py) ---
m("bw1-no-intent-is-counted", "BW-1", "a create intent without a pod record is left out of the committed spend",
  "budget.py", "    running += pending_intents(now)\n", "    running += []\n", BW1)
m("bw1-intent-beside-a-pod-record-is-counted", "BW-1",
  "an intent WITH a pod.json beside it is counted too (the created pod twice)", "budget.py",
  '            if (intent.parent / "pod.json").exists():\n                continue\n',
  '            if (intent.parent / "pod.json").exists():\n                pass\n', BW1)
INTENT_HOURS = ("            hours = (dt.datetime.fromisoformat(cap) - now).total_seconds() / 3600 if cap "
                "else CAP_FALLBACK_H\n")
m("bw1-intent-without-a-cap-counts-zero-hours", "BW-1", "an intent without a recorded cap counts for 0 h", "budget.py",
  INTENT_HOURS, INTENT_HOURS.replace("else CAP_FALLBACK_H", "else 0.0"), BW1)
m("bw1-intent-past-its-cap-counts-negative-hours", "BW-1",
  "an intent whose cap has passed counts its negative hours (it lowers the committed spend)", "budget.py",
  "            hours = hours if hours > 0 else 0.0\n", "            hours = hours if hours > 0 else hours\n", BW1)
m("bw1-intent-counts-zero-dollars", "BW-1", "an intent's row shows the planning price but adds $0", "budget.py",
  '"committed_usd": round(hours * PLANNING_PRICE, 2)})\n', '"committed_usd": 0.0})\n', BW1)
# ----- RW-3: every http.client error is "no reply" (host.py) -------------------------------------------------------------
NO_REPLY = "    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:\n"
m("rw3-only-incomplete-read-is-no-reply", "RW-3 (Y03)",
  "of http.client's errors only IncompleteRead is no reply (a status line that is not HTTP is a traceback)", "host.py",
  NO_REPLY, NO_REPLY.replace("http.client.HTTPException", "http.client.IncompleteRead"), RW3)
m("rw3-only-a-cut-reply-and-a-bad-status-line", "RW-3",
  "of http.client's errors only IncompleteRead and BadStatusLine are no reply", "host.py",
  NO_REPLY, NO_REPLY.replace("http.client.HTTPException", "http.client.IncompleteRead, http.client.BadStatusLine"), RW3)
# ----- RW-4: a pod in ERROR is never stopped over REST v2; the stop exits 1 and nothing terminates it (host.py) ----------
m("rw4-unconfirmed-stop-exits-zero", "RW-4", "host.py stop exits 0 although the stop is not confirmed", "host.py",
  '        print(json.dumps(result)); return 0 if result["confirmed"] else 1\n',
  "        print(json.dumps(result)); return 0\n", RW4)
READS = ("    seen = None\n    # rp-migrate: ignore start (the kit's record keys, not API fields)\n"
         "    for _ in range(CONFIRM_TRIES):\n")
m("rw4-refused-stop-falls-back-to-terminate", "RW-4",
  "a stop action that v2 refuses with 409 (a pod in ERROR) is followed by terminate (a delete)", "host.py",
  READS, '    if status == 409:\n        api("POST", f"/pods/{pod_id}/action", {"action": "terminate"})\n' + READS, RW4)

kept = [e for e in spec["mutants"] if not e["id"].startswith("R91F2-m-")]
for entry in kept + M:
    text = (kit / entry["file"]).read_text()
    assert text.count(entry["find"]) == 1, (entry["id"], text.count(entry["find"]))
    assert entry["find"] != entry["replace"], entry["id"]
assert len({e["id"] for e in kept + M}) == len(kept + M)
tests = (kit / "tests" / "test_gated_78b.py").read_text()
for entry in M:
    assert tests.count("\ndef " + entry["killed_by"].split("::")[1] + "(") == 1, entry["killed_by"]
spec["mutants"] = kept + M
note = (" R-91 fix round 2 (27 Nov 2026; the re-verifier's RW-1 to RW-4): the R91F2-m-* mutants for the price rule on "
        "every counted status and on a pod with a recorded cap (the survivors X03 and X04), a counted pod whose "
        "recorded cap has passed (Y07), http.client's errors beside IncompleteRead (Y03), and a stop that v2 refuses "
        "for a pod in ERROR (exit 1, never terminate); and for the builder's own finding BW-1 (a create-intent.json "
        "without a pod.json is in the committed spend: no test of this kit held it). No kit code changed in this round "
        "and no earlier mutant was re-targeted.")
spec["note"] = spec["note"].split(" R-91 fix round 2 (27 Nov 2026")[0] + note
spec_path.write_text(json.dumps(spec, indent=1) + "\n")
print(len(kept), len(M), len(spec["mutants"]))
