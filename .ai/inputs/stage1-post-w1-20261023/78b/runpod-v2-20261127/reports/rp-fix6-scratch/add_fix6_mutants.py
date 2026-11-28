"""R-91 fix round 6 (the round-5 re-verifier's VY-2 to VY-6): adds this round's R94-m-* mutants to
tests/mutation_spec_gated_78b.json and tests/mutation_spec_rules_78b.json (idempotent: this round's ids are replaced;
each note's round-6 sentence is added once). No earlier entry changes.
    python3 add_fix6_mutants.py KIT [OBSERVED.json]
OBSERVED.json (optional): {mutant id: the first failed test the runner reported}; it sets killed_by from a real run."""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1])
observed = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
T = "tests/test_gated_78b.py::"
PART = {"host.py": "R-91 fix round 6, on the round-5 re-verifier's VY-2 and VY-3 (host.py: the flush of an orphan's line "
                   "does not depend on the stop action's reply; price-guard-stop.json is written for every refused price)",
        "budget.py": "R-91 fix round 6, on the round-5 re-verifier's VY-4 and VY-5 (budget.py: a counted pod's cap "
                     "without a zone refuses; the docstring sentence on REST v2's two routes holds no figure)"}
gated = [
    {"id": "R94-m-vy2-orphans-line-flushed-only-when-its-stop-action-was-accepted", "part": PART["host.py"],
     "describes": "VY-2 (the re-verifier's VY-m-h2): a line is flushed only when its pod's stop ACTION was accepted "
                  "(200, 201, 204); the line of a stop that v2 refused (409 for a pod in ERROR: 5 tries and 12 reads, "
                  "the 255 s case of orphan()'s docstring) waits for the end",
     "file": "host.py",
     "find": "            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop\n",
     "replace": "            if stops[-1][\"status\"] in (200, 201, 204):\n                handle.flush()\n",
     "killed_by": T + "test_r91_f6_the_line_of_a_stop_whose_action_v2_refused_is_on_disk_before_the_next_pods_stop_starts"},
    {"id": "R94-m-vy3-price-guard-stop-recorded-only-for-a-numeric-price", "part": PART["host.py"],
     "describes": "VY-3 (the re-verifier's VY-m-h3): price-guard-stop.json is written only when the reply's price is "
                  "not None (a missing or null cost leaves no file); killed on the assert that the file exists, not on "
                  "a FileNotFoundError through the test body",
     "file": "host.py",
     "find": "        save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n",
     "replace": "        if price is not None:\n"
                "            save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n",
     "killed_by": T + "test_create_refuses_a_missing_non_finite_or_over_ten_dollar_price_and_names_the_78b_pod[None-False]"},
    {"id": "R94-m-vy4-a-cap-without-a-zone-is-read-as-utc", "part": PART["budget.py"],
     "describes": "VY-4: hours_left() reads a cap without a zone as UTC, so a counted pod whose cap has no zone (two "
                  "caps without a zone compare, or a single record) gets an answer and no refusal",
     "file": "budget.py",
     "find": "    hours = (dt.datetime.fromisoformat(cap) - now).total_seconds() / 3600\n",
     "replace": "    stop = dt.datetime.fromisoformat(cap)\n"
                "    hours = ((stop if stop.tzinfo else stop.replace(tzinfo=dt.timezone.utc)) - now).total_seconds() / 3600\n",
     "killed_by": T + "test_r91_f6_caps_without_a_zone_compare_and_the_guard_refuses_only_for_a_counted_pod"
                      "[RUNNING-both folders, later cap read first]"},
    {"id": "R94-m-vy5-a-made-up-figure-in-budget-pys-sentence-on-the-two-routes", "part": PART["budget.py"],
     "describes": "VY-5 (the re-verifier's VY-m-d2; a document mutant): a made-up amount (12.34 USD; not a figure of "
                  "the account) is put into budget.py's docstring sentence on REST v2's two routes, away from a field "
                  "name",
     "file": "budget.py",
     "find": "on 28 Nov 2026 (the lead's read-only calls). They are the fallback if GraphQL stops working; this file does not call\n",
     "replace": "on 28 Nov 2026 (the lead's read-only calls; the account held 12.34 USD then). They are the fallback if "
                "GraphQL stops working; this file does not call\n",
     "killed_by": T + "test_r91_f5_the_kit_holds_no_figure_of_the_account_and_names_the_accounts_last_create_one_way"},
]
TRY = ("    try:\n"
       "        free = Decimal(repr(cents(finite(free_after_commitments_usd))))\n"
       "        need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n"
       "    except InvalidOperation:                 # R-94 (VX-8): a finite number too large for the guard's cents\n"
       "        raise Refused(\"a balance, cap or price is too large for the guard's cent arithmetic\") from None\n")
