"""VX-8 probe: launch_allowed and its neighbours on finite numbers of 1e25 and more, on the kit's file and on the file
as it was before this round. Read only.   PY -B probe_vx8.py KIT BEFORE_DIR"""
import importlib.util, json, pathlib, sys
out = {}
for tag, folder in (("round5", sys.argv[1]), ("round4", sys.argv[2])):
    kit = pathlib.Path(sys.argv[1])           # stage1_rules and the other imports come from the kit in both cases
    sys.path.insert(0, str(kit))
    spec = importlib.util.spec_from_file_location("rules_probe_" + tag, pathlib.Path(folder) / "rules_78b.py")
    R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

    def got(call):
        try:
            return repr(call())
        except Exception as exc:
            return type(exc).__name__ + (": " + str(exc)[:70] if isinstance(exc, R.Refused) else "")
    rows = {}
    for v in (1e24, 1e25, 9.9e25, 1e26, 1e30, 10 ** 308, -1e26, float("1e308")):
        rows[repr(v)[:12]] = {"balance": got(lambda: R.launch_allowed(v, 1)), "cap": got(lambda: R.launch_allowed(44.85, v)),
                              "price": got(lambda: R.launch_allowed(44.85, 21.0, price=v)),
                              "cents": got(lambda: R.cents(v)), "guard_usd": got(lambda: R.guard_usd(v)),
                              "price_allowed": got(lambda: R.price_allowed(v)), "free_space_ok": got(lambda: R.free_space_ok(v)),
                              "finite": got(lambda: R.finite(v)), "plan_for_sigma": got(lambda: R.plan_for_sigma(v))}
    rows["nan balance"] = got(lambda: R.launch_allowed(float("nan"), 1))
    rows["usual"] = [got(lambda: R.launch_allowed(44.85, 21.0)), got(lambda: R.launch_allowed(44.84, 21.0))]
    out[tag] = rows
print(json.dumps(out, indent=1))
