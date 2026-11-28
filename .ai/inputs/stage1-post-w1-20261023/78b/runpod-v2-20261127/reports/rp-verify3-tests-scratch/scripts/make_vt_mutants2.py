"""Verifier 3's second batch (the same checks as make_vt_mutants.py)."""
import json, pathlib, sys
kit = pathlib.Path(sys.argv[1]); out = pathlib.Path(sys.argv[2])
G = []
def g(mid, file, describes, find, replace):
    G.append({"id": "VT3-m-" + mid, "describes": describes, "file": file, "find": find, "replace": replace})
g("a19-extend-cap-writes-the-new-stop-under-another-key", "host.py",
  "host.py extend-cap writes cap-override.json without stop_at_utc (the key budget.py reads): the extension is "
  "acknowledged by the pod but the budget counts the pod to its first cap only",
  "\"stop_at_utc\": line[\"stop_at_utc\"], \"added_hours\": round(added_h, 4),",
  "\"stop_utc\": line[\"stop_at_utc\"], \"added_hours\": round(added_h, 4),")
g("a21-pod-json-cap-is-the-create-time", "host.py",
  "pod.json's cap_stop_utc is the time of the create, not the stop timer's cap (the budget then reads a cap that has "
  "passed: 15 h, whatever the pod's cap is)",
  "\"created_utc\": now(), \"cap_stop_utc\": settings[\"cap_stop_utc\"]}",
  "\"created_utc\": now(), \"cap_stop_utc\": now()}")
g("a22-intent-cap-is-the-create-time", "host.py",
  "create-intent.json's cap_stop_utc is the time of the create, not the stop timer's cap (the intent counts 0 h)",
  "\"cap_stop_utc\": settings[\"cap_stop_utc\"], \"cap_hours\": cap_hours,",
  "\"cap_stop_utc\": now(), \"cap_hours\": cap_hours,")
g("a26-price-guard-stop-recorded-only-when-confirmed", "host.py",
  "price-guard-stop.json is written only when the guard's stop was confirmed",
  "        save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n",
  "        if result[\"confirmed\"]:\n            save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n")
g("b06-a-stop-action-without-a-reply-ends-the-tries", "host.py",
  "a stop action that got no reply (status 0) ends the tries as if it was accepted",
  "        if status in (200, 201, 204):\n            break\n        SLEEP(min(60, 5 * 2 ** attempt))\n",
  "        if status in (200, 201, 204, 0):\n            break\n        SLEEP(min(60, 5 * 2 ** attempt))\n")
first = {(m["file"], m["find"], m["replace"]) for m in json.loads((out / "vt-gated.json").read_text())["mutants"]}
existing = [m for n in ("gated", "rules", "runner", "scorer")
            for m in json.loads((kit / "tests" / f"mutation_spec_{n}_78b.json").read_text())["mutants"]]
problems = []
for m in G:
    text = (kit / m["file"]).read_text(encoding="utf-8")
    if text.count(m["find"]) != 1:
        problems.append(f"{m['id']}: find text occurs {text.count(m['find'])} times"); continue
    mutated = text.replace(m["find"], m["replace"])
    compile(mutated, m["file"], "exec")
    if (m["file"], m["find"], m["replace"]) in first:
        problems.append(f"{m['id']}: in the first batch")
    for e in existing:
        if e["file"] == m["file"] and ((e["find"], e["replace"]) == (m["find"], m["replace"]) or
                                       (text.count(e["find"]) == 1 and text.replace(e["find"], e["replace"]) == mutated)):
            problems.append(f"{m['id']}: equals {e['id']}")
(out / "vt-gated2.json").write_text(json.dumps({"kind": "verifier 3 mutants, second batch", "mutants": G}, indent=1) + "\n")
print(json.dumps({"gated2": len(G), "problems": problems}))
sys.exit(1 if problems else 0)
