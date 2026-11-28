"""R-91 fix round 6 (the round-5 re-verifier's VY-1 to VY-7): every text change of this round to the kit's code
documents and tests, each as one find text that must occur exactly ONCE (nothing is written unless all do).
    python3 edit_6.py KIT
The mutation specs are changed by add_fix6_mutants.py."""
import pathlib, sys

kit = pathlib.Path(sys.argv[1])
EDITS = {}


def edit(name, find, replace, count=1):
    EDITS.setdefault(name, []).append((find, replace, count))


# ---------------------------------------------------------------------------------------------- budget.py (docstrings)
edit("budget.py",
     '"""Budget guard for the Gate B kit (administrative; reads the account, changes nothing; from\n'
     "runkit/family-probe/budget.py, its rule unchanged ([D9] B-7): the caps it reads also come from the Gate B kits).\n",
     '"""Budget guard for the 7-8B kit (administrative; reads the account, changes nothing). It is the stage-1 kit\'s\n'
     "budget.py, which came from runkit/family-probe/budget.py ([D9] B-7), with the rule changes named below (R-91: which\n"
     "pods count and at what price; R-93: a pod id recorded in two kit folders). The caps it reads come from this kit and\n"
     "from every kit folder beside it (KITS_GLOB).\n")
edit("budget.py", "at PLANNING_PRICE (gateb_rules.PLANNING_PRICE_USD, [D20])",
     "at PLANNING_PRICE (stage1_rules.PLANNING_PRICE_USD, [D20])")
edit("budget.py",
     '    """This kit and every family-probe working copy beside it (tmp/family-probe-*)."""\n',
     '    """This kit\'s folder and every folder beside it that one of KITS_GLOB\'s patterns matches: family-probe-* (this\n'
     "    kit's own working copies are among them), gate-b-olmo* and stage1-olmo*.\"\"\"\n")
edit("budget.py",
     "    sorts last (R-93, VM-8). The caps are compared as times, and if one of them cannot be read as a time with a zone\n"
     "    the comparison raises (TypeError or ValueError): budget.py then ends non-zero (not the guard's own exit 3), which\n"
     '    every caller takes as a refusal, for a stopped pod too (R-94, VX-4: the safe side, kept on purpose)."""\n',
     "    sorts last (R-93, VM-8). The caps are compared as times. If exactly one of the two has no zone, or one is not a\n"
     "    time, the comparison raises (TypeError or ValueError): budget.py then ends non-zero (not the guard's own exit 3),\n"
     "    which every caller takes as a refusal, for a stopped pod too (R-94, VX-4: the safe side, kept on purpose). Two\n"
     "    caps that both have no zone compare as written, with no error here (fix round 6, VY-4): the guard then refuses\n"
     '    only for a counted pod (hours_left() raises TypeError for a cap without a zone), not for a stopped one."""\n')
edit("budget.py",
     '    """Upper bound of a RUNNING pod\'s remaining hours: until its recorded cap, or CAP_FALLBACK_H when no cap is\n'
     '    recorded OR the recorded cap has passed (a pod still running after its cap means its stop timer failed)."""\n',
     '    """Upper bound of a counted pod\'s remaining hours (since R-91 every pod that counts_as_running(): RUNNING,\n'
     "    PROVISIONING, STARTING, ERROR, an unknown or a missing status): until its recorded cap, or CAP_FALLBACK_H when no\n"
     "    cap is recorded OR the recorded cap has passed (a pod still up after its cap means its stop timer failed). A cap\n"
     '    without a zone raises TypeError (the clock has one): the guard then ends non-zero, a refusal."""\n')

# ------------------------------------------------------------------------------------------------------------ README.md
edit("README.md",
     "caps; if one of those caps is not a time with a zone, the guard refuses. Everything else in this section is the\n"
     "stage-1 kit's.\n",
     "caps; if one of those caps is not a time with a zone, the guard refuses. (Fix round 6: two caps that BOTH have no\n"
     "zone compare as written; the guard then refuses only when that pod is counted, not when it is stopped.) Everything\n"
     "else in this section is the stage-1 kit's.\n")
edit("README.md",
     "rounds 2's to 5's, the `test_r91_f3_*`, `test_r91_f4_*` and `test_r91_f5_*` tests), against",
     "rounds 2's to 6's, the `test_r91_f3_*`, `test_r91_f4_*`, `test_r91_f5_*` and `test_r91_f6_*` tests), against")
