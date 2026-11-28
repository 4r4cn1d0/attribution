"""Fix round 3 (R-92): edits of tests/test_gated_78b.py, each exactly once. Usage: python3 edit_tests_3.py KIT F3"""
import pathlib, sys
kit, f3 = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
path = kit / "tests" / "test_gated_78b.py"
text = path.read_text()
new_tests = (f3 / "new_tests_f3.py.txt").read_text()
EDITS = [
# --- the fake: a hook at POST /pods (RX-5, RX-7)
("""    ``slept`` the seconds host.SLEEP was asked for.\"\"\"
""",
"""    ``slept`` the seconds host.SLEEP was asked for. ``at_create`` (fix round 3), when set, is called with the body
    of each POST /pods as it arrives, before any reply: what is on disk at that moment is what a create in flight
    leaves.\"\"\"
"""),
("""        self.calls, self.kinds, self.slept = [], [], []

    def install(self, monkeypatch, host):
""",
"""        self.calls, self.kinds, self.slept = [], [], []
        self.at_create = None

    def install(self, monkeypatch, host):
"""),
("""        self.kinds.append(kind)
        queue = self.answers.get(kind) or []
""",
"""        self.kinds.append(kind)
        if kind == "create" and self.at_create is not None:
            self.at_create(body)
        queue = self.answers.get(kind) or []
"""),
# --- RW-5 choice A: the create-time guard's own test
("""                                            (float("inf"), False), (None, False), (ABSENT, False), ("1.79", False),
                                            (True, False), (10 ** 400, False)])
""",
"""                                            (float("inf"), False), (None, False), (ABSENT, False), ("1.79", False),
                                            (True, False), (10 ** 400, False), (0, False), (0.0, False), (-1, False),
                                            (-0.01, False), (0.01, True)])
"""),
("""    price, so the pod is stopped at once by the v2 stop action.\"\"\"
    w = wf
    w.init()
""",
"""    price, so the pod is stopped at once by the v2 stop action. R-92 (RW-5, choice A): a price that is not above 0
    (0, 0.0, a negative number) is no price either, so that pod is stopped at once too.\"\"\"
    w = wf
    w.init()
"""),
("""    assert host.price_allowed(10 ** 400) is False and host.price_allowed(10.0) is True and host.price_allowed(True) is False
""",
"""    assert host.price_allowed(10 ** 400) is False and host.price_allowed(10.0) is True and host.price_allowed(True) is False
    assert host.price_allowed(0) is False and host.price_allowed(-0.01) is False and host.price_allowed(0.01) is True
"""),
("""        guard = json.loads((w.root / "hosts" / name / "price-guard-stop.json").read_text())
        assert guard["stop"]["confirmed"] is True and guard["stop"]["desiredStatus"] == "EXITED"
""",
"""        guard = json.loads((w.root / "hosts" / name / "price-guard-stop.json").read_text())
        assert guard["stop"]["confirmed"] is True and guard["stop"]["desiredStatus"] == "EXITED"
        assert fake.kinds == ["list", "create", "action", "read"]          # stopped at once: nothing between
"""),
# --- RX-5: the intent is on disk before the create call
("""    sizes = w.plan()["hosts"][name]
    assert host.create(name)["id"] == "pod-synthetic"
    (method, path, body), = fake.sent("create")
""",
"""    sizes = w.plan()["hosts"][name]
    in_flight = {}

    def at_create(sent: dict) -> None:           # RX-5: what is on disk when POST /pods reaches the API
        folder = w.root / "hosts" / name
        in_flight.update(intent=json.loads((folder / "create-intent.json").read_text())
                         if (folder / "create-intent.json").exists() else None,
                         others=sorted(p.name for p in folder.iterdir() if p.name in ("pod.json", "create-result.json")),
                         counted=[r["name"] for r in importlib.import_module("budget").pending_intents(
                             host.dt.datetime.fromisoformat("2026-11-20T18:00:00+00:00"))])
    fake.at_create = at_create
    assert host.create(name)["id"] == "pod-synthetic"
    (method, path, body), = fake.sent("create")
"""),
("""    assert set(intent) == INTENT_KEYS and set(intent["request_without_env"]) == CREATE_KEYS - {"env"}   # RV-7: no other key
""",
"""    assert set(intent) == INTENT_KEYS and set(intent["request_without_env"]) == CREATE_KEYS - {"env"}   # RV-7: no other key
    # RX-5 (review fix 12, BW-1): create-intent.json is written BEFORE the create call, with its five keys and no env
    # value, and pod.json is not there yet. So while the create is in flight (and after a reply that never comes) the
    # budget guard of every kit counts this host as a pending intent.
    assert in_flight == {"intent": intent, "others": [], "counted": [f"intent:{w.root.name}/{name}"]}
"""),
# --- RX-7: the orphan exits' new text in the two tests that matched the old one to its end
("""    with pytest.raises(SystemExit, match=r"existed without pod\\.json: it was stopped \\(orphans\\.jsonl\\)"):
        host.reconcile(name)                                   # an untracked pod of this name, on page three
""",
"""    with pytest.raises(SystemExit, match=r"existed without pod\\.json: it was stopped: stop confirmed for 1 of 1 "
                                         r"\\(orphans\\.jsonl\\)$"):
        host.reconcile(name)                                   # an untracked pod of this name, on page three
"""),
("""    with pytest.raises(SystemExit, match=r"existed without pod\\.json: it was stopped \\(orphans\\.jsonl\\)"):
        host.create(name)                                                    # the orphan check is not blocked
""",
"""    with pytest.raises(SystemExit, match=r"existed without pod\\.json: it was stopped: stop confirmed for 1 of 1 "
                                         r"\\(orphans\\.jsonl\\)$"):
        host.create(name)                                                    # the orphan check is not blocked
"""),
# --- RX-3: a cap more than 15 h ahead, in RW-2's test
("""            assert proj["committed_upper_usd"] == committed
            assert proj["free_after_commitments_usd"] == 1000.5 - committed
            _guard_decides_at(budget, monkeypatch, capsys, 1000.5, committed, (status, cost))
""",
"""            assert proj["committed_upper_usd"] == committed
            assert proj["free_after_commitments_usd"] == 1000.5 - committed
            _guard_decides_at(budget, monkeypatch, capsys, 1000.5, committed, (status, cost))
    # RX-3: CAP_FALLBACK_H is what a pod WITHOUT a cap that holds counts for; it is no upper limit. A recorded cap more
    # than 15 h ahead (an extended cap can be) counts in full, with a price and without one; so does a later override.
    hour = 3600 * second
    for ahead in (15.5, 20, 40, 100):
        assert budget.hours_left((instant + ahead * hour).isoformat(timespec="seconds"), instant) == ahead > budget.CAP_FALLBACK_H
    _pod_record(w, host, "pod-long", cap_stop_utc=(instant + 20 * hour).isoformat(timespec="seconds"))
    for hours in (20.0, 40.0):
        for cost, price in ((2.0, 2.0), (None, 10.0)):
            fake.pods[:] = [v2_pod("pod-long", "a-long-cap", "RUNNING", cost=cost)]
            proj = budget.projection()
            assert proj["running"] == [{"name": "a-long-cap", "costPerHr": price, "hours_left_upper": hours,
                                        "committed_usd": hours * price}], (hours, cost)
            _guard_decides_at(budget, monkeypatch, capsys, 1000.5, hours * price, (hours, cost))
        write_json(w.root / "hosts" / host_of(w) / "cap-override.json",
                   {"stop_at_utc": (instant + 40 * hour).isoformat(timespec="seconds")})
"""),
# --- RX-2: intents of the kits beside this one, in BW-1's test
("""    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 97.75, "the pod of one intent is listed")
""",
"""    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 97.75, "the pod of one intent is listed")
    # RX-2: the intents come from EVERY kit folder beside this one (a create in flight, or one that failed, in the
    # other family's working copy or in another kit), never from a folder that is no kit.
    beside = w.root.parent
    for kit_name, folder, record in (("gate-b-olmo", "g1", {"cap_stop_utc": cap(3), "cap_hours": 3}),
                                     ("family-probe-s78-llama31-8b-0", "llama31-8b-0-1", {}),
                                     ("stage1-olmo", "s1", {"cap_stop_utc": cap(5), "cap_hours": 5}),
                                     ("stage1-olmo", "s2", {"cap_stop_utc": cap(5), "cap_hours": 5}),
                                     ("other-kit", "o1", {"cap_stop_utc": cap(9), "cap_hours": 9})):
        write_json(beside / kit_name / "hosts" / folder / "create-intent.json", {"utc": cap(0), **record})
    write_json(beside / "stage1-olmo" / "hosts" / "s2" / "pod.json", {"id": "pod-s2", "name": "s2", "cap_stop_utc": cap(5)})
    others = [{"name": "intent:family-probe-s78-llama31-8b-0/llama31-8b-0-1", "costPerHr": 1.85, "hours_left_upper": 15.0,
               "committed_usd": 27.75},
              {"name": "intent:gate-b-olmo/g1", "costPerHr": 1.85, "hours_left_upper": 3.0, "committed_usd": 5.55},
              {"name": "intent:stage1-olmo/s1", "costPerHr": 1.85, "hours_left_upper": 5.0, "committed_usd": 9.25}]
    assert by_name(budget.pending_intents(instant)) == by_name(others + [rows["no-cap"], rows["past"]])
    proj = budget.projection()
    assert by_name(proj["running"][2:]) == by_name(others + [rows["no-cap"], rows["past"]])
    assert proj["committed_upper_usd"] == 140.3                  # 97.75 + 27.75 + 5.55 + 9.25
    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 140.3, "intents of three kits beside this one")
"""),
("""    assert [json.loads(line)["allowed"] for line in log.splitlines()] == [True, False] * 2 and ENV_CANARY not in log


# ===== 5. orchestrate.py: the gated step and the stdin hand-over =======================================================
""",
"""    assert [json.loads(line)["allowed"] for line in log.splitlines()] == [True, False] * 3 and ENV_CANARY not in log


""" + new_tests + """

# ===== 5. orchestrate.py: the gated step and the stdin hand-over =======================================================
"""),
]
for old, new in EDITS:
    assert text.count(old) == 1, (text.count(old), old[:90])
    text = text.replace(old, new)
path.write_text(text)
print("test edits:", len(EDITS))
