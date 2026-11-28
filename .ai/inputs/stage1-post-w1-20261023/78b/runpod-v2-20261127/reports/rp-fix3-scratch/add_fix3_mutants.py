"""R-91 fix round 3 (R-92): adds the R91F3-m-* mutants to tests/mutation_spec_gated_78b.json (idempotent: R91F3-m-*
entries are replaced). No earlier entry is changed (checked: the kept entries dump to the bytes they had).

    python3 add_fix3_mutants.py KIT [OBSERVED.json]

OBSERVED.json (optional): {mutant id: the first failed test the runner reported}; it sets killed_by from a real run.
"""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1])
observed = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
spec_path = kit / "tests" / "mutation_spec_gated_78b.json"
spec = json.loads(spec_path.read_text())
T = "tests/test_gated_78b.py::"
PART = {"budget": "R-91 fix round 3, R-92 (budget.py: RX-1, the later of the cap and its override, over every kit; RX-2, "
                  "the intents of every kit; RX-3, a cap above the fallback)",
        "host": "R-91 fix round 3, R-92 (host.py: RX-4, every orphan is stopped; RX-5, the intent before the create "
                "call; RX-6, a reply that is not JSON; RX-7, the orphan exits' text; RW-5, a price not above 0)"}
M = []
RX1 = "test_r91_f3_a_pods_cap_is_the_later_of_its_record_and_its_override_over_every_kit_beside_this_one"
RX2 = "test_r91_f2_a_create_intent_without_a_pod_record_is_in_the_committed_spend_until_its_cap"
RX3 = "test_r91_f2_a_counted_pod_whose_recorded_cap_has_passed_counts_for_the_fallback_fifteen_hours"
RX4 = "test_r91_f3_every_untracked_pod_of_the_hosts_name_is_stopped_on_whichever_page_it_is"
RX5 = "test_r91_the_create_body_is_the_specifications_create_pod_request_with_todays_values"
RX6 = "test_r91_f3_a_200_reply_whose_body_is_not_json_is_no_reply_for_the_read_the_stop_the_listing_and_the_create"
RX7 = "test_r91_f3_an_orphan_exit_says_for_how_many_pods_the_stop_was_confirmed"
RW5 = "test_create_refuses_a_missing_non_finite_or_over_ten_dollar_price_and_names_the_78b_pod"


def m(mid, finding, describes, file, find, replace, killed_by):
    full = "R91F3-m-" + mid
    M.append({"id": full, "part": PART[file.split(".")[0]], "describes": f"{finding}: {describes}", "file": file,
              "find": find, "replace": replace, "killed_by": T + observed.get(full, killed_by)})


# ----- RX-1 (the verifier's Z01, Z02, Z03; budget.py) --------------------------------------------------------------------
m("rx1-cap-override-ignored", "RX-1 (Z01)",
  "a pod's cap-override.json (an extended cap) is ignored: the pod counts until its first cap only", "budget.py",
  "            if override.exists():\n", "            if False and override.exists():\n", RX1)
LATER = ('                if later and dt.datetime.fromisoformat(later.replace("Z", "+00:00")) > '
         'dt.datetime.fromisoformat(cap):\n')
m("rx1-earlier-override-replaces-the-cap", "RX-1 (Z02)",
  "an override EARLIER than the recorded cap replaces it (the rule is the later of the two)", "budget.py",
  LATER, LATER.replace(") > dt.", ") != dt."), RX1)
CAPS = '    for kit in kit_folders():\n        for p in (kit / "hosts").glob("*/pod.json"):\n'
m("rx1-caps-of-this-kit-only", "RX-1 (Z03)",
  "the recorded caps are read from this kit's hosts folder only, not from every kit beside it", "budget.py",
  CAPS, CAPS.replace("kit_folders()", "[HERE.resolve()]"), RX1)
# ----- RX-2 (Z04; budget.py) ------------------------------------------------------------------------------------------------
INTENTS = '    for kit in kit_folders():\n        for intent in (kit / "hosts").glob("*/create-intent.json"):\n'
m("rx2-intents-of-this-kit-only", "RX-2 (Z04)",
  "create intents are counted from this kit's hosts folder only, not from every kit beside it", "budget.py",
  INTENTS, INTENTS.replace("kit_folders()", "[HERE.resolve()]"), RX2)
# ----- RX-3 (Z06; budget.py) ------------------------------------------------------------------------------------------------
HOURS = "    return hours if hours > 0 else CAP_FALLBACK_H\n"
m("rx3-cap-above-the-fallback-counts-fifteen-hours", "RX-3 (Z06)",
  "a recorded cap more than 15 h ahead counts for 15 h only", "budget.py",
  HOURS, "    return min(hours, CAP_FALLBACK_H) if hours > 0 else CAP_FALLBACK_H\n", RX3)
# ----- RX-4 (H09; host.py; the loop's second line changed in this round, the mutation is the verifier's) ---------------------
LOOP = '        for pod in pods:\n            stops.append(stop_id(pod["id"]))\n'
m("rx4-only-the-first-orphan-is-stopped", "RX-4 (H09)",
  "of several untracked pods with this host's name only the first is stopped", "host.py",
  LOOP, LOOP.replace("in pods:", "in pods[:1]:"), RX4)
