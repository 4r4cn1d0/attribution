"""Build the verifier's own mutants for round 5 (never written into the kit). Checks for each: the find text occurs
exactly once; a mutated .py file compiles; the (file, find, replace) triple is in none of the four kit specs; and the
mutated file's bytes equal the mutated bytes of no kit-spec mutant of the same file."""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1])
out = pathlib.Path(sys.argv[2])

TRY = ("    try:\n"
       "        free = Decimal(repr(cents(finite(free_after_commitments_usd))))\n"
       "        need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n"
       "    except InvalidOperation:                 # R-94 (VX-8): a finite number too large for the guard's cents\n"
       "        raise Refused(\"a balance, cap or price is too large for the guard's cent arithmetic\") from None\n")
RAISE = "        raise Refused(\"a balance, cap or price is too large for the guard's cent arithmetic\") from None\n"
EXC = "    except InvalidOperation:                 # R-94 (VX-8): a finite number too large for the guard's cents\n"

rules = [
 {"id": "VY-m-r1-only-the-balance-is-inside-the-catch", "file": "rules_78b.py",
  "describes": "the cap x price line is outside the try: a too-large cap or price raises InvalidOperation again",
  "find": TRY,
  "replace": ("    try:\n"
              "        free = Decimal(repr(cents(finite(free_after_commitments_usd))))\n" + EXC + RAISE +
              "    need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n")},
 {"id": "VY-m-r2-only-cap-x-price-is-inside-the-catch", "file": "rules_78b.py",
  "describes": "the balance line is outside the try: a too-large balance raises InvalidOperation again",
  "find": TRY,
  "replace": ("    free = Decimal(repr(cents(finite(free_after_commitments_usd))))\n"
              "    try:\n"
              "        need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n" + EXC + RAISE)},
 {"id": "VY-m-r3-a-too-large-number-answers-false", "file": "rules_78b.py",
  "describes": "the catch answers False (not allowed) and raises no Refused",
  "find": RAISE, "replace": "        return False\n"},
 {"id": "VY-m-r4-a-too-large-negative-balance-answers-false", "file": "rules_78b.py",
  "describes": "only a positive too-large number is Refused; a negative too-large balance answers False",
  "find": RAISE,
  "replace": ("        if finite(free_after_commitments_usd) <= -1e26:\n"
              "            return False\n" + RAISE)},
 {"id": "VY-m-r5-every-refusal-gets-the-too-large-text", "file": "rules_78b.py",
  "describes": "the catch also takes finite()'s own Refused: a NaN, a text or 10**400 is refused as 'too large for the cent arithmetic'",
  "find": EXC, "replace": "    except (InvalidOperation, Refused):\n"},
 {"id": "VY-m-r6-refused-from-5e25-not-from-1e26", "file": "rules_78b.py",
  "describes": "a balance or a cap x price of 5e25 or more in size is refused as too large (the cents hold up to 1e26; the docstring and RULES-78B.md say 1e26)",
  "find": TRY,
  "replace": ("    if abs(finite(free_after_commitments_usd)) >= 5e25 or abs(finite(cap_h) * finite(price)) >= 5e25:\n"
              "        raise Refused(\"a balance, cap or price is too large for the guard's cent arithmetic\")\n" + TRY)},
]

WRITE = ("            handle.write(json.dumps({\"utc\": now(), \"id\": pod.get(\"id\"), \"name\": pod.get(\"name\"), \"why\": why,\n"
         "                                     \"stop\": stops[-1]}) + \"\\n\")\n")
FLUSH = "            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop\n"
SAVE = "        save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n"
CMP = "            if earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier):\n"
STORE = "                out[rec[\"id\"]] = cap\n"
PROJ = "    now = dt.datetime.now(dt.timezone.utc); caps = caps_by_pod_id(); running = []\n"