edit("README.md",
     "`R91-m-*`, its fix rounds 1 to 3's `R91F1-m-*`, `R91F2-m-*` and `R91F3-m-*`, fix round 4's `R93-m-*` and fix\n"
     "round 5's `R94-m-*`).\n",
     "`R91-m-*`, its fix rounds 1 to 3's `R91F1-m-*`, `R91F2-m-*` and `R91F3-m-*`, fix round 4's `R93-m-*` and fix\n"
     "rounds 5's and 6's `R94-m-*`).\n")

# ---------------------------------------------------------------------------------------------- tests/test_rules_78b.py
edit("tests/test_rules_78b.py",
     "    assert outcome(1e25, 1) is True and outcome(-1e25, 1) is False       # the largest size the cents hold still answers\n",
     "    assert outcome(1e25, 1) is True and outcome(-1e25, 1) is False       # a size the cents hold still answers\n"
     "    # Fix round 6 (VY-6): the edge is 1e26 itself, not a size some way under it (a rule that refuses from 5e25 fails\n"
     "    # here). Just under 1e26 answers, as the balance (both signs) and as cap x price; 1e26 is refused (above).\n"
     "    assert outcome(9.99e25, 1) is True and outcome(-9.99e25, 1) is False\n"
     "    assert outcome(1.0, 9.99e25, price=1.0) is False and outcome(1.0, 1.0, price=9.99e25) is False\n"
     "    assert outcome(9.999999999999999e25, 1) is True and outcome(1.0, 9.999999999999999e25, price=1.0) is False\n")

# ---------------------------------------------------------------------------------------------- tests/test_gated_78b.py
T = "tests/test_gated_78b.py"
# VY-1: the fake GraphQL reply's made-up spend limit (four lines; two find texts, each twice)
edit(T, '                                                                  "spendLimit": 80}}}).encode())\n',
     '                                                                  "spendLimit": 55}}}).encode())\n', count=2)
edit(T, 'assert saved["myself"] == {"clientBalance": 12.5, "currentSpendPerHr": 1.79, "spendLimit": 80}',
     'assert saved["myself"] == {"clientBalance": 12.5, "currentSpendPerHr": 1.79, "spendLimit": 55}', count=2)
edit(T,
     "def _run_account(w, monkeypatch) -> tuple:\n"
     '    """account.py as it runs (a script: its work is at module level), with the balance on a fake GraphQL reply:\n'
     '    (its exit text, or "no exit"; account-latest.json)."""\n',
     "def _run_account(w, monkeypatch) -> tuple:\n"
     '    """account.py as it runs (a script: its work is at module level), with the balance on a fake GraphQL reply:\n'
     '    (its exit text, or "no exit"; account-latest.json). The reply\'s three values are made up (fix round 6, VY-1:\n'
     '    none is a figure of the account; R-94)."""\n')
# VY-3: the assert before the two other reads of price-guard-stop.json
edit(T,
     '        guard = json.loads((w.root / "hosts" / name / "price-guard-stop.json").read_text())\n',
     '        assert (w.root / "hosts" / name / "price-guard-stop.json").exists()    # fix round 6 (VY-3), as VX-5\'s assert\n'
     '        guard = json.loads((w.root / "hosts" / name / "price-guard-stop.json").read_text())\n')
edit(T,
     '    assert fake.sent("action") == [("POST", "/pods/pod-synthetic/action", {"action": "stop"})]\n'
     '    guard = json.loads((folder / "price-guard-stop.json").read_text())\n'
     '    assert set(guard) == {"utc", "costPerHr", "stop"} and guard["costPerHr"] == price\n',
     '    assert fake.sent("action") == [("POST", "/pods/pod-synthetic/action", {"action": "stop"})]\n'
     '    assert (folder / "price-guard-stop.json").exists()        # fix round 6 (VY-3): a missing file fails on this assert\n'
     '    guard = json.loads((folder / "price-guard-stop.json").read_text())\n'
     '    assert set(guard) == {"utc", "costPerHr", "stop"} and guard["costPerHr"] == price\n')

