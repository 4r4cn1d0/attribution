"""Item 4 (in process, the clock held): budget.projection() counts every pod whose status is not EXITED or TERMINATED
at its full remaining cap (or 15 h) at counted_price; the intents and caps of every kit beside this one; caps above
15 h; cap-override.json. Every expected number is computed here by hand, without budget.py's functions."""
import datetime as real_dt
import json
import math
import pathlib
import sys
import types

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as c

OUT = c.S / "out" / "probe-budget.json"
NOW = real_dt.datetime(2026, 11, 28, 12, 0, 0, tzinfo=real_dt.timezone.utc)
H = c.HOST
ABSENT = ...


def hold_clock(budget):
    class Held(real_dt.datetime):
        @classmethod
        def now(cls, tz=None):
            return NOW if tz is not None else NOW.replace(tzinfo=None)
    budget.dt = types.SimpleNamespace(datetime=Held, timezone=real_dt.timezone, timedelta=real_dt.timedelta)


def at(hours: float, form: str = "+00:00") -> str:
    text = (NOW + real_dt.timedelta(hours=hours)).isoformat(timespec="seconds")
    return text.replace("+00:00", "Z") if form == "Z" else text


def is_price(value) -> bool:
    try:
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value > 0
    except OverflowError:
        return False


def by_hand(pods, caps, intents, balance):
    """pods: v2 pod objects; caps: pod id -> hours ahead (may be negative) or None; intents: (label, hours or None)."""
    rows = []
    for p in pods:
        status = p.get("status")
        if isinstance(status, str) and status in ("EXITED", "TERMINATED"):
            continue
        cap = caps.get(p.get("id")) if isinstance(p.get("id"), str) else None
        hours = cap if cap is not None and cap > 0 else 15.0
        price = p.get("cost") if is_price(p.get("cost")) else 10.0
        rows.append((p.get("name"), price, round(hours, 2), round(hours * price, 2)))
    for label, hours in intents:
        hours = 15.0 if hours is None else max(hours, 0.0)
        rows.append((label, 1.85, round(hours, 2), round(hours * 1.85, 2)))
    committed = round(sum(r[3] for r in rows), 2)
    return rows, committed, round(balance - sum(r[3] for r in rows), 2)


def got_rows(proj):
    return [(r["name"], r["costPerHr"], r["hours_left_upper"], r["committed_usd"]) for r in proj["running"]]