# ----- RX-5 (H27; host.py) ----------------------------------------------------------------------------------------------------
SAVE = ('    save(root / "create-intent.json", {"utc": now(), "cap_stop_utc": settings["cap_stop_utc"], "cap_hours": cap_hours,\n'
        '                                        "request_without_env": {k: v for k, v in request.items() if k != "env"},\n'
        '                                        "env_names": sorted(env)})\n')
POST = '    status, pod = api("POST", "/pods", request)     # rp-migrate: ignore (a path under REST, the v2 base)\n'
m("rx5-intent-written-after-the-create-call", "RX-5 (H27)",
  "create-intent.json is written after the create call, not before it", "host.py", SAVE + POST, POST + SAVE, RX5)
# ----- RX-6 (H45; host.py) ----------------------------------------------------------------------------------------------------
NO_REPLY = "    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:\n"
m("rx6-a-200-reply-that-is-not-json-is-a-traceback", "RX-6 (H45)",
  "a reply whose body is not JSON is not 'no reply' (ValueError is not caught)", "host.py",
  NO_REPLY, NO_REPLY.replace(", ValueError)", ")"), RX6)
# ----- RX-7 (host.py) -----------------------------------------------------------------------------------------------------------
m("rx7-every-stop-counts-as-confirmed", "RX-7",
  "an orphan exit counts every stop as confirmed, whatever its result", "host.py",
  '    confirmed = sum(1 for stop in stops if stop.get("confirmed") is True)\n', "    confirmed = len(stops)\n", RX7)
LEAD = '    lead = "it was stopped" if stops and confirmed == len(stops) else "NOT every stop is confirmed"\n'
m("rx7-it-was-stopped-whatever-was-confirmed", "RX-7",
  "an orphan exit says 'it was stopped' although a stop is not confirmed", "host.py",
  LEAD, '    lead = "it was stopped"\n', RX7)
RECONCILE = '''        raise SystemExit("a pod with this host's name existed without pod.json: " + stops_text(stops))\n'''
m("rx7-reconcile-exit-ignores-its-stops", "RX-7",
  "reconcile's orphan exit does not read its stops' results (v1's text: stopped, whatever happened)", "host.py",
  RECONCILE, RECONCILE.replace("stops_text(stops)", 'stops_text([{"confirmed": True}] * len(stops))'), RX7)
CREATE = '                raise SystemExit("the create reply failed but the pod exists: " + stops_text(stops))\n'
m("rx7-create-exit-ignores-its-stops", "RX-7",
  "create's orphan exit does not read its stops' results", "host.py",
  CREATE, CREATE.replace("stops_text(stops)", 'stops_text([{"confirmed": True}] * len(stops))'), RX7)
# ----- RW-5, choice A (host.py) ----------------------------------------------------------------------------------------------
ABOVE = "                and price > 0 and price <= MAX_PRICE)\n"
m("rw5-a-price-not-above-zero-is-allowed", "RW-5 (choice A)",
  "the create-time guard allows a price of 0 or below (the rule before R-92)", "host.py",
  ABOVE, "                and price <= MAX_PRICE)\n", RW5)
m("rw5-a-price-of-zero-is-allowed", "RW-5 (choice A)",
  "the create-time guard allows a price of exactly 0 (only a negative price is refused)", "host.py",
  ABOVE, ABOVE.replace("price > 0", "price >= 0"), RW5)
m("rw5-a-negative-price-is-allowed", "RW-5 (choice A)",
  "the create-time guard allows a negative price (only 0 is refused)", "host.py",
  ABOVE, ABOVE.replace("price > 0", "price != 0"), RW5)

kept = [e for e in spec["mutants"] if not e["id"].startswith("R91F3-m-")]
before = json.loads(pathlib.Path(sys.argv[0]).resolve().parent.joinpath(
    "before/tests/mutation_spec_gated_78b.json").read_text())
assert kept == before["mutants"], "an earlier entry changed"
for entry in kept + M:
    text = (kit / entry["file"]).read_text()
    assert text.count(entry["find"]) == 1, (entry["id"], text.count(entry["find"]))
    assert entry["find"] != entry["replace"], entry["id"]
assert len({e["id"] for e in kept + M}) == len(kept + M)
tests = (kit / "tests" / "test_gated_78b.py").read_text()
for entry in M:
    assert tests.count("\ndef " + entry["killed_by"].split("::")[1].split("[")[0] + "(") == 1, entry["killed_by"]
spec["mutants"] = kept + M
note = (" R-91 fix round 3 (28 Nov 2026; the lead's ruling R-92 on the re-verifier's RX-1 to RX-7 and RW-5): the "
        "R91F3-m-* mutants. The verifier's survivors, with its own mutations: Z01, Z02, Z03 (rx1), Z04 (rx2), Z06 (rx3), "
        "H09 (rx4), H27 (rx5), H45 (rx6). New rules of this round: the orphan exits' text (rx7: orphan() gives its stop "
        "results and stops_text() says for how many pods the stop was confirmed) and RW-5 choice A (rw5: "
        "host.price_allowed refuses a price that is not above 0). H09's find text is this round's loop line (the same "
        "mutation: pods[:1]). No earlier mutant was re-targeted: every earlier find text still occurs exactly once "
        "(R91-m-price-guard-off's line kept its first words; its comment changed).")
spec["note"] = spec["note"].split(" R-91 fix round 3 (28 Nov 2026")[0] + note
spec_path.write_text(json.dumps(spec, indent=1) + "\n")
print(len(kept), len(M), len(spec["mutants"]))