rules = [
    {"id": "R94-m-rules-launch-too-large-from-5e25-not-from-1e26", "part": "money (R-94: VX-8; fix round 6: VY-6)",
     "describes": "VY-6 (the re-verifier's VY-m-r6): launch_allowed refuses a balance, or a cap x price, of 5e25 or more "
                  "in size as too large (the cents hold every size under 1e26; the docstring and RULES-78B.md say 1e26)",
     "file": "rules_78b.py", "find": TRY,
     "replace": "    if abs(finite(free_after_commitments_usd)) >= 5e25 or abs(finite(cap_h) * finite(price)) >= 5e25:\n"
                "        raise Refused(\"a balance, cap or price is too large for the guard's cent arithmetic\")\n" + TRY},
]
NOTES = {
    "mutation_spec_gated_78b.json": (
        " R-91 fix round 6 (28 Nov 2026; on the round-5 re-verifier's VY-1 to VY-7; R-94 still binds, so the ids stay "
        "R94-m-*): four mutants, R94-m-vy2 to R94-m-vy5. vy2 and vy5 are two of the re-verifier's survivors (VY-m-h2, "
        "VY-m-d2), now killed: a new test has a pod in ERROR FIRST (five 409 replies to its stop action) and finds its "
        "line on disk when the next pod's stop action arrives; the round-5 documents test now holds the no-digit rule "
        "for the three docstring sentences on REST v2's two routes too. vy3 is the re-verifier's VY-m-h3: it was killed "
        "by a FileNotFoundError through a test body, and is now killed on an assert that price-guard-stop.json exists "
        "(the same assert stands before every read of that file). vy4 holds what a new test says about a cap without a "
        "zone: two such caps of one pod id compare, and only a counted pod then makes the guard refuse (hours_left). "
        "The re-verifier's fourth gated survivor (VY-m-d3: the words R-94's point 7 removed come back in the README) is "
        "killed by the documents test too, and is NOT in this spec: its text would be those words in a kit file. No "
        "earlier mutant was re-targeted: every earlier find text still occurs exactly once."),
    "mutation_spec_rules_78b.json": (
        " Fix round 6 (28 Nov 2026; on the round-5 re-verifier's VY-6): R94-m-rules-launch-too-large-from-5e25-not-from-1e26 "
        "(the re-verifier's survivor VY-m-r6) holds the size from which launch_allowed refuses as too large: test 10 now "
        "has 9.99e25 and 9.999999999999999e25 (an answer) beside 1e26 (a refusal), as the balance and as cap x price."),
}
for name, new in (("mutation_spec_gated_78b.json", gated), ("mutation_spec_rules_78b.json", rules)):
    path = kit / "tests" / name
    spec = json.loads(path.read_text())
    mine = {m["id"] for m in new}
    spec["mutants"] = [m for m in spec["mutants"] if m["id"] not in mine]
    for m in new:
        if m["id"] in observed and "killed_by" in m:
            m["killed_by"] = T + observed[m["id"]]
        text = (kit / m["file"]).read_text()
        assert text.count(m["find"]) == 1, (m["id"], text.count(m["find"]))
        compile(text.replace(m["find"], m["replace"]), m["file"], "exec")
    spec["mutants"] += new
    if NOTES[name] not in spec["note"]:
        spec["note"] += NOTES[name]
    path.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
    print(name, len(spec["mutants"]))