def write(path: pathlib.Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(obj if isinstance(obj, str) else json.dumps(obj))


def main() -> int:
    cases = c.Cases("probe_budget")
    statuses = [("PROVISIONING", "PROVISIONING"), ("STARTING", "STARTING"), ("RUNNING", "RUNNING"), ("ERROR", "ERROR"),
                ("EXITED", "EXITED"), ("TERMINATED", "TERMINATED"), ("SOMETHING_NEW", "SOMETHING_NEW"), ("null", None),
                ("absent", ABSENT), ("exited", "exited"), ("' EXITED'", " EXITED"), ("'EXITED '", "EXITED "), ("''", ""),
                ("Terminated", "Terminated"), ("0", 0), ("False", False), ("['EXITED']", ["EXITED"]),
                ("{'s': 'EXITED'}", {"s": "EXITED"}), ("QUEUED", "QUEUED"), ("STOPPED", "STOPPED"), ("DEAD", "DEAD")]
    prices = [("2.19", 2.19), ("null", None), ("absent", ABSENT), ("0", 0), ("-1", -1), ("NaN", float("nan")),
              ("'2.19'", "2.19"), ("True", True), ("10.01", 10.01), ("10**400", 10 ** 400), ("1.79", 1.79)]
    caps = [("no record", None), ("2 h ahead", 2.0), ("8.5 h ahead", 8.5), ("15.5 h ahead", 15.5), ("20 h ahead", 20.0),
            ("40 h ahead", 40.0), ("100 h ahead", 100.0), ("1 s ago", -1 / 3600), ("at this second", 0.0), ("4 days ago", -96.0)]
    # B1 + B3: each status x price x cap, one pod at a time, with the guard's exact decision
    for s_label, status in statuses:
        for p_label, price in prices:
            for c_label, cap in caps:
                if price not in (2.19, None, 0) and cap not in (None, 2.0, 20.0):
                    continue                                   # the full price list on three caps; three prices on all caps
                kit = c.new_kit("budget")
                host, budget = c.load(kit)
                hold_clock(budget)
                pod = c.pod("pod-1", "attribution-s78-" + H, status, cost=price)
                if status is ABSENT:
                    pod.pop("status", None)
                if price is ABSENT:
                    pod.pop("cost", None)
                if cap is not None:
                    write(kit / "hosts" / H / "pod.json", {"id": "pod-1", "cap_stop_utc": at(cap)})
                fake = c.Fake(pods=[pod, c.pod("stopped", "attribution-probe-sp-ho-canary", "EXITED")], balance=5000.0).install(host)
                want_rows, want_committed, want_free = by_hand([pod], {"pod-1": cap}, [], 5000.0)
                try:
                    proj = budget.projection()
                    got = (got_rows(proj), proj["committed_upper_usd"], proj["free_after_commitments_usd"])
                except BaseException as exc:      # noqa: BLE001
                    got = "RAISES " + type(exc).__name__
                cases.check(f"B1 status {s_label}, cost {p_label}, cap {c_label}", got == (want_rows, want_committed, want_free),
                            f"got {got!r}; by hand {(want_rows, want_committed, want_free)!r}")
    # B4: cap-override.json against a recorded cap 2 h ahead (and one 20 h ahead, and a passed one)
    overrides = [("later, Z form", 2.0, {"stop_at_utc": at(6, "Z")}, 6.0), ("later, +00:00 form", 2.0, {"stop_at_utc": at(6)}, 6.0),
                 ("earlier", 2.0, {"stop_at_utc": at(1)}, 2.0), ("earlier, Z form", 2.0, {"stop_at_utc": at(1, "Z")}, 2.0),
                 ("equal", 2.0, {"stop_at_utc": at(2)}, 2.0), ("equal, Z form", 2.0, {"stop_at_utc": at(2, "Z")}, 2.0),
                 ("one second later", 2.0, {"stop_at_utc": at(2 + 1 / 3600)}, 2 + 1 / 3600),
                 ("no stop_at_utc", 2.0, {"lease": "x"}, 2.0), ("stop_at_utc null", 2.0, {"stop_at_utc": None}, 2.0),
                 ("stop_at_utc empty", 2.0, {"stop_at_utc": ""}, 2.0),
                 ("40 h over a 20 h cap", 20.0, {"stop_at_utc": at(40, "Z")}, 40.0),
                 ("later over a passed cap", -3.0, {"stop_at_utc": at(4, "Z")}, 4.0),
                 ("a passed override over a passed cap", -3.0, {"stop_at_utc": at(-1, "Z")}, None),
                 ("later, in another zone (+05:30, the same instant as 6 h ahead)", 2.0,
                  {"stop_at_utc": (NOW + real_dt.timedelta(hours=6)).astimezone(real_dt.timezone(real_dt.timedelta(hours=5, minutes=30))).isoformat(timespec="seconds")}, 6.0)]
    for label, cap, override, want_hours in overrides:
        for cap_form in ("+00:00", "Z"):
            for status, price in (("RUNNING", 2.19), ("PROVISIONING", None), ("ERROR", 0)):
                kit = c.new_kit("budget")
                host, budget = c.load(kit)
                hold_clock(budget)
                write(kit / "hosts" / H / "pod.json", {"id": "pod-1", "cap_stop_utc": at(cap, cap_form)})
                write(kit / "hosts" / H / "cap-override.json", override)
                pod = c.pod("pod-1", "attribution-s78-" + H, status, cost=price)
                c.Fake(pods=[pod], balance=5000.0).install(host)
                want = by_hand([pod], {"pod-1": want_hours}, [], 5000.0)
                try:
                    proj = budget.projection()
                    got = (got_rows(proj), proj["committed_upper_usd"], proj["free_after_commitments_usd"])
                except BaseException as exc:      # noqa: BLE001
                    got = "RAISES " + type(exc).__name__ + ": " + str(exc)[:80]
                cases.check(f"B4 override {label}; cap form {cap_form}; {status}", got == want, f"got {got!r}; by hand {want!r}")
    # B2: the pods' caps and the intents of every kit beside this one, in one account
    kit = c.new_kit("budget")
    host, budget = c.load(kit)
    hold_clock(budget)
    tmp = kit.parent
    beside = {"gate-b-olmo": True, "gate-b-olmo-3": True, "stage1-olmo": True, "stage1-olmo-copy2": True,
              "family-probe-x": True, "family-probe-s78-llama31-8b-0": True, "other-kit": False, "stage1-78b": False,
              "probe-family-x": False, "Family-Probe-y": False}
    pods, caps, intents = [], {}, []
    n = 0
    for name, is_kit in beside.items():
        n += 1
        # a pod with a recorded cap (n h ahead), one of them with a later override
        write(tmp / name / "hosts" / "h-a" / "pod.json", {"id": f"pod-{name}", "cap_stop_utc": at(n)})
        if name in ("family-probe-x", "other-kit"):
            write(tmp / name / "hosts" / "h-a" / "cap-override.json", {"stop_at_utc": at(n + 20, "Z")})
        pods.append(c.pod(f"pod-{name}", f"pod-of-{name}", ("RUNNING", "PROVISIONING", "STARTING", "ERROR")[n % 4], cost=(2.19, None)[n % 2]))
        caps[f"pod-{name}"] = (n + 20 if name == "family-probe-x" else n) if is_kit else None
        # intents: with a cap ahead, without a cap, with a passed cap, and one with a pod.json beside it
        write(tmp / name / "hosts" / "h-b" / "create-intent.json", {"cap_stop_utc": at(n + 0.5)})
        write(tmp / name / "hosts" / "h-c" / "create-intent.json", {"cap_hours": 8.5})
        write(tmp / name / "hosts" / "h-d" / "create-intent.json", {"cap_stop_utc": at(-2)})
        write(tmp / name / "hosts" / "h-a" / "create-intent.json", {"cap_stop_utc": at(50)})      # pod.json beside it
        if is_kit:
            intents += [(f"intent:{name}/h-b", n + 0.5), (f"intent:{name}/h-c", None), (f"intent:{name}/h-d", -2.0)]
    (tmp / "family-probe-a-file").write_text("not a folder")
    # this kit's own host: an intent in flight
    write(kit / "hosts" / H / "create-intent.json", {"cap_stop_utc": at(8.5)})
    intents.append((f"intent:{kit.name}/{H}", 8.5))
    pods += [c.pod("exited", "x", "EXITED"), c.pod("gone", "y", "TERMINATED"), c.pod("unknown-pod", "z", "RUNNING", cost=1.0)]
    caps["unknown-pod"] = None
    c.Fake(pods=pods, balance=9000.0, page_size=3).install(host)
    proj = budget.projection()
    want_rows, want_committed, want_free = by_hand(pods, caps, sorted(intents, key=lambda i: i[0]), 9000.0)
    got = got_rows(proj)
    n_pods = len([p for p in pods if p["status"] not in ("EXITED", "TERMINATED")])
    cases.check("B2 the pods' rows (caps of every kit beside this one; a folder that is no kit gives 15 h)",
                got[:n_pods] == want_rows[:n_pods], f"got {got[:n_pods]!r}; by hand {want_rows[:n_pods]!r}")
    cases.check("B2 the intents' rows (every kit beside this one; none of a folder that is no kit; none with a pod.json)",
                sorted(got[n_pods:]) == sorted(want_rows[n_pods:]), f"got {sorted(got[n_pods:])!r}; by hand {sorted(want_rows[n_pods:])!r}")
    cases.check("B2 committed and free", (proj["committed_upper_usd"], proj["free_after_commitments_usd"]) == (want_committed, want_free),
                f"got {(proj['committed_upper_usd'], proj['free_after_commitments_usd'])}; by hand {(want_committed, want_free)}")
    cases.check("B2 kit_folders", sorted(p.name for p in budget.kit_folders()) == sorted([kit.name] + [k for k, v in beside.items() if v]),
                repr(sorted(p.name for p in budget.kit_folders())))
    print("B2 committed", proj["committed_upper_usd"], "by hand", want_committed, "rows", len(got))
    # B5: the guard's decision at the cent, with the committed spend of B2
    for cents, want_code in ((0, 0), (-1, 3)):
        balance = round(want_committed + 6.0 + 8.5 * 1.85 + cents / 100, 2)
        c.Fake(pods=pods, balance=balance, page_size=3).install(host)
        sys.argv = ["budget.py", "check", "8.5", "1.85"]
        import contextlib
        import io
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = budget.main()
        printed = json.loads(out.getvalue())
        log = [json.loads(x) for x in (kit / "budget-checks.jsonl").read_text().splitlines()]
        cases.check(f"B5 the guard at balance {balance}: exit {want_code}", code == want_code and printed["allowed"] is (want_code == 0)
                    and log[-1]["allowed"] is (want_code == 0) and log[-1]["new_pod_upper_usd"] == round(8.5 * 1.85, 2),
                    f"exit {code}, printed {printed}")
    cases.check("B5 no env value in budget-checks.jsonl", c.files_holding(kit, c.REPLY_CANARY) == [], repr(c.files_holding(kit, c.REPLY_CANARY)))
    return cases.done(OUT)


if __name__ == "__main__":
    sys.exit(main())
