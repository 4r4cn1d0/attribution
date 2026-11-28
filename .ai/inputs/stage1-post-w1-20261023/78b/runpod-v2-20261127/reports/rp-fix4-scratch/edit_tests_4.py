"""Fix round 4 (R-93): the edits to tests/test_gated_78b.py and tests/test_rules_78b.py. Each replacement must occur
exactly once; the new tests (new_tests_f4.py.txt) go before section 5.   python3 edit_tests_4.py KIT F4"""
import pathlib, sys
kit, f4 = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])


def edit(name, pairs):
    path = kit / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old[:80])
        text = text.replace(old, new)
    path.write_text(text)
    print(name, len(pairs))


PAGE = '{"nextCursor": None, "hasNextPage": False}'
RX3_BLOCK = '''    # RX-3: CAP_FALLBACK_H is what a pod WITHOUT a cap that holds counts for; it is no upper limit. A recorded cap more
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
'''
edit("tests/test_gated_78b.py", [
    # the fake: a hook at each stop action (VM-4 b, VM-5)
    ('''    of each POST /pods as it arrives, before any reply: what is on disk at that moment is what a create in flight
    leaves."""
''',
     '''    of each POST /pods as it arrives, before any reply: what is on disk at that moment is what a create in flight
    leaves. ``at_action`` (fix round 4), when set, is called with the pod id of each POST /pods/ID/action as it
    arrives, before the action is done or any reply is made."""
'''),
    ("        self.at_create = None\n", "        self.at_create = None\n        self.at_action = None\n"),
    ('''        if kind == "create" and self.at_create is not None:
            self.at_create(body)
''',
     '''        if kind == "create" and self.at_create is not None:
            self.at_create(body)
        if kind == "action" and self.at_action is not None:
            self.at_action(action.group(1))
'''),
    # VT-11 (a): the one-line check ran in each of the 30 cases; the one-rule test holds the same values
    ('''    assert host.price_allowed(10 ** 400) is False and host.price_allowed(10.0) is True and host.price_allowed(True) is False
    assert host.price_allowed(0) is False and host.price_allowed(-0.01) is False and host.price_allowed(0.01) is True
''',
     '''    assert host.price_allowed(10 ** 400) is False and host.price_allowed(10.0) is True and host.price_allowed(True) is False
'''),
    ('''    assert host.price_allowed(1e-9) is True and host.price_allowed(2.19) is True and host.MAX_PRICE == budget.MAX_PRICE == 10.0
''',
     '''    assert host.price_allowed(1e-9) is True and host.price_allowed(2.19) is True and host.MAX_PRICE == budget.MAX_PRICE == 10.0
    assert host.price_allowed(0) is False and host.price_allowed(-0.01) is False and host.price_allowed(0.01) is True
'''),
    # VR-5, VM-7: the docstring's sentence
    ('''    counts as they are, up to the $10/h limit. (Measured on 28 Nov 2026: v2's cost on a stopped A100 pod is 2.19, its
    hourly price, so a pod with a price never shows 0.)"""
''',
     '''    counts as they are, up to the $10/h limit. (Measured: v2's cost is 2.19 on a stopped A100 pod, 28 Nov 2026, and
    in a 201 create reply and RUNNING reads, 24 Nov; the v2 file says it is returned in every status.)"""
'''),
    # VR-4: runtime.ports is read in every status (no change to ssh_address(); the documents now say so)
    ('''    "runtime ports of a pod that is still starting": ("STARTING", [RUNTIME_22], None, (SSH_IP, SSH_PORT)),
''',
     '''    "runtime ports of a pod that is still starting": ("STARTING", [RUNTIME_22], None, (SSH_IP, SSH_PORT)),
    "runtime ports left on a stopped pod (R-93: the record keeps the last address)": ("EXITED", [RUNTIME_22], None,
                                                                                      (SSH_IP, SSH_PORT)),
    "runtime ports left on a stopped pod win over ssh.direct": ("EXITED", [RUNTIME_22], DIRECT, (SSH_IP, SSH_PORT)),
    "runtime ports on a pod in ERROR": ("ERROR", [RUNTIME_22], None, (SSH_IP, SSH_PORT)),
'''),
    ('''    port 22 over TCP (runtime.ports[]; else ssh.direct, only while RUNNING: the specification says it can stay on a
    stopped pod). A pod without one (starting, stopped, no port yet) refuses: no SSH address yet."""
''',
     '''    port 22 over TCP (runtime.ports[]; else ssh.direct, only while RUNNING: the specification says it can stay on a
    stopped pod). A pod without one (starting, stopped, no port yet) refuses: no SSH address yet. R-93 (VR-4):
    runtime.ports[] is read in EVERY status, so a stopped pod that still lists its port (a live trace of 24 Nov 2026
    showed one for some seconds) keeps its last address in the record, as the v1 records did; ssh to it then ends in
    its connection timeout (ConnectTimeout=15), not in a refusal."""
'''),
    ('''        base = host.ssh_base(name)
        assert base[-1] == f"root@{want[0]}" and base[base.index("-p") + 1] == str(want[1])
''',
     '''        base = host.ssh_base(name)
        assert base[-1] == f"root@{want[0]}" and base[base.index("-p") + 1] == str(want[1])
        assert base[base.index("ConnectTimeout=15") - 1] == "-o"             # what ends ssh to a stopped pod's old address
'''),
    # VT-1: a 200 page without a list of pods
    ('''    "pods is not a list": {"list": [(200, {"pods": {"pod-x": v2_pod("pod-x")},
                                           "pagination": {"nextCursor": None, "hasNextPage": False}})]},
''',
     '''    "pods is not a list": {"list": [(200, {"pods": {"pod-x": v2_pod("pod-x")},
                                           "pagination": {"nextCursor": None, "hasNextPage": False}})]},
    # R-93 (VT-1): a 200 page WITH a pagination block and without a list of pods is not a page without pods
    "no pods key": {"list": [(200, {"pagination": %(page)s})]},
    "pods is null": {"list": [(200, {"pods": None, "pagination": %(page)s})]},
    "pods is an empty text": {"list": [(200, {"pods": "", "pagination": %(page)s})]},
    "pods under another key": {"list": [(200, {"items": [], "data": [], "pagination": %(page)s})]},
    "the second page has no pods key": {"list": [None, (200, {"pagination": %(page)s})]},
    "the second page's pods is null": {"list": [None, (200, {"pods": None, "pagination": %(page)s})]},
''' % {"page": PAGE}),
    ('''    """R-91 point 5: the orphan check and the budget must see EVERY pod. A page that fails, has no pagination block,
    names a next page without a new cursor, holds an item that is not an object, or comes under a status that is not
    200 is a refusal (list_pods, the orphan check and the budget guard), never the pods read so far."""
''',
     '''    """R-91 point 5: the orphan check and the budget must see EVERY pod. A page that fails, has no pagination block,
    names a next page without a new cursor, holds an item that is not an object, has no list of pods (no ``pods`` key,
    null, another empty value: R-93, VT-1) or comes under a status that is not 200 is a refusal (list_pods, the
    orphan check and the budget guard), never the pods read so far and never an account without pods."""
'''),
    # VT-10: a pod listed AFTER a stopped or deleted pod is counted (the stopped pod first; a deleted one between)
    ('''    host, budget, fake, asked = _budget_world(w, monkeypatch, [capped, v2_pod("pod-free", "without-a-cap", status, cost=3.0),
                                                               v2_pod("pod-old", "stopped-long-ago", "EXITED", cost=9.0)])
''',
     '''    # R-93 (VT-10): the stopped pod is listed FIRST and a deleted pod lies between the two counted pods, so a count
    # that ends at the first stopped pod leaves both out (the account's listing holds a stopped pod today).
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-old", "stopped-long-ago", "EXITED", cost=9.0),
                                                               capped, v2_pod("pod-gone", "deleted", "TERMINATED", cost=9.0),
                                                               v2_pod("pod-free", "without-a-cap", status, cost=3.0)])
'''),
    # VR-9: the GraphQL query's three field names
    ('''    assert [(m, u) for m, u, _ in asked] == [("POST", "https://api.runpod.io/graphql")]
''',
     '''    assert asked == [("POST", "https://api.runpod.io/graphql",       # R-93 (VR-9): the query's three field names
                      {"query": "query { myself { clientBalance currentSpendPerHr spendLimit } }"})]
'''),
    # VT-12: a test fails on an assert, also for a ValueError let through
    ('''def _or_raised(call):
    """call()'s result, or the class name of the http.client error it let through (so a test fails on an assert)."""
    try:
        return call()
    except http.client.HTTPException as exc:
        return {"raised": type(exc).__name__}
''',
     '''def _or_raised(call, errors=(http.client.HTTPException,)):
    """call()'s result, or the class name of the error of ``errors`` it let through (http.client's errors when not
    given), so a test fails on an assert and not on an exception that passes through its body."""
    try:
        return call()
    except errors as exc:
        return {"raised": type(exc).__name__}
'''),
    ('''    reply = host.api("GET", "/pods/pod-synthetic")
    assert reply == (0, {"error": error}) and isinstance(reply[1], host.Failure)
    broken.update(read=1)
    with pytest.raises(SystemExit, match=r"pod read failed \\(0\\)"):
        host.get(name)
    assert not (folder / "pod-latest.json").exists()
    broken.update(action=2, read=2)                              # the stop: two action replies and two reads are not JSON
    result = host.stop(name)
''',
     '''    reply = _or_raised(lambda: host.api("GET", "/pods/pod-synthetic"), ValueError)      # R-93 (VT-12): fails on an assert
    assert reply == (0, {"error": error}) and isinstance(reply[1], host.Failure)
    broken.update(read=1)
    with pytest.raises(SystemExit, match=r"pod read failed \\(0\\)"):
        _or_raised(lambda: host.get(name), ValueError)
    assert not (folder / "pod-latest.json").exists()
    broken.update(action=2, read=2)                              # the stop: two action replies and two reads are not JSON
    result = _or_raised(lambda: host.stop(name), ValueError)
'''),
    ('''    broken.update(list=1)
    with pytest.raises(SystemExit, match=r"cannot list pods \\(0\\)"):
        host.list_pods()
    broken.update(list=1)
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])
    with pytest.raises(SystemExit, match=r"cannot list pods \\(0\\)") as refused:
        budget.main()
''',
     '''    broken.update(list=1)
    with pytest.raises(SystemExit, match=r"cannot list pods \\(0\\)"):
        _or_raised(host.list_pods, ValueError)
    broken.update(list=1)
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])
    with pytest.raises(SystemExit, match=r"cannot list pods \\(0\\)") as refused:
        _or_raised(budget.main, ValueError)
'''),
    ('''    with pytest.raises(SystemExit, match=r"the create reply failed but the pod exists: it was stopped: stop confirmed "
                                         r"for 1 of 1 \\(orphans\\.jsonl\\)$"):
        host.create(name)
    assert json.loads((folder / "create-result.json").read_text())["pod"] == {"error": error}
''',
     '''    with pytest.raises(SystemExit, match=r"the create reply failed but the pod exists: it was stopped: stop confirmed "
                                         r"for 1 of 1 \\(orphans\\.jsonl\\)$"):
        _or_raised(lambda: host.create(name), ValueError)
    assert json.loads((folder / "create-result.json").read_text())["pod"] == {"error": error}
'''),
    # VT-11 (b): the RX-3 block leaves the passed-cap test (four cases) for its own test
    (RX3_BLOCK, ""),
    ("# ===== 5. orchestrate.py: the gated step and the stdin hand-over =======================================================\n",
     (f4 / "new_tests_f4.py.txt").read_text() +
     "# ===== 5. orchestrate.py: the gated step and the stdin hand-over =======================================================\n"),
])
edit("tests/test_rules_78b.py", [
    # VR-10, VM-1
    ('''    assert not R.price_allowed(0) and not R.price_allowed(0.0) and not R.price_allowed(-0.01) and R.price_allowed(0.01)
''',
     '''    assert not R.price_allowed(0) and not R.price_allowed(0.0) and not R.price_allowed(-0.01) and R.price_allowed(0.01)
    # R-93 (VM-1, VR-10): an integer too large for a float is not a price; the rule answers False and never raises
    # (host.price_allowed and budget.counted_price handle it the same way). ``answer`` turns an OverflowError that
    # comes through into a value, so a broken rule fails on these asserts.
    def answer(call, *args):
        try:
            return call(*args)
        except OverflowError as exc:
            return type(exc).__name__
    assert answer(R.price_allowed, 10 ** 400) is False and answer(R.price_allowed, -10 ** 400) is False
    assert answer(R.price_allowed, 10 ** 308) is False and answer(R.free_space_ok, 10 ** 400) is False
    for huge in (10 ** 400, -10 ** 400):
        for call in (lambda: R.finite(huge), lambda: R.launch_allowed(huge, 1), lambda: R.launch_allowed(44.85, huge),
                     lambda: R.launch_allowed(44.85, 21.0, price=huge)):
            try:
                refused = answer(call)
            except R.Refused as exc:
                refused = "Refused: " + str(exc)
            assert refused == "Refused: a required field is an integer too large for a float", huge
    assert R.finite(10 ** 308) == 1e308 and R.finite(7) == 7.0 and type(R.finite(7)) is float
'''),
])