gated = [
 {"id": "VY-m-h1-the-line-is-flushed-without-its-newline", "file": "host.py",
  "describes": "the flush puts the line on disk without its newline; the newline comes after the flush",
  "find": WRITE + FLUSH,
  "replace": ("            handle.write(json.dumps({\"utc\": now(), \"id\": pod.get(\"id\"), \"name\": pod.get(\"name\"), \"why\": why,\n"
              "                                     \"stop\": stops[-1]}))\n"
              "            handle.flush()\n"
              "            handle.write(\"\\n\")\n")},
 {"id": "VY-m-h2-flushed-only-when-the-stop-action-was-accepted", "file": "host.py",
  "describes": "a line is flushed only when its pod's stop ACTION was accepted (200, 201, 204); the line of a stop that v2 refused (409 for a pod in ERROR: 5 tries, the 255 s case of the docstring) waits for the end",
  "find": FLUSH,
  "replace": ("            if stops[-1][\"status\"] in (200, 201, 204):\n"
              "                handle.flush()\n")},
 {"id": "VY-m-h3-price-guard-stop-recorded-only-for-a-numeric-price", "file": "host.py",
  "describes": "price-guard-stop.json is written only when the reply's price is not None (a missing or null cost leaves no file)",
  "find": SAVE,
  "replace": "        if price is not None:\n    " + SAVE},
 {"id": "VY-m-b1-two-caps-compared-as-wall-clock-times-without-their-zone", "file": "budget.py",
  "describes": "the two caps of one pod id are compared after their zone is dropped (the clock reading, not the instant)",
  "find": CMP,
  "replace": ("            if earlier is None or dt.datetime.fromisoformat(cap).replace(tzinfo=None) > "
              "dt.datetime.fromisoformat(earlier).replace(tzinfo=None):\n")},
 {"id": "VY-m-b2-a-cap-without-a-zone-is-read-as-local-time", "file": "budget.py",
  "describes": "a cap without a zone is taken as a local time (astimezone), so the comparison no longer raises TypeError; a cap that is not a time still raises",
  "find": CMP,
  "replace": ("            if earlier is None or dt.datetime.fromisoformat(cap).astimezone(dt.timezone.utc) > "
              "dt.datetime.fromisoformat(earlier).astimezone(dt.timezone.utc):\n")},
 {"id": "VY-m-b3-a-cap-that-is-not-a-time-is-skipped-a-cap-without-a-zone-still-raises", "file": "budget.py",
  "describes": "only ValueError is caught at the comparison (the cap that can be read is kept); TypeError still comes through",
  "find": CMP + STORE,
  "replace": ("            try:\n"
              "                keep = earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier)\n"
              "            except ValueError:\n"
              "                keep = False\n"
              "            if keep:\n" + STORE)},
 {"id": "VY-m-b4-projection-takes-a-caps-error-as-no-caps", "file": "budget.py",
  "describes": "caps_by_pod_id() still raises, but projection() catches TypeError and ValueError and counts with no caps (every counted pod at the 15 h fallback): budget.py check answers instead of refusing",
  "find": PROJ,
  "replace": ("    now = dt.datetime.now(dt.timezone.utc); running = []\n"
              "    try:\n"
              "        caps = caps_by_pod_id()\n"
              "    except (TypeError, ValueError):\n"
              "        caps = {}\n")},
 {"id": "VY-m-d1-a-figure-next-to-a-field-name-in-the-readme", "file": "README.md",
  "describes": "a made-up figure (12.34; not the account's) is put after `balanceAmount` in the README's sentence on the two routes",
  "find": "answered 200 with the fields `balanceAmount` and `billingMode`, and",
  "replace": "answered 200 with the fields `balanceAmount` (12.34) and `billingMode`, and"},
 {"id": "VY-m-d2-a-figure-of-the-account-in-budget-pys-docstring", "file": "budget.py",
  "describes": "a made-up balance figure (12.34 USD; not the account's) is put into budget.py's docstring, not next to a field name",
  "find": "on 28 Nov 2026 (the lead's read-only calls). They are the fallback if GraphQL stops working; this file does not call\n",
  "replace": "on 28 Nov 2026 (the lead's read-only calls; the account held 12.34 USD then). They are the fallback if GraphQL stops working; this file does not call\n"},
 {"id": "VY-m-d3-the-readme-points-to-the-kit-that-made-the-create-again", "file": "README.md",
  "describes": "the words R-94 point 7 removed come back after the phrase (the date stays inside the phrase)",
  "find": "account's last create (24 Nov 2026, over REST v2) answered `RUNNING` in its 201 reply",
  "replace": "account's last create (24 Nov 2026, over REST v2), made by another kit of this project, answered `RUNNING` in its 201 reply"},
]

existing = {}
for name in ("gated", "rules", "runner", "scorer"):
    for m in json.loads((kit / "tests" / f"mutation_spec_{name}_78b.json").read_text())["mutants"]:
        existing.setdefault(m["file"], []).append((name, m["id"], m["find"], m["replace"]))
problems = []
for group in (rules, gated):
    for m in group:
        text = (kit / m["file"]).read_text()
        n = text.count(m["find"])
        if n != 1:
            problems.append((m["id"], f"find occurs {n} times")); continue
        mutated = text.replace(m["find"], m["replace"])
        if mutated == text:
            problems.append((m["id"], "no-op"))
        if m["file"].endswith(".py"):
            try:
                compile(mutated, m["file"], "exec")
            except SyntaxError as exc:
                problems.append((m["id"], f"does not compile: {exc}"))
        for spec_name, mid, find, replace in existing.get(m["file"], []):
            if (find, replace) == (m["find"], m["replace"]):
                problems.append((m["id"], f"equal to {spec_name}:{mid}"))
            elif text.count(find) == 1 and text.replace(find, replace) == mutated:
                problems.append((m["id"], f"same mutated bytes as {spec_name}:{mid}"))
(out / "vy-rules.json").write_text(json.dumps({"note": "the round-5 re-verifier's own mutants (rules runner)", "mutants": rules}, indent=1) + "\n")
(out / "vy-gated.json").write_text(json.dumps({"note": "the round-5 re-verifier's own mutants (gated runner)", "mutants": gated}, indent=1) + "\n")
print(len(rules), "rules mutants,", len(gated), "gated mutants; problems:", problems)
sys.exit(1 if problems else 0)
