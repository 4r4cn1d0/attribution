"""Observations beside the six items (none is in the R-91/R-92 diff unless said): budget.py check's arguments; the same
pod id recorded in two kit folders; a pod listed twice; a NaN balance; what a huge price does to the guard."""
import contextlib
import datetime as real_dt
import io
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as c
from probe_budget import hold_clock, at, write, NOW

OUT = c.S / "out" / "probe-misc.json"
H = c.HOST
rows = []


def check(budget, *argv):
    sys.argv = ["budget.py", *argv]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            code = budget.main()
        except SystemExit as exc:
            code = "SystemExit " + repr(exc.code)
        except BaseException as exc:      # noqa: BLE001
            code = "RAISES " + type(exc).__name__
    text = out.getvalue().strip()
    return code, (json.loads(text) if text.startswith("{") and "allowed" in text else text[:60])


kit = c.new_kit("misc")
host, budget = c.load(kit)
hold_clock(budget)
c.Fake(pods=[c.pod("r", "a-running-pod", "RUNNING", cost=2.19)], balance=50.0).install(host)
for argv in (["check", "8.5", "1.85"], ["check", "8.5"], ["check"], [], ["check", "nan", "1.85"], ["check", "inf", "1.85"],
             ["check", "-100", "1.85"], ["check", "8.5", "-1.85"], ["check", "abc", "1.85"], ["check", "8.5", "1.85", "extra"],
             ["chek", "8.5", "1.85"]):
    code, printed = check(budget, *argv)
    rows.append({"case": "budget.py " + " ".join(argv), "exit": code, "printed": printed})
# the same pod id in two kit folders, with different caps
for first_cap, second_cap in ((2.0, 9.0), (9.0, 2.0)):
    kit = c.new_kit("misc")
    host, budget = c.load(kit)
    hold_clock(budget)
    write(kit.parent / "family-probe-aaa" / "hosts" / "h" / "pod.json", {"id": "dup", "cap_stop_utc": at(first_cap)})
    write(kit.parent / "family-probe-zzz" / "hosts" / "h" / "pod.json", {"id": "dup", "cap_stop_utc": at(second_cap)})
    c.Fake(pods=[c.pod("dup", "a-pod", "RUNNING", cost=2.0)], balance=500.0).install(host)
    row = budget.projection()["running"][0]
    rows.append({"case": f"the same pod id in family-probe-aaa (cap {first_cap} h) and family-probe-zzz (cap {second_cap} h)",
                 "hours_counted": row["hours_left_upper"]})
# a pod listed twice (on two pages)
kit = c.new_kit("misc")
host, budget = c.load(kit)
hold_clock(budget)
p = c.pod("twice", "a-pod", "RUNNING", cost=2.0)
c.Fake(pods=[p, p], balance=500.0, page_size=1).install(host)
rows.append({"case": "one pod listed on two pages", "rows": len(budget.projection()["running"])})
# a balance that is NaN or Infinity (Python's json reads both), and a price of 1e308
for label, balance in (("NaN", float("nan")), ("Infinity", float("inf")), ("-Infinity", float("-inf"))):
    kit = c.new_kit("misc")
    host, budget = c.load(kit)
    c.Fake(pods=[], balance=balance).install(host)
    code, printed = check(budget, "check", "8.5", "1.85")
    rows.append({"case": f"clientBalance {label}", "exit": code, "printed": printed if isinstance(printed, str) else {k: repr(v) for k, v in printed.items()}})
kit = c.new_kit("misc")
host, budget = c.load(kit)
c.Fake(pods=[c.pod("x", "a-pod", "RUNNING", cost=1e308)], balance=500.0).install(host)
code, printed = check(budget, "check", "8.5", "1.85")
rows.append({"case": "a listed pod with cost 1e308", "exit": code, "printed": {k: repr(v) for k, v in printed.items()} if isinstance(printed, dict) else printed,
             "log_line": (kit / "budget-checks.jsonl").read_text().strip()[-120:]})
OUT.write_text(json.dumps(rows, indent=1) + "\n")
for r in rows:
    print(r)
