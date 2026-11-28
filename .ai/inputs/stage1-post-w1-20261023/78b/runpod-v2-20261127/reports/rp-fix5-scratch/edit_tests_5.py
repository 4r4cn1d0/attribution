"""R-91 fix round 5 (R-94): the test edits. Each find text must occur exactly once.
    python3 edit_tests_5.py KIT"""
import pathlib, sys
kit = pathlib.Path(sys.argv[1])
EDITS = {}


def e(name, find, replace):
    EDITS.setdefault(name, []).append((find, replace))


G = "tests/test_gated_78b.py"
# ----- VX-5: the file exists before it is read ------------------------------------------------------------------------
e(G,
  '''    guard = json.loads((folder / "price-guard-stop.json").read_text())
    assert set(guard) == {"utc", "costPerHr", "stop"} and guard["costPerHr"] == cost
''',
  '''    assert (folder / "price-guard-stop.json").exists()        # R-94 (VX-5): a missing file fails on this assert
    guard = json.loads((folder / "price-guard-stop.json").read_text())
    assert set(guard) == {"utc", "costPerHr", "stop"} and guard["costPerHr"] == cost
''')

# ----- VX-2: the flush for a stop that is NOT confirmed (a new test after VM-5's) --------------------------------------
e(G,
  '''    assert all(list(e) == ["utc", "id", "name", "why", "stop"] for e in entries)


def test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap(wo, monkeypatch, capsys):
''',
  '''    assert all(list(e) == ["utc", "id", "name", "why", "stop"] for e in entries)


def test_r91_f5_the_line_of_a_stop_that_is_not_confirmed_is_on_disk_before_the_next_pods_stop_starts(wo, monkeypatch):
    """R-94 (VX-2; the re-verifier's test, with a third pod): VM-5's own reason is the stop that v2 does NOT confirm.
    It is the slow one (12 reads, 10 s apart), and its line (``confirmed`` false) is the one the operator needs. Pod
    a's stop action is accepted and the pod never reads EXITED (the fake's ``after_stop``, set as each action
    arrives). When pod b's stop action arrives, pod a's whole line is in orphans.jsonl with "confirmed": false. Pod
    b's stop is confirmed, and its line is there when pod c's action arrives: the flush does not depend on what the
    stop gave."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    pod_name = host.name_of(name)
    path = w.root / "hosts" / name / "orphans.jsonl"
    stays = {"pod-a": "RUNNING", "pod-b": "EXITED", "pod-c": "STARTING"}     # each pod's status after its stop action
    fake = FakeRunpod([v2_pod(pod_id, pod_name, "RUNNING") for pod_id in stays]).install(monkeypatch, host)
    on_disk = []

    def at_action(pod_id):
        on_disk.append((pod_id, path.read_text() if path.exists() else None))
        fake.after_stop = stays[pod_id]
    fake.at_action = at_action
    with pytest.raises(SystemExit, match=r"NOT every stop is confirmed: stop confirmed for 1 of 3 \\(orphans\\.jsonl\\)$"):
        host.reconcile(name)
    assert [pod_id for pod_id, _ in on_disk] == list(stays) and len(fake.sent("action")) == 3
    seen = [None if text is None else [(json.loads(entry)["id"], json.loads(entry)["stop"]["confirmed"])
                                       for entry in text.splitlines()] for _, text in on_disk]
    assert seen == [[], [("pod-a", False)], [("pod-a", False), ("pod-b", True)]]
    first = on_disk[1][1]                                     # the file as pod b's stop action found it
    assert first.count("\\n") == 1 and first.endswith("\\n") and '"confirmed": false' in first
    final = path.read_text()
    assert final.startswith(on_disk[2][1]) and on_disk[2][1].startswith(first) and final.count("\\n") == 3
    entries = [json.loads(entry) for entry in final.splitlines()]
    assert [(e["id"], e["stop"]["status"], e["stop"]["desiredStatus"], e["stop"]["confirmed"]) for e in entries] == \\
        [("pod-a", 200, "RUNNING", False), ("pod-b", 200, "EXITED", True), ("pod-c", 200, "STARTING", False)]
    assert [p["status"] for p in fake.pods] == ["RUNNING", "EXITED", "STARTING"]
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)


def test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap(wo, monkeypatch, capsys):
''')

