"""Probe budget.caps_by_pod_id() and projection() before (round 3) and after (round 4) R-93's VM-8 change, on
synthetic kit folders. No network: list_pods and call are replaced. Prints one JSON object."""
import importlib.util, json, pathlib, shutil, sys, datetime as dt
kit_src, before_budget, work = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])

def load(tag, budget_file, records):
    root = work / tag
    if root.exists(): shutil.rmtree(root)
    kit = root / "family-probe-s78-x-0"
    kit.mkdir(parents=True)
    for f in ("stage1_rules.py", "rules_78b.py"):
        (kit / f).write_bytes((kit_src / f).read_bytes())
    (kit / "budget.py").write_bytes(budget_file.read_bytes())
    for folder, host, rec, override in records:
        d = root / folder / "hosts" / host; d.mkdir(parents=True, exist_ok=True)
        (d / "pod.json").write_text(json.dumps(rec))
        if override is not None:
            (d / "cap-override.json").write_text(json.dumps({"stop_at_utc": override}))
    for name in ("stage1_rules", "rules_78b"):
        sys.modules.pop(name, None)
    spec = importlib.util.spec_from_file_location("budget_" + tag.replace("-", "_"), kit / "budget.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def attempt(fn):
    try:
        return fn()
    except Exception as exc:                       # the probe records the class only
        return {"raised": type(exc).__name__}

A, Bf = "family-probe-a", "stage1-olmo-z"          # sort before and after the kit folder
CASES = {
 "two aware caps, later first": [(A, "h", {"id": "p", "cap_stop_utc": "2026-12-01T09:00:00+00:00"}, None), (Bf, "h", {"id": "p", "cap_stop_utc": "2026-12-01T02:00:00+00:00"}, None)],
 "one cap without a zone": [(A, "h", {"id": "p", "cap_stop_utc": "2026-12-01T09:00:00"}, None), (Bf, "h", {"id": "p", "cap_stop_utc": "2026-12-01T02:00:00+00:00"}, None)],
 "one cap that is not a time": [(A, "h", {"id": "p", "cap_stop_utc": "soon"}, None), (Bf, "h", {"id": "p", "cap_stop_utc": "2026-12-01T02:00:00+00:00"}, None)],
 "Z form and +00:00 form": [(A, "h", {"id": "p", "cap_stop_utc": "2026-12-01T09:00:00Z"}, None), (Bf, "h", {"id": "p", "cap_stop_utc": "2026-12-01T02:00:00+00:00"}, None)],
 "another zone, earlier instant, later text": [(A, "h", {"id": "p", "cap_stop_utc": "2026-12-01T09:00:00+00:00"}, None), (Bf, "h", {"id": "p", "cap_stop_utc": "2026-12-01T10:30:00+05:00"}, None)],
 "one record, cap without a zone (no second folder)": [(A, "h", {"id": "p", "cap_stop_utc": "2026-12-01T09:00:00"}, None)],
}
out = {}
for label, records in CASES.items():
    row = {}
    for tag, file in (("before", before_budget), ("after", kit_src / "budget.py")):
        b = load(tag, file, records)
        caps = attempt(b.caps_by_pod_id)
        b.call = lambda *a, **k: {"data": {"myself": {"clientBalance": 100.0, "currentSpendPerHr": 0.0}}}
        res = {}
        for status in ("EXITED", "RUNNING"):
            b.list_pods = lambda status=status: [{"id": "p", "name": "n", "desiredStatus": status, "costPerHr": 2.0}]
            proj = attempt(b.projection)
            res[status] = proj if "raised" in proj else {"committed": proj["committed_upper_usd"],
                                                         "hours": [r["hours_left_upper"] for r in proj["running"]]}
        row[tag] = {"caps": caps, "projection": res}
    out[label] = row
print(json.dumps(out, indent=1))
