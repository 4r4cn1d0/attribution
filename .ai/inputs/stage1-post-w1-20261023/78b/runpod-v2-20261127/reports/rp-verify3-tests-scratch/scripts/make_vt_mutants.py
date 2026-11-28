"""Builds verifier 3's two spec files (the kit's spec form) and checks each mutant: its find text occurs exactly once
in the kit copy's file, the mutated file compiles, and neither its (find, replace) pair nor its mutated file text
equals a mutant of the kit's four specs."""
import json, pathlib, sys

kit = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
G, R = [], []


def g(mid, file, describes, find, replace):
    G.append({"id": "VT3-m-" + mid, "describes": describes, "file": file, "find": find, "replace": replace})


def r(mid, file, describes, find, replace):
    R.append({"id": "VT3-m-" + mid, "describes": describes, "file": file, "find": find, "replace": replace})


# ---- A. R-92 (round 3) rules ---------------------------------------------------------------------------------------
g("a01-float-zero-is-an-allowed-price", "host.py",
  "price_allowed refuses the integer 0 but allows a float zero (0.0, -0.0: what a JSON reply would hold)",
  "                and price > 0 and price <= MAX_PRICE)\n",
  "                and (price > 0 or (isinstance(price, float) and price == 0)) and price <= MAX_PRICE)\n")
g("a02-create-guard-skips-a-price-not-above-zero", "host.py",
  "price_allowed is right, but the guard at create does not stop a pod whose price is 0 or negative",
  "    if not price_allowed(price):        # [D20]",
  "    if not price_allowed(price) and not (type(price) in (int, float) and -1e9 < price <= 0):        # [D20]")
g("a03-price-guard-exit-always-says-stop-confirmed", "host.py",
  "the price guard's exit text says 'stop confirmed: True' whatever the stop's result was",
  "                         f\"stop confirmed: {result['confirmed']}\")\n",
  "                         \"stop confirmed: True\")\n")
g("a04-stops-text-counts-any-truthy-confirmed", "host.py",
  "stops_text counts a stop as confirmed when its 'confirmed' is any truthy value, not only True",
  "    confirmed = sum(1 for stop in stops if stop.get(\"confirmed\") is True)\n",
  "    confirmed = sum(1 for stop in stops if stop.get(\"confirmed\"))\n")
g("a05-stops-text-no-stop-is-it-was-stopped", "host.py",
  "stops_text says 'it was stopped' for an empty list of stops (0 of 0)",
  "    lead = \"it was stopped\" if stops and confirmed == len(stops) else \"NOT every stop is confirmed\"\n",
  "    lead = \"it was stopped\" if confirmed == len(stops) else \"NOT every stop is confirmed\"\n")
g("a06-stops-text-one-confirmed-is-it-was-stopped", "host.py",
  "stops_text says 'it was stopped' as soon as ONE stop is confirmed",
  "    lead = \"it was stopped\" if stops and confirmed == len(stops) else \"NOT every stop is confirmed\"\n",
  "    lead = \"it was stopped\" if stops and confirmed >= 1 else \"NOT every stop is confirmed\"\n")
g("a07-orphan-returns-only-the-confirmed-stops", "host.py",
  "orphan() returns only the stops that were confirmed (the exits then count 'N of N')",
  "    suffix_file.write_text(f\"-r{number}\\n\")\n    return stops\n",
  "    suffix_file.write_text(f\"-r{number}\\n\")\n    return [stop for stop in stops if stop.get(\"confirmed\")]\n")
g("a08-orphans-jsonl-holds-the-first-stops-result", "host.py",
  "every line of orphans.jsonl holds the FIRST pod's stop result",
  "                                     \"stop\": stops[-1]}) + \"\\n\")\n",
  "                                     \"stop\": stops[0]}) + \"\\n\")\n")
g("a09-create-finds-its-pod-at-the-first-look-only", "host.py",
  "a create whose reply failed lists the pods three times but takes a pod only from the FIRST look (a pod that shows "
  "40 or 60 s after the reply is not stopped)",
  "            found = named_pods(host)\n            if found:\n",
  "            found = [p for p in named_pods(host) if _ == 0]\n            if found:\n")