# ----- VX-3: the caps are compared as times (VM-8's test gets two pods with another UTC offset) ------------------------
e(G,
  '''    whichever folder sorts first or last, never until the cap of the folder that happens to be read last (a 9 h cap
    counted as 2 h)."""
''',
  '''    whichever folder sorts first or last, never until the cap of the folder that happens to be read last (a 9 h cap
    counted as 2 h). R-94 (VX-3): the later cap is the later TIME, not the later text: two pods have one cap written
    with another UTC offset (the later text and the earlier time), one in each folder order."""
''')
e(G,
  '''        write_json(kit_root / "hosts" / folder / "pod.json", {"id": pod_id, "name": folder, "cap_stop_utc": ahead(cap_hours)})
        if override is not ABSENT:
            write_json(kit_root / "hosts" / folder / "cap-override.json", {"stop_at_utc": override})
''',
  '''        cap = cap_hours if isinstance(cap_hours, str) else ahead(cap_hours)      # a text is a cap as it is written
        write_json(kit_root / "hosts" / folder / "pod.json", {"id": pod_id, "name": folder, "cap_stop_utc": cap})
        if override is not ABSENT:
            write_json(kit_root / "hosts" / folder / "cap-override.json", {"stop_at_utc": override})
''')
e(G,
  '''    record(here, "h7", "pod-once", 4)
    order = [p.name for p in budget.kit_folders()]
    assert order.index("family-probe-a") < order.index(here.name) < order.index("stage1-olmo")
    expected = {"pod-later-first": 9.0, "pod-later-last": 9.0, "pod-three": 7.0, "pod-override-first": 8.0,
                "pod-override-last": 8.0, "pod-equal": 3.0, "pod-once": 4.0}
''',
  '''    record(here, "h7", "pod-once", 4)
    # R-94 (VX-3): 18:30 at +05:00 is 13:30 UTC, 1.5 h ahead; the other record's cap is 17:00 UTC, 5 h ahead. As text
    # the +05:00 cap is the later one; as a time it is the earlier one. The pod counts for 5 h in both folder orders.
    offset = (instant + 1.5 * hour).astimezone(budget.dt.timezone(5 * hour)).isoformat(timespec="seconds")
    assert (offset, ahead(5)) == ("2026-11-27T18:30:00+05:00", "2026-11-27T17:00:00+00:00") and offset > ahead(5)
    assert budget.dt.datetime.fromisoformat(offset) < budget.dt.datetime.fromisoformat(ahead(5))
    record(here, "h8", "pod-offset-first", 5)
    record(last, "h8", "pod-offset-first", offset)
    record(here, "h9", "pod-offset-last", offset)
    record(last, "h9", "pod-offset-last", 5)
    order = [p.name for p in budget.kit_folders()]
    assert order.index("family-probe-a") < order.index(here.name) < order.index("stage1-olmo")
    expected = {"pod-later-first": 9.0, "pod-later-last": 9.0, "pod-three": 7.0, "pod-override-first": 8.0,
                "pod-override-last": 8.0, "pod-equal": 3.0, "pod-once": 4.0, "pod-offset-first": 5.0,
                "pod-offset-last": 5.0}
''')
e(G,
  '''    assert sum(expected.values()) == 48.0 and proj["committed_upper_usd"] == 96.0
    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 96.0, "one pod id in two kit folders")
''',
  '''    assert sum(expected.values()) == 58.0 and proj["committed_upper_usd"] == 116.0
    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 116.0, "one pod id in two kit folders")


@pytest.mark.parametrize("bad_folder_first", [True, False], ids=["bad cap read first", "bad cap read last"])
@pytest.mark.parametrize("bad_cap, error", [("2026-11-27T21:00:00", TypeError), ("not a time", ValueError)],
                         ids=["no zone", "not a time"])
@pytest.mark.parametrize("status", ["RUNNING", "EXITED"])
def test_r91_f5_one_pod_id_in_two_kit_folders_with_a_cap_that_is_no_time_with_a_zone_makes_the_guard_refuse(
        wo, monkeypatch, capsys, status, bad_cap, error, bad_folder_first):
    """R-94 (VX-4; the lead's decision: KEEP the refusal, no code change). When one pod id is recorded in two kit
    folders and one of its two caps cannot be read as a time with a zone (no zone: TypeError at the comparison; not a
    time: ValueError), caps_by_pod_id() raises, so ``budget.py check`` gives no answer: the error leaves main(), and
    the file's last line is sys.exit(main()), so the process ends with a traceback and exit 1. That is non-zero and
    is not the guard's own refusal code (3), so launch.py and host.py extend-cap refuse, with the guard-off record
    too. It holds for a RUNNING pod and for an EXITED one (the caps are read before any status), in both folder
    orders. Nothing is printed to stdout and no line is written to budget-checks.jsonl. With the same records and a
    cap that can be read, the same check is allowed: the refusal comes from the cap alone."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-twice", "recorded-twice", status, cost=2.0)],
                                              balance=1000.5)
    instant = _fixed_clock(monkeypatch, budget)
    good_cap = (instant + 9 * budget.dt.timedelta(hours=1)).isoformat(timespec="seconds")
    here, last = w.root, w.root.parent / "stage1-olmo"
    bad_root, good_root = (here, last) if bad_folder_first else (last, here)
    for kit_root, cap in ((bad_root, bad_cap), (good_root, good_cap)):
        write_json(kit_root / "hosts" / "h1" / "pod.json", {"id": "pod-twice", "name": "recorded-twice", "cap_stop_utc": cap})
    order = [p.name for p in budget.kit_folders()]
    assert order.index(here.name) < order.index("stage1-olmo")
    assert (KIT / "budget.py").read_text().rstrip().endswith('if __name__ == "__main__":\\n    sys.exit(main())')
    assert budget.rules.GUARD_REFUSED_EXIT == 3
    with pytest.raises(error):
        budget.caps_by_pod_id()
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])    # $1.85 of $1000.50: allowed, but for the cap
    assert _or_raised(budget.main, (TypeError, ValueError)) == {"raised": error.__name__}     # never 0, never 3
    assert capsys.readouterr().out == "" and not (w.root / "budget-checks.jsonl").exists()
    assert fake.sent("action") == [] and fake.sent("create") == []
    # The same two records with a cap that can be read: the check answers, and allows.
    write_json(bad_root / "hosts" / "h1" / "pod.json", {"id": "pod-twice", "name": "recorded-twice", "cap_stop_utc": good_cap})
    assert budget.caps_by_pod_id() == {"pod-twice": good_cap}
    assert budget.main() == 0
    answer = json.loads(capsys.readouterr().out)
    assert answer["allowed"] is True and answer["committed_upper_usd"] == (18.0 if status == "RUNNING" else 0.0)
''')

