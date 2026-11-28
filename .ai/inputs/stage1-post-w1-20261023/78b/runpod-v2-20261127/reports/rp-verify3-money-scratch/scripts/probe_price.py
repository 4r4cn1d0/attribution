"""Item 1: one rule for what a price is, across host.price_allowed, budget.counted_price and rules_78b.price_allowed;
and what each value does end to end (a create whose reply carries it; a listed RUNNING pod that carries it)."""
import json
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as c

OUT = c.S / "out" / "probe-price.json"
VALUES = [("None", None), ("True", True), ("False", False), ("'2.19'", "2.19"), ("''", ""), ("NaN", float("nan")),
          ("+inf", float("inf")), ("-inf", float("-inf")), ("10**400", 10 ** 400), ("-10**400", -10 ** 400),
          ("10**308 (int)", 10 ** 308), ("1e308", 1e308), ("0", 0), ("0.0", 0.0), ("-0.0", -0.0), ("-0.01", -0.01),
          ("-1", -1), ("5e-324", 5e-324), ("1e-12", 1e-12), ("0.0003", 0.0003), ("0.00034", 0.00034), ("0.01", 0.01),
          ("1.79", 1.79), ("1.85", 1.85), ("2.19", 2.19), ("2 (int)", 2), ("10 (int)", 10), ("10.0", 10.0),
          ("10.000000000000002", 10.000000000000002), ("10.01", 10.01), ("11 (int)", 11), ("[2.19]", [2.19]),
          ("{'usd': 2.19}", {"usd": 2.19})]


def call(fn, value):
    try:
        return fn(value)
    except BaseException as exc:      # noqa: BLE001 - a raise is a result here
        return "RAISES " + type(exc).__name__


def main() -> int:
    cases = c.Cases("probe_price")
    kit = c.new_kit("price")
    host, budget = c.load(kit)
    import rules_78b as r78
    assert pathlib.Path(r78.__file__).parent == kit
    table = []
    for label, value in VALUES:
        h, b, r = call(host.price_allowed, value), call(budget.counted_price, value), call(r78.price_allowed, value)
        # by hand: a price is a finite int/float (no bool) above 0; allowed when also at most 10
        try:
            is_price = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0
        except OverflowError:
            is_price = False
        want_allowed = bool(is_price and value <= 10.0)
        want_counted = value if is_price else 10.0
        row = {"value": label, "host.price_allowed": h, "budget.counted_price": repr(b), "rules_78b.price_allowed": r,
               "by_hand_is_price": is_price, "by_hand_allowed": want_allowed}
        table.append(row)
        cases.check(f"host.price_allowed({label})", h is want_allowed, f"got {h!r}, by hand {want_allowed}")
        cases.check(f"budget.counted_price({label})", b == want_counted and type(b) is type(want_counted),
                    f"got {b!r}, by hand {want_counted!r}")
        cases.check(f"rules_78b.price_allowed({label})", r is want_allowed, f"got {r!r}, by hand {want_allowed}")
        # the shared rule: the guard allows exactly the values the budget counts as they are and that are <= 10
        counted_as_itself = isinstance(b, (int, float)) and not isinstance(b, bool) and b is value
        cases.check(f"host guard and budget agree on {label}", h == (counted_as_itself and value <= 10.0),
                    f"allowed {h!r}, counted {b!r}")
        cases.check(f"host and rules_78b agree on {label}", h is r, f"host {h!r}, rules_78b {r!r}")
    # end to end 1: a listed RUNNING pod without a recorded cap that carries the value: 15 h at the counted price
    for label, value in VALUES:
        kit = c.new_kit("price")
        host, budget = c.load(kit)
        fake = c.Fake(pods=[c.pod("pod-x", "someone-elses-pod", "RUNNING", cost=value)], balance=1000.0).install(host)
        try:
            proj = budget.projection()
            row = proj["running"][0]
            got = row["committed_usd"]
        except BaseException as exc:      # noqa: BLE001
            got = "RAISES " + type(exc).__name__
        try:
            is_price = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0
        except OverflowError:
            is_price = False
        want = round(15.0 * (value if is_price else 10.0), 2)
        cases.check(f"budget counts a RUNNING pod with cost {label}", got == want, f"committed {got!r}, by hand {want!r}")
        cases.check(f"a RUNNING pod with cost {label} never counts at $0.00", isinstance(got, (int, float)) and got > 0,
                    f"committed {got!r}")
        table.append({"value": label, "budget_committed_usd_15h": repr(got)})
    # end to end 2: a create whose 201 reply carries the value: stopped at once unless it is an allowed price
    for label, value in VALUES:
        kit = c.new_kit("price")
        host, budget = c.load(kit)

        def reply(fake, body, value=value):
            p = c.pod("pod-new", body["name"], "PROVISIONING", cost=value)
            fake.pods.append(p)
            return 201, p
        fake = c.Fake(create_reply=reply).install(host)
        c.timer_settings(host, {})
        try:
            is_price = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0
        except OverflowError:
            is_price = False
        want_allowed = bool(is_price and value <= 10.0)
        try:
            host.create(c.HOST)
            exit_text = None
        except SystemExit as exc:
            exit_text = str(exc.code)
        except BaseException as exc:      # noqa: BLE001
            exit_text = "RAISES " + type(exc).__name__ + ": " + str(exc)[:120]
        stopped = fake.find("pod-new")["status"] == "EXITED"
        guard_file = (kit / "hosts" / c.HOST / "price-guard-stop.json").exists()
        cases.check(f"create with reply cost {label}: stopped at once iff not an allowed price",
                    stopped == (not want_allowed) and guard_file == (not want_allowed) and (exit_text is None) == want_allowed,
                    f"stopped {stopped}, price-guard-stop.json {guard_file}, exit {exit_text!r}")
        if not want_allowed:
            cases.check(f"create with reply cost {label}: the calls are list, create, action, read",
                        fake.kinds == ["list", "create", "action", "read"], repr(fake.kinds))
        table.append({"value": label, "create_stopped": stopped, "create_exit": exit_text})
    import os
    (c.S / "out" / ("probe-price-table" + ("-teeth-" + os.environ["VM_TEETH"] if os.environ.get("VM_TEETH") else "") + ".json")).write_text(json.dumps(table, indent=1, default=repr) + "\n")
    for row in table[:len(VALUES)]:
        print(row)
    return cases.done(OUT)


if __name__ == "__main__":
    sys.exit(main())