# VY-2: the new flush test, before VM-8's test
VY2 = '''def test_r91_f6_the_line_of_a_stop_whose_action_v2_refused_is_on_disk_before_the_next_pods_stop_starts(wo, monkeypatch):
    """Fix round 6 (VY-2; the round-5 re-verifier's probe test). The 255 s case that orphan()'s docstring gives as the
    reason for the flush: v2 answers 409 to the stop of a pod in ERROR, so the kit makes its 5 tries (135 s of sleeps)
    and its 12 reads (120 s). RX-7's test has that pod last; here it is listed FIRST. When the next pod's stop action
    arrives, the ERROR pod's whole line (status 409, 5 attempts, ``confirmed`` false) is in orphans.jsonl: the flush
    does not depend on whether v2 ACCEPTED the stop action. The error's text reaches no line."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    pod_name = host.name_of(name)
    path = w.root / "hosts" / name / "orphans.jsonl"
    conflict = (409, {"title": "Conflict", "status": 409, "detail": "not valid for ERROR " + ENV_CANARY})
    fake = FakeRunpod([v2_pod("pod-failed", pod_name, "ERROR", actions=["start", "terminate"]),
                       v2_pod("pod-ok", pod_name, "RUNNING")],
                      answers={"action": [conflict] * 5}).install(monkeypatch, host)
    on_disk = []
    fake.at_action = lambda pod_id: on_disk.append((pod_id, path.read_text() if path.exists() else None))
    with pytest.raises(SystemExit, match=r"NOT every stop is confirmed: stop confirmed for 1 of 2 \\(orphans\\.jsonl\\)$"):
        host.reconcile(name)
    assert [pod_id for pod_id, _ in on_disk] == ["pod-failed"] * 5 + ["pod-ok"]
    assert fake.slept == [5, 10, 20, 40, 60] + [10] * 12 and sum(fake.slept) == 255     # before pod-ok's stop starts
    assert all(text == "" for _, text in on_disk[:5])                    # nothing of the ERROR pod before its stop ends
    at_next = on_disk[-1][1]                                             # the file as pod-ok's stop action found it
    assert at_next is not None and at_next.endswith("\\n") and at_next.count("\\n") == 1
    line = json.loads(at_next)
    assert (line["id"], line["stop"]["status"], line["stop"]["attempts"], line["stop"]["desiredStatus"],
            line["stop"]["confirmed"]) == ("pod-failed", 409, 5, "ERROR", False)
    final = path.read_text()
    assert final.startswith(at_next) and final.count("\\n") == 2 and ENV_CANARY not in final
    entries = [json.loads(entry) for entry in final.splitlines()]
    assert [(e["id"], e["stop"]["status"], e["stop"]["confirmed"]) for e in entries] == \\
        [("pod-failed", 409, False), ("pod-ok", 200, True)]
    assert [p["status"] for p in fake.pods] == ["ERROR", "EXITED"]
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)


'''
edit(T, "def test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap(wo, monkeypatch, capsys):\n",
     VY2 + "def test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap(wo, monkeypatch, capsys):\n")

# VY-4: the new test on caps without a zone, before the lock test
VY4 = '''NO_ZONE_RECORDS = ("both folders, later cap read first", "both folders, later cap read last", "one folder")


@pytest.mark.parametrize("records", NO_ZONE_RECORDS)
@pytest.mark.parametrize("status", ["RUNNING", "EXITED"])
def test_r91_f6_caps_without_a_zone_compare_and_the_guard_refuses_only_for_a_counted_pod(wo, monkeypatch, capsys,
                                                                                          status, records):
    """Fix round 6 (VY-4): what caps_by_pod_id()'s and hours_left()'s docstrings say about a cap WITHOUT a zone. When
    one pod id is recorded in two kit folders and BOTH caps have no zone, the comparison does not raise (two times
    without a zone compare): the later one is kept, in both folder orders. The guard then refuses only for a COUNTED
    pod: hours_left() raises TypeError (the clock has a zone, the cap has none), the error leaves main() (the process
    ends with a traceback and exit 1: non-zero, and not the guard's own 3), nothing is printed and no
    budget-checks.jsonl line is written. For a stopped pod (EXITED) no cap is set against the clock, and the check
    answers. A single record whose cap has no zone gives the same two outcomes. So "for a stopped pod too" (R-94,
    VX-4) holds when exactly one of two caps has no zone, not when both have none. No money effect: a stopped pod
    is not counted, and a counted pod refuses. With the zone written into the same records the counted pod counts
    to its later cap and the check answers: the refusal comes from the missing zone alone."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-twice", "recorded-twice", status, cost=2.0)],
                                              balance=1000.5)
    _fixed_clock(monkeypatch, budget)                         # 12:00 UTC: the caps are 9 h and 10 h after it
    earlier, later = "2026-11-27T21:00:00", "2026-11-27T22:00:00"
    here, last = w.root, w.root.parent / "stage1-olmo"
    placed = {NO_ZONE_RECORDS[0]: ((here, later), (last, earlier)), NO_ZONE_RECORDS[1]: ((here, earlier), (last, later)),
              NO_ZONE_RECORDS[2]: ((here, later),)}[records]

    def write(zone: str) -> None:
        for kit_root, cap in placed:
            write_json(kit_root / "hosts" / "h1" / "pod.json", {"id": "pod-twice", "name": "recorded-twice",
                                                                "cap_stop_utc": cap + zone})
    write("")
    order = [p.name for p in budget.kit_folders()]
    assert here.name in order and (len(placed) == 1 or order.index(here.name) < order.index("stage1-olmo"))
    assert _or_raised(budget.caps_by_pod_id, (TypeError, ValueError)) == {"pod-twice": later}       # no error here
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])    # $1.85 of $1000.50: allowed, but for the cap
    done = _or_raised(budget.main, (TypeError, ValueError))
    printed = capsys.readouterr().out
    clock = budget.dt.datetime.now(budget.dt.timezone.utc)
    assert _or_raised(lambda: budget.hours_left(later, clock), (TypeError, ValueError)) == {"raised": "TypeError"}
    if status == "RUNNING":
        assert done == {"raised": "TypeError"}                               # never 0, never 3
        assert printed == "" and not (w.root / "budget-checks.jsonl").exists()
    else:
        assert done == 0
        answer = json.loads(printed)
        assert answer["allowed"] is True and answer["committed_upper_usd"] == 0.0
    # The same records with their zone written: the later cap is 10 h ahead, so a counted pod counts 10 h at $2.
    write("+00:00")
    assert budget.caps_by_pod_id() == {"pod-twice": later + "+00:00"} and budget.hours_left(later + "+00:00", clock) == 10.0
    assert budget.main() == 0
    answer = json.loads(capsys.readouterr().out)
    assert answer["allowed"] is True and answer["committed_upper_usd"] == (20.0 if status == "RUNNING" else 0.0)
    assert fake.sent("action") == [] and fake.sent("create") == []


'''
edit(T, "def test_r91_f4_the_budget_lock_is_exclusive_and_is_released(wo, monkeypatch, tmp_path):\n",
     VY4 + "def test_r91_f4_the_budget_lock_is_exclusive_and_is_released(wo, monkeypatch, tmp_path):\n")