# ----- point 7: the two test docstrings that name the 24 Nov create ---------------------------------------------------
e(G,
  '''    runtime.ports[] is read in EVERY status, so a stopped pod that still lists its port (a live trace of 24 Nov 2026
    showed one for some seconds) keeps its last address in the record, as the v1 records did; ssh to it then ends in
    its connection timeout (ConnectTimeout=15), not in a refusal."""
''',
  '''    runtime.ports[] is read in EVERY status, so a stopped pod that still lists its port (the account's last create
    (24 Nov 2026, over REST v2) showed one for some seconds) keeps its last address in the record, as the v1 records
    did; ssh to it then ends in its connection timeout (ConnectTimeout=15), not in a refusal."""
''')
e(G,
  '''    counts as they are, up to the $10/h limit. (Measured: v2's cost is 2.19 on a stopped A100 pod, 28 Nov 2026, and
    in a 201 create reply and RUNNING reads, 24 Nov; the v2 file says it is returned in every status.)"""
''',
  '''    counts as they are, up to the $10/h limit. (Measured: v2's cost is 2.19 on a stopped A100 pod, 28 Nov 2026, and
    in the 201 reply and the RUNNING reads of the account's last create (24 Nov 2026, over REST v2); the v2 file says
    it is returned in every status.)"""
''')

