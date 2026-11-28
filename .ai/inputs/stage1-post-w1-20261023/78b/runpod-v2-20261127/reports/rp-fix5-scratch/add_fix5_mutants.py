"""R-91 fix round 5 (R-94): adds the R94-m-* mutants to tests/mutation_spec_gated_78b.json and
tests/mutation_spec_rules_78b.json (idempotent: R94-m-* entries are replaced; the note's R-94 sentence is added once).
No earlier entry changes.
    python3 add_fix5_mutants.py KIT [OBSERVED.json]
OBSERVED.json (optional): {mutant id: the first failed test the runner reported}; it sets killed_by from a real run."""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1])
observed = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
T = "tests/test_gated_78b.py::"
FLUSH = "test_r91_f5_the_line_of_a_stop_that_is_not_confirmed_is_on_disk_before_the_next_pods_stop_starts"
TWO = "test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap"
BAD = ("test_r91_f5_one_pod_id_in_two_kit_folders_with_a_cap_that_is_no_time_with_a_zone_makes_the_guard_refuse"
       "[RUNNING-no zone-bad cap read first]")
PART = {"host.py": "R-91 fix round 5, R-94 (host.py: VX-2, the flush of an orphan's line does not depend on its stop)",
        "budget.py": "R-91 fix round 5, R-94 (budget.py: VX-3, two caps of one pod id are compared as times; VX-4, a cap "
                     "that cannot be compared refuses)"}
COMPARE = "            if earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier):\n"
BLOCK = ('            earlier = out.get(rec["id"])                # R-93 (VM-8): the same pod id in another kit folder\n'
         + COMPARE + '                out[rec["id"]] = cap\n')
gated = [
    {"id": "R94-m-vx2-orphans-line-flushed-only-when-its-stop-is-confirmed", "part": PART["host.py"],
     "describes": "VX-2 (the re-verifier's VX-m-h2): only the line of a CONFIRMED stop is flushed (the line of a stop "
                  "that is not confirmed, the slow case, waits for the end)",
     "file": "host.py",
     "find": "            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop\n",
     "replace": "            if stops[-1][\"confirmed\"]:\n                handle.flush()\n",
     "killed_by": T + FLUSH},
    {"id": "R94-m-vx3-two-caps-of-one-pod-id-compared-as-text", "part": PART["budget.py"],
     "describes": "VX-3 (the re-verifier's VX-m-b2): the two caps of one pod id are compared as text, not as times (a "
                  "cap written with another UTC offset can be the later text and the earlier time)",
     "file": "budget.py", "find": COMPARE, "replace": "            if earlier is None or cap > earlier:\n",
     "killed_by": T + TWO},
    {"id": "R94-m-vx4-a-cap-that-cannot-be-compared-is-skipped", "part": PART["budget.py"],
     "describes": "VX-4: the change R-94 decided AGAINST (catch the two errors and keep the cap that can be compared): "
                  "a pod id in two kit folders with a cap that is no time with a zone no longer makes the guard refuse",
     "file": "budget.py", "find": BLOCK,
     "replace": ('            earlier = out.get(rec["id"])                # R-93 (VM-8): the same pod id in another kit folder\n'
                 "            try:\n"
                 "                later_cap = earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier)\n"
                 "            except (TypeError, ValueError):\n"
                 "                later_cap = False\n"
                 "            if later_cap:\n"
                 '                out[rec["id"]] = cap\n'),
     "killed_by": T + BAD},
]
rules = [
    {"id": "R94-m-rules-launch-invalid-operation-not-caught", "part": "money (R-94: VX-8)",
     "describes": "launch_allowed lets decimal.InvalidOperation through for a finite balance, cap or price too large for "
                  "the cent arithmetic (1e26 or more), so it raises a decimal error again and not Refused",
     "file": "rules_78b.py",
     "find": "    except InvalidOperation:                 # R-94 (VX-8): a finite number too large for the guard's cents\n",
     "replace": "    except ZeroDivisionError:                # R-94 (VX-8): a finite number too large for the guard's cents\n"},
]
NOTES = {
    "mutation_spec_gated_78b.json": (
        " R-91 fix round 5 (28 Nov 2026; the lead's ruling R-94 on the re-verifier's VX-2 to VX-8): three R94-m-* mutants. "
        "vx2 and vx3 are the re-verifier's two survivors (VX-m-h2, VX-m-b2), now killed: the flush of an orphan's line "
        "does not depend on its stop (a new test with a stop that is not confirmed), and the two caps of one pod id are "
        "compared as times (VM-8's test has two pods with a cap of another UTC offset). vx4 is the change R-94 decided "
        "AGAINST (a cap that cannot be compared is skipped): the guard refuses for it, and a new test holds that. VX-5: "
        "R93-m-vm4-price-guard-stop-recorded-only-when-confirmed is now killed on an assert (the file exists), not on a "
        "FileNotFoundError. No earlier mutant was re-targeted: every earlier find text still occurs exactly once."),
    "mutation_spec_rules_78b.json": (
        " R-94 (28 Nov 2026; the lead, on VX-8): R94-m-rules-launch-invalid-operation-not-caught holds that launch_allowed "
        "raises Refused, never decimal.InvalidOperation, for a finite balance, cap or price too large for the cent "
        "arithmetic (1e26 or more). T2-m-launch-no-finite's line is now inside that try (its find text still occurs "
        "exactly once; the same mutation; not re-targeted). It is killed by test 10 as before (a 10**400 balance now "
        "gives the other Refused text); in test 10b a NaN balance is the one value that still tells it apart (the "
        "comparison raises InvalidOperation), because the new catch refuses the other bad balances."),
}
for name, new in (("mutation_spec_gated_78b.json", gated), ("mutation_spec_rules_78b.json", rules)):
    path = kit / "tests" / name
    spec = json.loads(path.read_text())
    spec["mutants"] = [m for m in spec["mutants"] if not m["id"].startswith("R94-m-")]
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