# VY-5: the documents test of round 5: its docstring, the three docstring sentences, the removed words
edit(T,
     '    billing mode\'s value is such a word). budget.py\'s docstring no longer points to the README for values. And every\n'
     '    kit file that names the create of that date names it with the one phrase "the account\'s last create (24 Nov\n'
     '    2026, over REST v2)": no kit file names the folder, the kit or the host that made it."""\n',
     '    billing mode\'s value is such a word). budget.py\'s docstring no longer points to the README for values. And every\n'
     '    kit file that names the create of that date names it with the one phrase "the account\'s last create (24 Nov\n'
     '    2026, over REST v2)".\n\n'
     '    Fix round 6 (VY-5). The same "no digit" rule holds for the three docstring sentences on the two routes (in\n'
     '    budget.py, host.py and account.py), and no kit text file holds the words that point 7 removed after the phrase\n'
     '    (built here from two parts, so that this file does not hold them). What this test does NOT hold: that no kit\n'
     '    file holds a figure of the account outside these sentences and outside a field name\'s place (the test would\n'
     '    have to hold the figures), and that no kit file names the folder, the worktree, the kit or the host that made\n'
     '    that create in other words (a name in a test would be such a pointer). The merge grep holds those two."""\n')
edit(T,
     '    assert "has the values" not in budget_text and "README.md" not in budget_text\n',
     '    assert "has the values" not in budget_text and "README.md" not in budget_text\n'
     '    sentences = {"budget.py": ("REST v2 has a balance route too", "this file does not call them."),\n'
     '                 "host.py": ("REST v2 has a balance route too", "and the kit does not call it."),\n'
     '                 "account.py": ("The balance stays on GraphQL", "is the fallback and is not called).")}\n'
     '    for name, (first, last) in sentences.items():         # fix round 6 (VY-5): the docstring sentences on the routes\n'
     '        body = " ".join((KIT / name).read_text().split())\n'
     '        assert (body.count(first), body.count(last)) == (1, 1) and body.index(first) < body.index(last), name\n'
     '        part = body[body.index(first):body.index(last) + len(last)]\n'
     '        assert "/billing/balance" in part and "28 Nov 2026" in part and len(part) < 400, name\n'
     '        for allowed in ("28 Nov 2026", "/v2/", "REST v2", "answered 200", "R-91"):\n'
     '            part = part.replace(allowed, " ")\n'
     '        assert not re.search(r"\\d", part), (name, re.findall(r"\\S*\\d\\S*", part))\n'
     '        assert not set(\'{}"=\') & set(part) and set(re.findall(r"\\b[A-Z]{2,}\\b", part)) <= {"REST", "GET"}, name\n')