# ----- the documents test: the R94 family, and a new test for R-94's points 6 and 7 -------------------------------------
e(G,
  '''    assert families == {"R91", "R91F1", "R91F2", "R91F3", "R93"}
''',
  '''    assert families == {"R91", "R91F1", "R91F2", "R91F3", "R93", "R94"}
''')
e(G,
  '''    assert "test 11 runs this kit's `budget.py`" in text["RULES-78B.md"]
    assert "exercises the stage-1 `budget.py` unchanged" not in text["RULES-78B.md"]
''',
  '''    assert "test 11 runs this kit's `budget.py`" in text["RULES-78B.md"]
    assert "exercises the stage-1 `budget.py` unchanged" not in text["RULES-78B.md"]


def test_r91_f5_the_kit_holds_no_figure_of_the_account_and_names_the_accounts_last_create_one_way():
    """R-94 points 6 and 7 (VX-6, VX-7 and the lead's own review). The README's "Money" heading and its lines name the
    three changed rules (R-91, R-92, R-93), with R-93's sentence. The README's sentences on REST v2's two balance
    routes keep the route names, the 200 replies, the date and the field names, and hold no value of a field: no
    digit but the date, the time and the status code, no JSON form and no word in capitals but REST, GET and UTC (a
    billing mode's value is such a word). budget.py's docstring no longer points to the README for values. And every
    kit file that names the create of that date names it with the one phrase "the account's last create (24 Nov
    2026, over REST v2)": no kit file names the folder, the kit or the host that made it."""
    readme = (KIT / "README.md").read_text()
    flat = " ".join(readme.split())
    assert "## Money (the stage-1 kit's rules; three changed by R-91, R-92 and R-93)\\n" in readme
    assert ("R-93: a pod id recorded in two kit folders counts to the later of its caps; if one of those caps is not "
            "a time with a zone, the guard refuses.") in flat
    assert "two changed by" not in flat and "The two changed rules" not in flat
    start, end = flat.index("REST v2 has a balance route too"), flat.index("The stage-1 kit (`runkit/stage1-olmo/`, frozen)")
    routes = flat[start:end]
    for part in ("`GET /v2/billing/balance` answered 200", "`GET /v2/account/limits` answered 200", "28 Nov 2026",
                 "`balanceAmount`", "`billingMode`", "`spendRate.current`", "`spendRate.limit`",
                 "fallback if GraphQL stops working"):
        assert part in routes, part
    rest = routes
    for allowed in ("28 Nov 2026 11:02 UTC", "/v2/", "REST v2", "answered 200", "R-91", "R-94"):
        rest = rest.replace(allowed, " ")
    assert not re.search(r"\\d", rest), re.findall(r"\\S*\\d\\S*", rest)
    assert not set('{}"=') & set(routes) and set(re.findall(r"\\b[A-Z]{2,}\\b", routes)) <= {"REST", "GET", "UTC"}
    for name in ("host.py", "budget.py", "account.py", "README.md", "RULES-78B.md"):
        body = " ".join((KIT / name).read_text().split())
        assert not re.search(r"(balanceAmount|billingMode|spendRate)\\W{0,3}(current|limit)?\\W{0,6}[\\d{\\"]", body), name
    budget_text = " ".join((KIT / "budget.py").read_text().split())
    assert "has the values" not in budget_text and "README.md" not in budget_text
    phrase = "the account's last create (24 Nov 2026, over REST v2)"
    date = phrase[phrase.index("(") + 1:phrase.index(" 2026")]
    skipped = {"hosts", "tmp", "retrieved", "__pycache__", ".pytest_cache"}
    named = {}
    for path in sorted(KIT.rglob("*")):
        rel = path.relative_to(KIT)
        if not path.is_file() or path.suffix not in (".py", ".md", ".json", ".sh", ".txt") or skipped & set(rel.parts):
            continue
        body = " ".join(path.read_text(errors="replace").split())
        if date in body:
            named[str(rel)] = (body.count(date), body.lower().count(phrase))
    assert named and all(dates == phrases for dates, phrases in named.values()), named
    assert {"README.md", "host.py"} <= set(named) and named["README.md"][1] == 3 and named["host.py"][1] == 2
    assert "`test_r91_f5_*`" in readme
''')

R = "tests/test_rules_78b.py"
e(R,
  '''    assert R.finite(10 ** 308) == 1e308 and R.finite(7) == 7.0 and type(R.finite(7)) is float
''',
  '''    assert R.finite(10 ** 308) == 1e308 and R.finite(7) == 7.0 and type(R.finite(7)) is float
    # R-94 (VX-8): a FINITE number too large for the guard's cent arithmetic (1e26 or more: a float holds it, so
    # finite() takes it, and Decimal's quantize raises InvalidOperation for it) is refused too: launch_allowed raises
    # Refused for it as the balance, the cap or the price, with both signs. ``outcome`` turns an arithmetic error that
    # comes through (decimal.InvalidOperation and OverflowError are both ArithmeticError) into a value, so a rule
    # without the catch fails on these asserts.
    def outcome(*args, **more):
        try:
            return R.launch_allowed(*args, **more)
        except R.Refused as exc:
            return "Refused: " + str(exc)
        except ArithmeticError as exc:
            return type(exc).__name__
    too_large = "Refused: a balance, cap or price is too large for the guard's cent arithmetic"
    for big in (1e26, 1e30, 10 ** 308, -1e26, -1e30, -10 ** 308):
        assert outcome(big, 1) == too_large, big                         # the balance
        assert outcome(44.85, big) == too_large, big                     # the cap
        assert outcome(44.85, 21.0, price=big) == too_large, big         # the price
        assert outcome(big, big, price=big) == too_large, big
    assert outcome(1e25, 1) is True and outcome(-1e25, 1) is False       # the largest size the cents hold still answers
    assert outcome(44.85, 1e24) is False and outcome(44.85, 21.0, price=1e24) is False
    assert outcome(44.85, 21.0) is True and outcome(44.84, 21.0) is False
''')

bad = 0
texts = {}
for name, pairs in EDITS.items():
    text = (kit / name).read_text()
    for find, replace in pairs:
        if text.count(find) != 1:
            print("NOT ONCE", name, text.count(find), repr(find[:90])); bad += 1
            continue
        text = text.replace(find, replace)
    texts[name] = text
if bad:
    sys.exit(1)
for name, text in texts.items():
    (kit / name).write_text(text)
    print("edited", name, len(EDITS[name]))
