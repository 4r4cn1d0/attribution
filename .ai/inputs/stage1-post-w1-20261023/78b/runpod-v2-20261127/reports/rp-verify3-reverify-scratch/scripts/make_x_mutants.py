"""Write the re-verifier's own mutants (kit spec form) and check each: find text exactly once, the mutated file
compiles, and no (file, find, replace) pair or mutated text equals a mutant of the kit's four specs."""
import json, pathlib, sys, ast

kit = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
FLUSH = "            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop\n"
WRITE = ("            handle.write(json.dumps({\"utc\": now(), \"id\": pod.get(\"id\"), \"name\": pod.get(\"name\"), \"why\": why,\n"
         "                                     \"stop\": stops[-1]}) + \"\\n\")\n")
CMP = "            if earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier):\n"
RAISE = "        raise Refused(\"a required field is an integer too large for a float\") from None\n"
gated = [
 # --- on the fixer's changed code lines: host.orphan()'s flush (host.py:345)
 ("VX-m-h1-flush-before-the-write", "host.py", "the flush comes BEFORE the line is written (each pod's line reaches the file one stop late)",
  WRITE + FLUSH, FLUSH + WRITE),
 ("VX-m-h2-flush-only-a-confirmed-stops-line", "host.py", "only the line of a CONFIRMED stop is flushed (the line of a stop that is not confirmed, the slow case, waits for the end)",
  FLUSH, "            if stops[-1][\"confirmed\"]:\n                handle.flush()\n"),
 ("VX-m-h3-flush-only-the-first-line", "host.py", "only the first pod's line is flushed",
  FLUSH, "            if len(stops) == 1:\n                handle.flush()\n"),
 ("VX-m-h4-flush-only-an-unconfirmed-stops-line", "host.py", "only the line of a stop that is NOT confirmed is flushed",
  FLUSH, "            if not stops[-1][\"confirmed\"]:\n                handle.flush()\n"),
 # --- budget.caps_by_pod_id()'s later-cap rule (budget.py:95-97)
 ("VX-m-b1-the-earliest-cap-is-kept", "budget.py", "a pod id in two kit folders keeps the EARLIEST of its caps",
  CMP, CMP.replace(" > ", " < ")),
 ("VX-m-b2-caps-compared-as-text", "budget.py", "the two caps are compared as text, not as times",
  CMP, "            if earlier is None or cap > earlier:\n"),
 ("VX-m-b3-the-recorded-cap-is-compared-not-the-override", "budget.py", "the comparison uses pod.json's own cap, not the later override of that folder",
  CMP, "            if earlier is None or dt.datetime.fromisoformat(rec[\"cap_stop_utc\"]) > dt.datetime.fromisoformat(earlier):\n"),
 ("VX-m-b4-the-recorded-cap-is-stored-not-the-override", "budget.py", "the cap that is stored is pod.json's own, not the later override",
  "                out[rec[\"id\"]] = cap\n", "                out[rec[\"id\"]] = rec[\"cap_stop_utc\"]\n"),
 # --- rules the new tests of round 4 say they hold (variants of the round-3 verifiers' mutants)
 ("VX-m-y1-price-guard-exit-says-confirmed-when-the-action-was-accepted", "host.py", "the price guard's exit text says 'stop confirmed: True' when the stop ACTION was accepted (200), whatever was read",
  "f\"stop confirmed: {result['confirmed']}\")\n", "f\"stop confirmed: {result['status'] in (200, 201, 204)}\")\n"),
 ("VX-m-y3-two-looks-after-a-failed-create", "host.py", "a create whose reply failed looks for its pod twice, not three times",
  "        for _ in range(3):                       # review fix 11", "        for _ in range(2):                       # review fix 11"),
 ("VX-m-y4-earlier-attempt-archived-when-an-untracked-pod-is-found", "host.py", "reconcile archives the earlier attempt's records also when it finds and stops an untracked pod",
  "        stops = orphan(host, found, \"a pod with this host's name exists without pod.json\")\n",
  "        archive_attempt(root)\n        stops = orphan(host, found, \"a pod with this host's name exists without pod.json\")\n"),
 ("VX-m-y5-a-page-without-a-pods-key-is-an-empty-page", "host.py", "a 200 page with NO pods key is an empty page (a null pods still refuses)",
  "        pods = body.get(\"pods\") if isinstance(body, dict)", "        pods = body.get(\"pods\", []) if isinstance(body, dict)"),
]
rules = [
 ("VX-m-r1-too-large-integer-is-plus-infinity", "rules_78b.py", "finite() answers +inf for an integer too large for a float (price_allowed stays False; launch_allowed no longer refuses)",
  RAISE, "        return float(\"inf\")\n"),
 ("VX-m-r2-too-large-integer-is-zero", "rules_78b.py", "finite() answers 0.0 for an integer too large for a float",
  RAISE, "        return 0.0\n"),
 ("VX-m-r3-only-a-negative-too-large-integer-is-refused", "rules_78b.py", "finite() lets OverflowError through for a POSITIVE integer too large for a float and refuses a negative one",
  RAISE, "        if value > 0:\n            raise\n" + RAISE),
]
kit_pairs, kit_texts = set(), set()
for name in ("gated", "rules", "runner", "scorer"):
    for m in json.loads((kit / "tests" / f"mutation_spec_{name}_78b.json").read_text())["mutants"]:
        text = (kit / m["file"]).read_text()
        kit_pairs.add((m["file"], m["find"], m["replace"]))
        if text.count(m["find"]) == 1:
            kit_texts.add((m["file"], text.replace(m["find"], m["replace"])))
problems = []
for label, group in (("gated", gated), ("rules", rules)):
    spec = {"mutants": []}
    for mid, file, describes, find, replace in group:
        text = (kit / file).read_text()
        n = text.count(find)
        if n != 1:
            problems.append((mid, f"find occurs {n} times")); continue
        mutated = text.replace(find, replace)
        try:
            ast.parse(mutated)
        except SyntaxError as exc:
            problems.append((mid, f"does not compile: {exc}"))
        if (file, find, replace) in kit_pairs or (file, mutated) in kit_texts:
            problems.append((mid, "equals a kit mutant"))
        spec["mutants"].append({"id": mid, "file": file, "describes": describes, "find": find, "replace": replace})
    (out / f"vx-{label}.json").write_text(json.dumps(spec, indent=1) + "\n")
    print(label, len(spec["mutants"]))
print("problems:", problems)
sys.exit(1 if problems else 0)