edit(T,
     '    skipped = {"hosts", "tmp", "retrieved", "__pycache__", ".pytest_cache"}\n'
     '    named = {}\n',
     '    removed = " ".join(("another kit", "of this project"))    # fix round 6 (VY-5): the words point 7 removed\n'
     '    skipped = {"hosts", "tmp", "retrieved", "__pycache__", ".pytest_cache"}\n'
     '    named = {}\n')
edit(T,
     '        body = " ".join(path.read_text(errors="replace").split())\n'
     '        if date in body:\n',
     '        body = " ".join(path.read_text(errors="replace").split())\n'
     '        assert removed not in body.lower(), str(rel)\n'
     '        if date in body:\n')

# VY-7 (and the README lines of this round): a new documents test, before section 5
VY7 = '''def test_r91_f6_budget_pys_docstrings_and_the_readme_say_what_this_kits_code_does():
    """Fix round 6 (VY-7, VY-4). Four sentences that budget.py carried over from the stage-1 kit's file were stale
    against this kit's code: the header (the Gate B kit, "its rule unchanged"), the planning price's module (this kit
    has no gateb_rules.py; the constants come from stage1_rules), kit_folders() (KITS_GLOB has three patterns, not
    one) and hours_left() (since R-91 it is called for every counted pod, not for a RUNNING one only). VY-4:
    caps_by_pod_id()'s docstring and the README's "Money" lines say what holds for two caps without a zone. The
    README names this round's tests."""
    import ast
    source = (KIT / "budget.py").read_text()
    tree = ast.parse(source)
    head = " ".join(ast.get_docstring(tree).split())
    docs = {node.name: " ".join((ast.get_docstring(node) or "").split()) for node in tree.body
            if isinstance(node, ast.FunctionDef)}
    assert head.startswith("Budget guard for the 7-8B kit (administrative; reads the account, changes nothing).")
    assert "Gate B kit" not in head and "its rule unchanged" not in head and "R-91" in head and "R-93" in head
    assert "gateb_rules" not in source and not (KIT / "gateb_rules.py").exists() and (KIT / "stage1_rules.py").exists()
    assert "\\nimport stage1_rules as rules" in source and "PLANNING_PRICE = rules.PLANNING_PRICE_USD" in source
    assert "at PLANNING_PRICE (stage1_rules.PLANNING_PRICE_USD, [D20])" in head
    globs = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
             and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "KITS_GLOB"]
    assert globs == [("family-probe-*", "gate-b-olmo*", "stage1-olmo*")]
    assert all(pattern in docs["kit_folders"] for pattern in globs[0]) and "KITS_GLOB" in docs["kit_folders"]
    left = docs["hours_left"]
    assert left.startswith("Upper bound of a counted pod's remaining hours") and "RUNNING pod's" not in left
    assert all(status in left for status in ("RUNNING", "PROVISIONING", "STARTING", "ERROR")) and "TypeError" in left
    assert "hours = hours_left(caps.get(p.get(\\"id\\")), now)" in source          # the one call: after counts_as_running
    caps = docs["caps_by_pod_id"]
    assert "If exactly one of the two has no zone, or one is not a time, the comparison raises" in caps
    assert "Two caps that both have no zone compare as written" in caps and "only for a counted pod" in caps
    readme = " ".join((KIT / "README.md").read_text().split())
    assert ("if one of those caps is not a time with a zone, the guard refuses. (Fix round 6: two caps that BOTH have "
            "no zone compare as written; the guard then refuses only when that pod is counted, not when it is "
            "stopped.)") in readme
    assert "`test_r91_f6_*`" in readme and "rounds 2's to 6's" in readme and "rounds 5's and 6's `R94-m-*`" in readme


'''
edit(T, "# ===== 5. orchestrate.py: the gated step and the stdin hand-over =======================================================\n",
     VY7 + "# ===== 5. orchestrate.py: the gated step and the stdin hand-over =======================================================\n")

texts, problems = {}, []
for name, edits in EDITS.items():
    text = (kit / name).read_text()
    for find, replace, count in edits:
        if text.count(find) != count:
            problems.append((name, find[:70], text.count(find), count))
        text = text.replace(find, replace)
    texts[name] = text
if problems:
    for p in problems:
        print("NOT AS EXPECTED:", p)
    sys.exit(1)
for name, text in texts.items():
    if name.endswith(".py"):
        compile(text, name, "exec")
    (kit / name).write_text(text)
    print(name, len(EDITS[name]), "edits")
