"""Build my own mutants (round 6 re-verification) and check them: each find text exactly once, each mutated .py file
compiles, and no mutant equals a mutant of the four kit specs (by its texts, and by the mutated file's bytes) or one
of the two earlier re-verifiers' files.   python3 -I make_z_mutants.py KIT S B"""
import json, pathlib, sys

kit, out, b = (pathlib.Path(a) for a in sys.argv[1:4])
FLUSH = "            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop\n"
HOURS = "    hours = (dt.datetime.fromisoformat(cap) - now).total_seconds() / 3600\n    return hours if hours > 0 else CAP_FALLBACK_H\n"
LATER = "            if earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier):\n"
COUNT = ("        if not counts_as_running(p.get(\"desiredStatus\")):\n            continue\n"
         "        hours = hours_left(caps.get(p.get(\"id\")), now)\n")
HOST_SENT = "28 Nov 2026): it is the fallback if GraphQL stops working, and the kit does not call it.\n"
ACCT_SENT = "balance stays on GraphQL (R-91; REST v2's GET /v2/billing/balance, measured on 28 Nov 2026, is the fallback and is\n"
TRY = ("    try:\n        free = Decimal(repr(cents(finite(free_after_commitments_usd))))\n"
       "        need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n"
       "    except InvalidOperation:                 # R-94 (VX-8): a finite number too large for the guard's cents\n")
NEED = "        need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n"
FREE = "        free = Decimal(repr(cents(finite(free_after_commitments_usd))))\n"
IMPORT = "    from decimal import InvalidOperation     # R-94: imported here, so that the ruling changes this function only\n"

gated = [
 {"id": "VZ-m-h1-flushed-only-when-the-pods-status-was-read", "file": "host.py",
  "describes": "an orphan's line is flushed only when its stop read the pod's status at least once (a stop with no reply at all, action and reads, leaves desiredStatus None: its line waits for the end)",
  "find": FLUSH, "replace": "            if stops[-1][\"desiredStatus\"] is not None:\n                handle.flush()\n"},
 {"id": "VZ-m-b1-a-cap-without-a-zone-counts-at-the-fallback", "file": "budget.py",
  "describes": "hours_left() gives CAP_FALLBACK_H for a cap without a zone (no TypeError): a counted pod with such a cap is counted for 15 h and the guard answers",
  "find": HOURS, "replace": ("    stop = dt.datetime.fromisoformat(cap)\n    if stop.tzinfo is None:\n        return CAP_FALLBACK_H\n"
                              "    hours = (stop - now).total_seconds() / 3600\n    return hours if hours > 0 else CAP_FALLBACK_H\n")},
 {"id": "VZ-m-b2-two-caps-without-a-zone-keep-the-one-read-last", "file": "budget.py",
  "describes": "when both caps of one pod id have no zone, the cap read last is kept (not the later one)",
  "find": LATER, "replace": ("            naive = earlier is not None and dt.datetime.fromisoformat(cap).tzinfo is None and dt.datetime.fromisoformat(earlier).tzinfo is None\n"
                              "            if earlier is None or naive or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier):\n")},
 {"id": "VZ-m-b3-two-caps-without-a-zone-raise-in-caps-by-pod-id", "file": "budget.py",
  "describes": "the stricter rule nobody chose: two caps of one pod id that both have no zone raise TypeError in caps_by_pod_id() (so a stopped pod refuses too)",
  "find": LATER, "replace": ("            if earlier is not None and dt.datetime.fromisoformat(cap).tzinfo is None and dt.datetime.fromisoformat(earlier).tzinfo is None:\n"
                              "                raise TypeError(\"two caps without a zone\")\n" + LATER)},
 {"id": "VZ-m-b5-a-stopped-pods-cap-is-set-against-the-clock-too", "file": "budget.py",
  "describes": "projection() calls hours_left() before it asks whether the pod counts, so a STOPPED pod whose cap has no zone raises too",
  "find": COUNT, "replace": ("        hours = hours_left(caps.get(p.get(\"id\")), now)\n"
                              "        if not counts_as_running(p.get(\"desiredStatus\")):\n            continue\n")},
 {"id": "VZ-m-d1-a-made-up-figure-in-host-pys-sentence-on-the-two-routes", "file": "host.py",
  "describes": "a made-up amount (12.34 USD; not a figure of the account) in host.py's docstring sentence on REST v2's two routes",
  "find": HOST_SENT, "replace": "28 Nov 2026, 12.34 USD then): it is the fallback if GraphQL stops working, and the kit does not call it.\n"},
 {"id": "VZ-m-d2-a-made-up-figure-in-account-pys-sentence-on-the-route", "file": "account.py",
  "describes": "a made-up amount (12.34 USD; not a figure of the account) in account.py's docstring sentence on REST v2's balance route",
  "find": ACCT_SENT, "replace": "balance stays on GraphQL (R-91; REST v2's GET /v2/billing/balance, measured on 28 Nov 2026 at 12.34 USD, is the fallback and is\n"},
]
rules = [
 {"id": "VZ-m-r1-a-too-large-cap-x-price-answers-false", "file": "rules_78b.py",
  "describes": "a cap x price too large for the cents answers False (not allowed) and does not raise Refused; a too-large balance still raises Refused",
  "find": NEED, "replace": ("        try:\n            need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n"
                             "        except InvalidOperation:\n            return False\n")},
 {"id": "VZ-m-r2-the-cents-hold-one-digit-more-so-1e26-answers", "file": "rules_78b.py",
  "describes": "the two cent lines run under a decimal context of 29 digits, so the too-large refusal starts at 1e27 and 1e26 answers",
  "find": TRY, "replace": ("    from decimal import localcontext\n    try:\n        with localcontext() as wider:\n            wider.prec = 29\n"
                            "            free = Decimal(repr(cents(finite(free_after_commitments_usd))))\n"
                            "            need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n"
                            "    except InvalidOperation:                 # R-94 (VX-8): a finite number too large for the guard's cents\n")},
 {"id": "VZ-m-r3-an-infinite-cap-x-price-answers-false", "file": "rules_78b.py",
  "describes": "a cap x price that is infinite as a float answers False before the cent arithmetic (the docstring says it raises Refused)",
  "find": IMPORT, "replace": IMPORT + "    if math.isinf(finite(cap_h) * finite(price)):\n        return False\n"},
 {"id": "VZ-m-r5-a-too-large-balance-is-taken-without-its-cents", "file": "rules_78b.py",
  "describes": "the unsafe side: a balance too large for the cents is taken as it is (no rounding), so the guard answers True for it and does not refuse",
  "find": FREE, "replace": ("        try:\n            free = Decimal(repr(cents(finite(free_after_commitments_usd))))\n"
                             "        except InvalidOperation:\n            free = Decimal(repr(finite(free_after_commitments_usd)))\n")},
]
RAISE = "        raise Refused(\"a balance, cap or price is too large for the guard's cent arithmetic\") from None\n"
rules += [
 {"id": "VZ-m-r7-the-too-large-refusal-has-the-not-finite-text", "file": "rules_78b.py",
  "describes": "the too-large refusal is raised with finite()'s text (a required field is missing or not finite), so the caller cannot tell the two refusals apart",
  "find": RAISE, "replace": "        raise Refused(\"a required field is missing or not finite\") from None\n"},
 {"id": "VZ-m-r8-a-too-large-negative-cap-x-price-answers-true", "file": "rules_78b.py",
  "describes": "the unsafe side: a cap x price too large for the cents and below 0 answers True (allowed) and does not refuse",
  "find": NEED, "replace": ("        try:\n            need = Decimal(repr(cents(finite(cap_h) * finite(price))))\n"
                             "        except InvalidOperation:\n            if finite(cap_h) * finite(price) < 0:\n                return True\n            raise\n")},
]
known = []
for name in ("gated", "rules", "runner", "scorer"):
    for m in json.loads((kit / "tests" / f"mutation_spec_{name}_78b.json").read_text())["mutants"]:
        known.append(("kit " + name, m))