g("a10-earlier-attempt-archived-before-the-listing", "host.py",
  "reconcile archives the earlier attempt's records BEFORE the listing (a listing that fails then leaves no intent "
  "for the budget to count)",
  "    found = named_pods(host)\n    if found:                                    # review fixes 11 and 19",
  "    archive_attempt(root)\n    found = named_pods(host)\n    if found:                                    # review fixes 11 and 19")
g("a11-earlier-attempt-never-archived", "host.py",
  "archive_attempt renames nothing (the earlier attempt's records are overwritten by the next create)",
  "    for name in (\"create-intent.json\", \"create-result.json\", \"timer-settings.json\"):\n",
  "    for name in ():\n")
g("a12-intent-cap-above-fifteen-hours-counts-fifteen", "budget.py",
  "a create intent whose cap is more than 15 h ahead counts for 15 h only",
  "            hours = hours if hours > 0 else 0.0\n",
  "            hours = min(hours, CAP_FALLBACK_H) if hours > 0 else 0.0\n")
g("a13-override-of-another-kit-ignored", "budget.py",
  "a cap-override.json is read in this kit's own folder only (an extended pod of a kit beside this one counts to its "
  "first cap)",
  "            if override.exists():\n",
  "            if override.exists() and kit == HERE.resolve():\n")
g("a14-check-ignores-its-price-argument", "budget.py",
  "budget.py check HOURS PRICE counts the new pod at the planning price, whatever PRICE is",
  "        need = hours * price\n",
  "        need = hours * PLANNING_PRICE\n")
g("a15-budget-lock-is-shared-not-exclusive", "budget.py",
  "budget.lock() takes a shared lock (two launches can both hold it and both pass on the same free balance)",
  "        fcntl.flock(handle, fcntl.LOCK_EX)\n",
  "        fcntl.flock(handle, fcntl.LOCK_SH)\n")
g("a16-only-a-json-decode-error-is-no-reply", "host.py",
  "of the ValueErrors only json.JSONDecodeError is 'no reply' (a 200 body that is not UTF-8 is a traceback)",
  "    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as exc:\n",
  "    except (urllib.error.URLError, http.client.HTTPException, OSError, json.JSONDecodeError) as exc:\n")
g("a17-a-200-body-that-is-not-json-is-a-200-without-a-body", "host.py",
  "a 2xx reply whose body is not JSON keeps its status with no body (a stop action is then taken as accepted)",
  "            return response.status, (json.loads(body) if body else None)\n",
  "            try:\n                return response.status, (json.loads(body) if body else None)\n"
  "            except ValueError:\n                return response.status, None\n")
g("a18-pod-json-only-after-the-price-guard", "host.py",
  "pod.json is written only after the price guard passes (a pod stopped by the guard leaves no record)",
  "    save(root / \"pod.json\", record)\n    # rp-migrate: ignore start (the kit's record keys, not API fields)\n"
  "    price = created[\"costPerHr\"]\n",
  "    # rp-migrate: ignore start (the kit's record keys, not API fields)\n"
  "    price = created[\"costPerHr\"]\n    if price_allowed(price):\n        save(root / \"pod.json\", record)\n")
# ---- B. R-91's money rules -----------------------------------------------------------------------------------------
g("b01-a-stopped-pod-ends-the-count", "budget.py",
  "the first EXITED or TERMINATED pod of the listing ends the count (pods listed after it are left out)",
  "        if not counts_as_running(p.get(\"desiredStatus\")):\n            continue\n",
  "        if not counts_as_running(p.get(\"desiredStatus\")):\n            break\n")
g("b02-a-price-above-the-limit-counts-at-the-limit", "budget.py",
  "a counted pod priced above $10/h counts at $10/h",
  "            return price\n    except OverflowError:",
  "            return min(price, MAX_PRICE)\n    except OverflowError:")
g("b03-only-the-four-named-statuses-count", "budget.py",
  "only PROVISIONING, STARTING, RUNNING and ERROR count (an unknown status and a missing status are left out)",
  "    return not (isinstance(status, str) and status in NOT_RUNNING)\n",
  "    return status in (\"PROVISIONING\", \"STARTING\", \"RUNNING\", \"ERROR\")\n")
g("b04-a-page-without-pods-is-an-empty-page", "host.py",
  "a 200 page whose 'pods' is missing or null is read as a page without pods (an account without pods)",
  "        pods = body.get(\"pods\") if isinstance(body, dict) and not isinstance(body, Failure) else None\n",
  "        pods = (body.get(\"pods\") or []) if isinstance(body, dict) and not isinstance(body, Failure) else None\n")
