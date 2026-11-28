"""R-91 fix round 7 (ruling R-95; the round-6 re-verifier's VZ-1 and VZ-5): adds this round's R95-m-* mutants to
tests/mutation_spec_gated_78b.json (idempotent: this round's ids are replaced; the note's round-7 sentence is added
once). No earlier entry changes. The rules spec gets no mutant in this round.
    python3 add_fix7_mutants.py KIT [OBSERVED.json]
OBSERVED.json (optional): {mutant id: the first failed test the runner reported}; it sets killed_by from a real run."""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1])
observed = json.loads(pathlib.Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else {}
T = "tests/test_gated_78b.py::"
gated = [
    {"id": "R95-m-vz1-orphans-line-flushed-only-when-the-pods-status-was-read",
     "part": "R-91 fix round 7, R-95 (host.py: VZ-1, the flush of an orphan's line depends on nothing that its stop gave)",
     "describes": "VZ-1 (the round-6 re-verifier's survivor VZ-m-h1, the same texts): a line is flushed only when its "
                  "stop read the pod's status at least once; the line of a stop that got no usable reply to its action "
                  "or to any read (desiredStatus None: 5 tries and 12 reads, 255 s of sleeps) waits for the end",
     "file": "host.py",
     "find": "            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop\n",
     "replace": "            if stops[-1][\"desiredStatus\"] is not None:\n                handle.flush()\n",
     "killed_by": T + "test_r91_f7_the_line_of_every_kind_of_stop_is_on_disk_before_each_later_pods_stop_starts"
                      "[listed first: no usable reply]"},
    {"id": "R95-m-vz5-the-overrides-comparison-skips-a-recorded-cap-without-a-zone",
     "part": "R-91 fix round 7, R-95 (budget.py: VZ-5, a cap without a zone beside a cap-override.json makes the guard "
             "refuse, for a stopped pod too)",
     "describes": "VZ-5, case (c) of caps_by_pod_id()'s docstring: the comparison of a recorded cap with its host "
                  "folder's cap-override.json is skipped when the recorded cap has no zone (no TypeError there), so a "
                  "stopped pod with such a record gets an answer; the refusal R-95 keeps as the safe side is gone",
     "file": "budget.py",
     "find": "                if later and dt.datetime.fromisoformat(later.replace(\"Z\", \"+00:00\")) > dt.datetime.fromisoformat(cap):\n",
     "replace": "                if later and dt.datetime.fromisoformat(cap).tzinfo is not None and "
                "dt.datetime.fromisoformat(later.replace(\"Z\", \"+00:00\")) > dt.datetime.fromisoformat(cap):\n",
     "killed_by": T + "test_r91_f7_a_cap_without_a_zone_beside_a_cap_override_makes_the_guard_refuse_for_a_stopped_pod_too"
                      "[RUNNING-one folder-+00:00]"},
]
NOTE = (
    " R-91 fix round 7 (28 Nov 2026; ruling R-95, on the round-6 re-verifier's VZ-1 to VZ-5; the round changed no code "
    "line): two mutants, R95-m-vz1 and R95-m-vz5. vz1 is the re-verifier's survivor VZ-m-h1 (a line is flushed only "
    "when the pod's status was read), now killed by the test that ends the series of flush tests: four pods of the "
    "host's name in one listing, one per kind of stop (no usable reply, refused with 409, accepted and never "
    "confirmed, confirmed), in four orders, and at every stop action of a later pod the file holds every earlier pod's "
    "whole line. Four mutants now share the flush line as their find text (R93-m-vm5, R94-m-vx2, R94-m-vy2 and "
    "R95-m-vz1), each with another mutation. vz5 holds case (c) of caps_by_pod_id()'s docstring: a recorded cap "
    "without a zone beside a cap-override.json raises at the override's comparison, so the guard refuses for a "
    "stopped pod too. No earlier mutant was re-targeted: every earlier find text still occurs exactly once.")
name = "mutation_spec_gated_78b.json"
path = kit / "tests" / name
spec = json.loads(path.read_text())
mine = {m["id"] for m in gated}
spec["mutants"] = [m for m in spec["mutants"] if m["id"] not in mine]
for m in gated:
    if m["id"] in observed:
        m["killed_by"] = T + observed[m["id"]]
    text = (kit / m["file"]).read_text()
    assert text.count(m["find"]) == 1, (m["id"], text.count(m["find"]))
    compile(text.replace(m["find"], m["replace"]), m["file"], "exec")
    same = [e["id"] for e in spec["mutants"] if e["file"] == m["file"]
            and (kit / e["file"]).read_text().replace(e["find"], e["replace"]) == text.replace(m["find"], m["replace"])]
    assert not same, (m["id"], "equals", same)
spec["mutants"] += gated
if NOTE not in spec["note"]:
    spec["note"] += NOTE
path.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
print(name, len(spec["mutants"]))