for rel in ("reports/rp-verify3-reverify-scratch/vx-gated.json", "reports/rp-verify3-reverify-scratch/vx-rules.json",
            "reports/rp-verify3-reverify-scratch/vx-rules2.json", "reports/rp-verify5-scratch/vy-gated.json",
            "reports/rp-verify5-scratch/vy-rules.json"):
    p = b / rel
    if p.exists():
        for m in json.loads(p.read_text())["mutants"]:
            known.append((rel.split("/")[-1], m))
texts = {(m["file"], m["find"], m["replace"]) for _, m in known}
mutated = {}
for src, m in known:
    body = (kit / m["file"]).read_text()
    if body.count(m["find"]) == 1:
        mutated.setdefault((m["file"], body.replace(m["find"], m["replace"])), []).append((src, m["id"]))
problems = []
for mine in (gated, rules):
    for m in mine:
        body = (kit / m["file"]).read_text()
        n = body.count(m["find"])
        if n != 1:
            problems.append((m["id"], f"find occurs {n} times")); continue
        new = body.replace(m["find"], m["replace"])
        if new == body:
            problems.append((m["id"], "no-op"))
        try:
            compile(new, m["file"], "exec")
        except SyntaxError as exc:
            problems.append((m["id"], f"does not compile: {exc}"))
        if (m["file"], m["find"], m["replace"]) in texts:
            problems.append((m["id"], "same texts as a known mutant"))
        if (m["file"], new) in mutated:
            problems.append((m["id"], f"same mutated bytes as {mutated[(m['file'], new)]}"))
(out / "vz-gated.json").write_text(json.dumps({"kind": "the round-6 re-verifier's own mutants (gated command)", "mutants": gated}, indent=1) + "\n")
(out / "vz-rules.json").write_text(json.dumps({"kind": "the round-6 re-verifier's own mutants (rules command)", "mutants": rules}, indent=1) + "\n")
print("known mutants compared:", len(known), "| mine:", len(gated), "gated,", len(rules), "rules | problems:", problems)