g("b14-account-shows-a-deleted-pod-as-running", "account.py",
  "account.py's running list leaves out EXITED only (a TERMINATED pod is shown as running)",
  "running = [r for r in rows if budget.counts_as_running(r[\"status\"])] if listed else None\n",
  "running = [r for r in rows if r[\"status\"] != \"EXITED\"] if listed else None\n")
g("b15-this-kits-folder-only-by-the-glob", "budget.py",
  "kit_folders() holds this kit's own folder only when its name matches KITS_GLOB",
  "    folders = {HERE.resolve()}\n",
  "    folders = set()\n")
g("b18-the-reserve-is-not-kept", "budget.py",
  "the check allows a new pod that leaves less than the $6 reserve (down to $0)",
  "        ok = proj[\"free_after_commitments_usd\"] - need >= RESERVE_USD\n",
  "        ok = proj[\"free_after_commitments_usd\"] - need >= 0.0\n")
g("x01-a-second-create-is-not-refused", "host.py",
  "reconcile does not refuse a host that has pod.json already (a second pod can be created for it)",
  "    if (root / \"pod.json\").exists():\n        raise SystemExit(\"a pod was already created for this host; reconcile before creating another\")\n",
  "    if False:\n        raise SystemExit(\"a pod was already created for this host; reconcile before creating another\")\n")
# ---- C. rules_78b.price_allowed (the lead's change after round 3) ----------------------------------------------------
PA = "        return 0 < finite(price) <= MAX_PRICE_USD\n"
r("c01-rules-price-zero-allowed", "rules_78b.py", "rules_78b.price_allowed allows exactly 0 (a negative price is refused)",
  PA, "        return 0 <= finite(price) <= MAX_PRICE_USD\n")
r("c02-rules-negative-price-allowed", "rules_78b.py", "rules_78b.price_allowed allows a negative price (only 0 is refused)",
  PA, "        return 0 != finite(price) <= MAX_PRICE_USD\n")
r("c03-rules-price-not-a-number-allowed", "rules_78b.py",
  "rules_78b.price_allowed allows a price that is not a finite number (None, NaN, text)",
  PA + "    except Refused:\n        return False\n", PA + "    except Refused:\n        return True\n")
r("c04-rules-price-at-the-limit-refused", "rules_78b.py", "rules_78b.price_allowed refuses exactly $10.00/h",
  PA, "        return 0 < finite(price) < MAX_PRICE_USD\n")
r("c05-rules-price-above-the-limit-allowed", "rules_78b.py", "rules_78b.price_allowed has no upper limit",
  PA, "        return 0 < finite(price)\n")

existing = []
for name in ("gated", "rules", "runner", "scorer"):
    for m in json.loads((kit / "tests" / f"mutation_spec_{name}_78b.json").read_text())["mutants"]:
        existing.append((name, m))
texts = {}
problems = []
for spec_name, mine in (("gated", G), ("rules", R)):
    ids = [m["id"] for m in mine]
    assert len(ids) == len(set(ids))
    for m in mine:
        text = texts.setdefault(m["file"], (kit / m["file"]).read_text(encoding="utf-8"))
        n = text.count(m["find"])
        if n != 1:
            problems.append(f"{m['id']}: find text occurs {n} times")
            continue
        mutated = text.replace(m["find"], m["replace"])
        try:
            compile(mutated, m["file"], "exec")
        except SyntaxError as exc:
            problems.append(f"{m['id']}: does not compile: {exc}")
        for name, e in existing:
            if e["file"] != m["file"]:
                continue
            if (e["find"], e["replace"]) == (m["find"], m["replace"]):
                problems.append(f"{m['id']}: the same find and replace as {name}:{e['id']}")
            elif text.count(e["find"]) == 1 and text.replace(e["find"], e["replace"]) == mutated:
                problems.append(f"{m['id']}: the same mutated file as {name}:{e['id']}")
    (out / f"vt-{spec_name}.json").write_text(json.dumps({"kind": "verifier 3 mutants", "mutants": mine}, indent=1) + "\n")
print(json.dumps({"gated": len(G), "rules": len(R), "existing_compared": len(existing), "problems": problems}, indent=1))
sys.exit(1 if problems else 0)
