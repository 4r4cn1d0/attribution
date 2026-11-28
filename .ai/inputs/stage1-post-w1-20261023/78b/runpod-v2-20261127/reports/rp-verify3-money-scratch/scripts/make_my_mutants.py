"""The verifier's own mutants (rp-verify3-money). Each find text must occur exactly once; each mutated file must compile."""
import json
import pathlib
import sys

S = pathlib.Path(__file__).resolve().parents[1]
KIT = S / "c" / "runkit" / "stage1-78b"
M = [
 {"id": "VH1", "file": "host.py", "describes": "the price guard's exit text says 'stop confirmed: True' whatever the stop gave",
  "find": "                         f\"stop confirmed: {result['confirmed']}\")\n",
  "replace": "                         f\"stop confirmed: True\")\n"},
 {"id": "VH2", "file": "host.py", "describes": "price-guard-stop.json is written only when the stop is confirmed",
  "find": "        save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n",
  "replace": "        if result[\"confirmed\"]:\n            save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n"},
 {"id": "VH3", "file": "host.py", "describes": "after a failed create reply the listing is read once, not three times",
  "find": "        for _ in range(3):                       # review fix 11",
  "replace": "        for _ in range(1):                       # review fix 11"},
 {"id": "VH4", "file": "host.py", "describes": "no wait before each look for the pod after a failed create reply",
  "find": "            SLEEP(20)\n", "replace": "            pass\n"},
 {"id": "VH15", "file": "host.py", "describes": "stops_text says 'it was stopped' for zero pods",
  "find": "    lead = \"it was stopped\" if stops and confirmed == len(stops) else",
  "replace": "    lead = \"it was stopped\" if confirmed == len(stops) else"},
 {"id": "VH23", "file": "host.py", "describes": "a create whose reply failed and whose pod was found and stopped exits with 'pod creation failed'",
  "find": "                raise SystemExit(\"the create reply failed but the pod exists: \" + stops_text(stops))\n",
  "replace": "                break\n"},
 {"id": "VH24", "file": "host.py", "describes": "the price guard does not stop a pod whose price is above the limit when the reply's status is not RUNNING",
  "find": "    if not price_allowed(price):        # [D20]",
  "replace": "    if not price_allowed(price) and created[\"desiredStatus\"] == \"RUNNING\":        # [D20]"},
 {"id": "VH25", "file": "host.py", "describes": "the orphan check leaves a pod of the host's name alone when its status is ERROR",
  "find": "    return [p for p in list_pods() if p.get(\"name\") == name_of(host)]\n",
  "replace": "    return [p for p in list_pods() if p.get(\"name\") == name_of(host) and p.get(\"desiredStatus\") != \"ERROR\"]\n"},
 {"id": "VH26", "file": "host.py", "describes": "the orphan check leaves a pod of the host's name alone when its status is PROVISIONING",
  "find": "    return [p for p in list_pods() if p.get(\"name\") == name_of(host)]\n",
  "replace": "    return [p for p in list_pods() if p.get(\"name\") == name_of(host) and p.get(\"desiredStatus\") != \"PROVISIONING\"]\n"},
 {"id": "VH27", "file": "host.py", "describes": "the name suffix does not move when no stop was confirmed",
  "find": "    suffix_file.write_text(f\"-r{number}\\n\")\n",
  "replace": "    if any(s.get(\"confirmed\") for s in stops):\n        suffix_file.write_text(f\"-r{number}\\n\")\n"},
 {"id": "VB2", "file": "budget.py", "describes": "the guard refuses when the balance left is exactly the reserve",
  "find": "        ok = proj[\"free_after_commitments_usd\"] - need >= RESERVE_USD\n",
  "replace": "        ok = proj[\"free_after_commitments_usd\"] - need > RESERVE_USD\n"},
 {"id": "VB3", "file": "budget.py", "describes": "a refused check writes no budget-checks.jsonl line",
  "find": "        with open(HERE / \"budget-checks.jsonl\", \"a\") as f:\n            f.write(json.dumps(proj) + \"\\n\")\n",
  "replace": "        if ok:\n            with open(HERE / \"budget-checks.jsonl\", \"a\") as f:\n                f.write(json.dumps(proj) + \"\\n\")\n"},
 {"id": "VB5", "file": "budget.py", "describes": "a counted pod priced above $10/h counts at $10/h only",
  "find": "            return price\n", "replace": "            return min(price, MAX_PRICE)\n"},
 {"id": "VB6", "file": "budget.py", "describes": "a counted pod priced under $1.85/h... a pod with a price counts at the planning price when that is lower",
  "find": "            return price\n", "replace": "            return min(price, PLANNING_PRICE)\n"},
 {"id": "VB7", "file": "budget.py", "describes": "a listed pod that also has a create intent (no pod.json yet) is counted once: the intent is dropped when any pod is listed under a counted status",
  "find": "    running += pending_intents(now)\n",
  "replace": "    running += [] if running else pending_intents(now)\n"},
 {"id": "VA1", "file": "account.py", "describes": "account.py exits 0 on a listing that is not complete",
  "find": "if not listed:\n    raise SystemExit(", "replace": "if False:\n    raise SystemExit("},
 {"id": "VR2", "file": "rules_78b.py", "describes": "rules_78b.price_allowed allows a price of exactly 0",
  "find": "        return 0 < finite(price) <= MAX_PRICE_USD\n", "replace": "        return 0 <= finite(price) <= MAX_PRICE_USD\n"},
 {"id": "VH28", "file": "host.py", "describes": "a listing that failed or is not complete exits 3 (the guard's own refusal code, which the guard-off decision goes past)",
  "find": "        raise SystemExit(f\"cannot list pods ({status})\")\n", "replace": "        sys.exit(3)\n"},
 {"id": "VH29", "file": "host.py", "describes": "a page that says hasNextPage true without a cursor ends the listing as if it were whole",
  "find": "        if not page[\"hasNextPage\"]:\n", "replace": "        if not page[\"hasNextPage\"] or not page.get(\"nextCursor\"):\n"},
 {"id": "VH30", "file": "host.py", "describes": "the orphan exit of a create says how many stops were ASKED, not confirmed: every stop whose action was accepted counts",
  "find": "    confirmed = sum(1 for stop in stops if stop.get(\"confirmed\") is True)\n",
  "replace": "    confirmed = sum(1 for stop in stops if stop.get(\"confirmed\") is True or stop.get(\"status\") == 200)\n"},
 {"id": "VR3", "file": "rules_78b.py", "describes": "rules_78b.price_allowed allows a negative price (only 0 is refused)",
  "find": "        return 0 < finite(price) <= MAX_PRICE_USD\n", "replace": "        return 0 != finite(price) <= MAX_PRICE_USD\n"},
]
for m in M:
    text = (KIT / m["file"]).read_text()
    n = text.count(m["find"])
    assert n == 1, (m["id"], n)
    compile(text.replace(m["find"], m["replace"]), m["file"], "exec")
out = S / "out" / "my-mutants.json"
out.write_text(json.dumps({"mutants": M}, indent=1) + "\n")
print(len(M), "mutants ->", out)
