"""Read-only: over the kit folders beside the real working copies (the main checkout's tmp/), read ONLY pod.json's id
and cap_stop_utc and cap-override.json's stop_at_utc, and say whether the round-4 comparison in
budget.caps_by_pod_id() (R-93, VM-8) can raise on them. Prints counts only. Skips stage1-olmo* (the first brief:
never open tmp/stage1-olmo/) and every folder whose name holds 'heldout'."""
import collections, datetime as dt, json, pathlib, sys
tmp = pathlib.Path(sys.argv[1])
GLOB = ("family-probe-*", "gate-b-olmo*", "stage1-olmo*")
folders = sorted({p for g in GLOB for p in tmp.glob(g) if p.is_dir()})
skipped = [p for p in folders if p.name.startswith("stage1-olmo") or "heldout" in p.name]
folders = [p for p in folders if p not in skipped]
seen = collections.defaultdict(list); n = naive = bad = nocap = noid = zform = overrides = 0
for kit in folders:
    for p in (kit / "hosts").glob("*/pod.json"):
        n += 1
        rec = json.loads(p.read_text())
        pid, cap = rec.get("id"), rec.get("cap_stop_utc")
        if not pid: noid += 1
        if not cap: nocap += 1
        if not (pid and cap): continue
        try:
            t = dt.datetime.fromisoformat(cap)
            naive += t.tzinfo is None; zform += cap.endswith("Z")
        except (ValueError, TypeError):
            bad += 1; t = None
        o = p.parent / "cap-override.json"
        if o.exists(): overrides += 1
        seen[pid].append((kit.name, t))
dups = {k: v for k, v in seen.items() if len(v) > 1}
dup_folders = {k: v for k, v in dups.items() if len({name for name, _ in v}) > 1}
would_raise = 0
for k, v in dup_folders.items():
    kinds = {None if t is None else (t.tzinfo is None) for _, t in v}
    would_raise += len(kinds) > 1 or None in kinds
print(json.dumps({"kit_folders_read": len(folders), "kit_folders_skipped": len(skipped), "pod_json": n, "without_id": noid,
                  "without_cap": nocap, "cap_not_iso": bad, "cap_without_zone": naive, "cap_z_form": zform,
                  "cap_overrides": overrides, "ids_in_more_than_one_record": len(dups),
                  "ids_in_more_than_one_kit_folder": len(dup_folders), "dup_ids_where_the_comparison_would_raise": would_raise}))
