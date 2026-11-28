"""R-91 fix round 7 (ruling R-95; the round-6 re-verifier's VZ-1 to VZ-5 and the stale counts): every text change of
this round to the kit's documents, docstrings, comments and tests, each as one find text that must occur exactly ONCE
(nothing is written unless all do).
    python3 edit_7.py KIT
The gated mutation spec is changed by add_fix7_mutants.py."""
import pathlib, sys

kit = pathlib.Path(sys.argv[1])
EDITS = {}


def edit(name, find, replace):
    EDITS.setdefault(name, []).append((find, replace))


# ------------------------------------------------------------------------------------------- host.py (a docstring only)
edit("host.py",
     '    """What api() returns in place of a reply\'s body when a call fails. It is built in api() only and holds no text of\n'
     '    a reply: {"error": {"fields": [...]}} for an HTTP error, {"error": "<exception class>"} without a reply."""\n',
     '    """What api() returns in place of a reply\'s body when a call fails. It holds no text of a reply, and it is built in\n'
     '    three places: twice in api(), {"error": {"fields": [...]}} for an HTTP error and {"error": "<exception class>"}\n'
     '    without a reply; and once in create(), {"error": "not a created pod"} (a fixed text), for create-result.json when\n'
     '    the create\'s status is not 200 or 201 and its reply\'s body is not a Failure."""\n')

# ----------------------------------------------------------------------------- budget.py (docstrings and one comment)
edit("budget.py",
     "CAP_FALLBACK_H = 15.0              # the largest probe cap: a running pod with no known cap counts at 15 h\n",
     "CAP_FALLBACK_H = 15.0              # a counted pod with no known cap counts at 15 h\n")
edit("budget.py",
     '    """An exclusive lock shared by every family-probe kit beside this one (blocks until it is free)."""\n',
     '    """An exclusive lock on the one lock file beside the kits (LOCK_NAME): every kit folder that KITS_GLOB matches\n'
     '    takes the same file (blocks until it is free)."""\n')
edit("budget.py",
     "    sorts last (R-93, VM-8). The caps are compared as times. If exactly one of the two has no zone, or one is not a\n"
     "    time, the comparison raises (TypeError or ValueError): budget.py then ends non-zero (not the guard's own exit 3),\n"
     "    which every caller takes as a refusal, for a stopped pod too (R-94, VX-4: the safe side, kept on purpose). Two\n"
     "    caps that both have no zone compare as written, with no error here (fix round 6, VY-4): the guard then refuses\n"
     '    only for a counted pod (hours_left() raises TypeError for a cap without a zone), not for a stopped one."""\n',
     "    sorts last (R-93, VM-8). The caps are compared as times, in two places: a recorded cap with the stop time of the\n"
     "    cap-override.json in its host folder, and the caps of one pod id in two kit folders (each after its override).\n"
     "    A comparison raises TypeError when exactly one of its two times has a zone, and ValueError when one of them is\n"
     "    a text that is not a time: budget.py then ends non-zero (not the guard's own exit 3), which every caller takes\n"
     "    as a refusal, for a stopped pod too, because the records are compared before any pod's status is looked at\n"
     "    (R-94, VX-4: the safe side, kept on purpose). Two times that both have no zone compare as written, with no\n"
     "    error. So, for a cap without a zone (fix round 6, VY-4; fix round 7, VZ-5):\n"
     "    (a) exactly one of the two caps of one pod id has no zone, or one of them is not a time: this function raises,\n"
     "        and the guard refuses for a counted pod and for a stopped one;\n"
     "    (b) both caps of one pod id have no zone, and no cap-override.json with a zone lies beside either: they compare\n"
     "        as written, the later one is kept, and the guard refuses only for a counted pod (hours_left() raises\n"
     "        TypeError for a cap without a zone), not for a stopped one;\n"
     "    (c) a cap without a zone in a host folder that also holds a cap-override.json (host.py extend-cap saves the pod\n"
     "        timer's stop time there; the timer writes it with a zone): the override's comparison raises, with one record\n"
     "        of the pod id or with two, and the guard refuses for a stopped pod too.\n"
     "    A cap that meets no comparison (one record, no override) is not read as a time here: hours_left() reads it, for\n"
     '    a counted pod only."""\n')

# ------------------------------------------------------------------------------------------------------------ README.md
edit("README.md",
     "caps; if one of those caps is not a time with a zone, the guard refuses. (Fix round 6: two caps that BOTH have no\n"
     "zone compare as written; the guard then refuses only when that pod is counted, not when it is stopped.) Everything\n"
     "else in this section is the stage-1 kit's.\n",
     "caps; if one of those caps is not a time with a zone, the guard refuses. (For a counted pod: always. For a stopped\n"
     "pod: whenever a comparison in `budget.caps_by_pod_id()` raises; none does for two caps that both have no zone and\n"
     "have no `cap-override.json` beside them. That function's docstring has the cases.) Everything else in this section\n"
     "is the stage-1 kit's.\n")
edit("README.md",
     "rounds 2's to 6's, the `test_r91_f3_*`, `test_r91_f4_*`, `test_r91_f5_*` and `test_r91_f6_*` tests), against",
     "rounds 2's to 7's, the `test_r91_f2_*`, `test_r91_f3_*`, `test_r91_f4_*`, `test_r91_f5_*`, `test_r91_f6_*` and\n"
     "`test_r91_f7_*` tests), against")
edit("README.md",
     "`R91-m-*`, its fix rounds 1 to 3's `R91F1-m-*`, `R91F2-m-*` and `R91F3-m-*`, fix round 4's `R93-m-*` and fix\n"
     "rounds 5's and 6's `R94-m-*`).\n",
     "`R91-m-*`, its fix rounds 1 to 3's `R91F1-m-*`, `R91F2-m-*` and `R91F3-m-*`, fix round 4's `R93-m-*`, fix\n"
     "rounds 5's and 6's `R94-m-*` and fix round 7's `R95-m-*`).\n")

# ------------------------------------------------------------------------------- RULES-78B.md (R-95 item 6: two counts)
edit("RULES-78B.md",
     "22 (PP14: the idle-storage pods and lines); a last no-bytecode check. 36 tests. |\n",
     "22 (PP14: the idle-storage pods and lines); a last no-bytecode check. 36 tests; with the later rounds' tests 23 to "
     "46 (36 more) the file holds 72 (counted 28 Nov 2026). |\n")
edit("RULES-78B.md",
     "and K4a's 23 (ids `K4-m-*`: PP16, DK-3, PP14): 103, in the stage-1 kit's spec form. |\n",
     "and K4a's 23 (ids `K4-m-*`: PP16, DK-3, PP14): 103; with the later rounds' 154 the spec holds 257 (counted 28 Nov "
     "2026), in the stage-1 kit's spec form. |\n")

# ------------------------------------------------------------------------------------------- tests/test_gated_78b.py
T = "tests/test_gated_78b.py"

# VZ-1: the test that ends the series of flush tests, after fix round 6's flush test and before the caps tests.
edit(T,
     '    assert [p["status"] for p in fake.pods] == ["ERROR", "EXITED"]\n'
     '    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)\n'
     "\n"
     "\n"
     "def test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap(wo, monkeypatch, capsys):\n",
     '    assert [p["status"] for p in fake.pods] == ["ERROR", "EXITED"]\n'
     '    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)\n'
     "\n"
     "\n"
     'STOP_KINDS = ("no usable reply", "refused with 409", "accepted, never confirmed", "confirmed")\n'
     "\n"
     "\n"
     '@pytest.mark.parametrize("first", range(len(STOP_KINDS)), ids=["listed first: " + kind for kind in STOP_KINDS])\n'
     "def test_r91_f7_the_line_of_every_kind_of_stop_is_on_disk_before_each_later_pods_stop_starts(wo, monkeypatch, first):\n"
     '    """Fix round 7 (R-95 item 1; VZ-1, from the round-6 re-verifier\'s probe): the test that ends the series of flush\n'
     "    tests. Rounds 4, 5 and 6 each held the flush for the one kind of stop that was named; a change that flushes a line\n"
     "    only when the pod's status was read passed them all. Here four pods of the host's name stand in ONE listing, one\n"
     "    per kind of stop_id() result:\n"
     "      - no usable reply: the stop action answers 503 five times and every read answers 503 (the API is down), so\n"
     "        the result has status 503, 5 attempts and desiredStatus None (255 s of sleeps);\n"
     "      - refused with 409: a pod in ERROR, five 409 replies, 12 reads of ERROR (255 s);\n"
     "      - accepted, never confirmed: the action is taken (200) and the pod reads RUNNING 12 times (120 s);\n"
     "      - confirmed: the action is taken and the first read is EXITED (no sleep).\n"
     "    At EVERY stop action of a later pod (each of its tries), orphans.jsonl holds every earlier pod's whole line and\n"
     "    nothing else: the flush depends on nothing that the stop gave. The four cases turn the listing, so each kind\n"
     "    stands in each place and is followed by a later pod in three of them. The file's lines and their order are as\n"
     '    before, no error text reaches a line, and nothing is deleted or terminated."""\n'
     "    w = wo\n"
     '    host = importlib.import_module("host")\n'
     "    name = host_of(w)\n"
     "    pod_name = host.name_of(name)\n"
     '    path = w.root / "hosts" / name / "orphans.jsonl"\n'
     '    conflict = (409, {"title": "Conflict", "status": 409, "detail": "not valid for ERROR " + ENV_CANARY})\n'
     '    down = (503, {"title": "Service Unavailable", "status": 503, "detail": "down " + ENV_CANARY})\n'
     "    tries = [5, 10, 20, 40, 60]                            # the sleeps after five stop actions that were not taken\n"
     "    # kind -> the pod's id; its status in the listing; its status after a stop action that v2 takes; the forced\n"
     "    # replies to its stop actions and to its reads (None: the fake's usual reply); the sleeps of its stop; and its\n"
     "    # line's stop result (status, attempts, desiredStatus, confirmed).\n"
     "    kinds = {\n"
     '        "no usable reply": ("pod-unseen", "RUNNING", None, [down] * 5, [down] * 12, tries + [10] * 12,\n'
     "                            (503, 5, None, False)),\n"
     '        "refused with 409": ("pod-failed", "ERROR", None, [conflict] * 5, [None] * 12, tries + [10] * 12,\n'
     '                             (409, 5, "ERROR", False)),\n'
     '        "accepted, never confirmed": ("pod-stays", "RUNNING", "RUNNING", [None], [None] * 12, [10] * 12,\n'
     '                                      (200, 1, "RUNNING", False)),\n'
     '        "confirmed": ("pod-ok", "RUNNING", "EXITED", [None], [None], [], (200, 1, "EXITED", True)),\n'
     "    }\n"
     "    assert tuple(kinds) == STOP_KINDS\n"
     "    order = [kinds[kind] for kind in STOP_KINDS[first:] + STOP_KINDS[:first]]\n"
     "    ids = [pod_id for pod_id, *_ in order]\n"
     '    pods = [v2_pod(pod_id, pod_name, listed, **({"actions": ["start", "terminate"]} if listed == "ERROR" else {}))\n'
     "            for pod_id, listed, *_ in order]\n"
     '    answers = {"action": [reply for *_, actions, _, _, _ in order for reply in actions],\n'
     '               "read": [reply for *_, reads, _, _ in order for reply in reads]}\n'
     "    fake = FakeRunpod(pods, answers=answers).install(monkeypatch, host)\n"
     "    after = {pod_id: status for pod_id, _, status, *_ in order}\n"
     "    on_disk = []\n"
     "\n"
     "    def at_action(pod_id):\n"
     "        on_disk.append((pod_id, path.read_text() if path.exists() else None))\n"
     "        if after[pod_id] is not None:\n"
     "            fake.after_stop = after[pod_id]\n"
     "    fake.at_action = at_action\n"
     '    with pytest.raises(SystemExit, match=r"NOT every stop is confirmed: stop confirmed for 1 of 4 \\(orphans\\.jsonl\\)$"):\n'
     "        host.reconcile(name)\n"
     "    assert [pod_id for pod_id, _ in on_disk] == [pod_id for pod_id, *_, actions, _, _, _ in order for _ in actions]\n"
     '    assert len(fake.sent("action")) == 12 and len(fake.sent("read")) == 37 and not fake.answers["action"]\n'
     '    assert not fake.answers["read"] and fake.slept == [seconds for *_, slept, _ in order for seconds in slept]\n'
     "    assert sum(fake.slept) == 255 + 255 + 120\n"
     "    final = path.read_text()\n"
     '    assert final.count("\\n") == 4 and final.endswith("\\n") and ENV_CANARY not in final\n'
     "    entries = [json.loads(entry) for entry in final.splitlines()]\n"
     '    assert [(e["id"], e["stop"]["status"], e["stop"]["attempts"], e["stop"]["desiredStatus"], e["stop"]["confirmed"])\n'
     "            for e in entries] == [(pod_id, *stop) for pod_id, *_, stop in order]\n"
     '    assert all(list(e) == ["utc", "id", "name", "why", "stop"] and e["name"] == pod_name for e in entries)\n'
     "    # What each stop action found on disk: the whole lines of the pods before its own pod, and no other byte.\n"
     "    lines = final.splitlines(keepends=True)\n"
     '    assert [text for _, text in on_disk] == ["".join(lines[:ids.index(pod_id)]) for pod_id, _ in on_disk]\n'
     "    found = {}\n"
     "    for pod_id, text in on_disk:                              # the first action of each pod: the ids of the lines\n"
     '        found.setdefault(pod_id, [json.loads(entry)["id"] for entry in (text or "").splitlines()])\n'
     "    assert found == {pod_id: ids[:place] for place, pod_id in enumerate(ids)}\n"
     '    assert {p["id"]: p["status"] for p in fake.pods} == {"pod-unseen": "RUNNING", "pod-failed": "ERROR",\n'
     '                                                        "pod-stays": "RUNNING", "pod-ok": "EXITED"}\n'
     '    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)\n'
     "\n"
     "\n"
     "def test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap(wo, monkeypatch, capsys):\n")

# VZ-5: the f6 test's docstring names the case its records do not have.
edit(T,
     '    answers. A single record whose cap has no zone gives the same two outcomes. So "for a stopped pod too" (R-94,\n'
     "    VX-4) holds when exactly one of two caps has no zone, not when both have none. No money effect: a stopped pod\n"
     "    is not counted, and a counted pod refuses. With the zone written into the same records the counted pod counts\n"
     '    to its later cap and the check answers: the refusal comes from the missing zone alone."""\n',
     '    answers. A single record whose cap has no zone gives the same two outcomes. So "for a stopped pod too" (R-94,\n'
     "    VX-4) holds when exactly one of two caps has no zone, not when both have none. No money effect: a stopped pod\n"
     "    is not counted, and a counted pod refuses. With the zone written into the same records the counted pod counts\n"
     "    to its later cap and the check answers: the refusal comes from the missing zone alone. Fix round 7 (VZ-5): all\n"
     "    of this is for host folders WITHOUT a cap-override.json, as these are. With one, the override's comparison\n"
     "    raises for a stopped pod too (case (c) of caps_by_pod_id()'s docstring; the test below holds it).\"\"\"\n")

# VZ-5: case (c) held by one test, after the f6 caps test and before the lock test.
edit(T,
     '    assert fake.sent("action") == [] and fake.sent("create") == []\n'
     "\n"
     "\n"
     "def test_r91_f4_the_budget_lock_is_exclusive_and_is_released(wo, monkeypatch, tmp_path):\n",
     '    assert fake.sent("action") == [] and fake.sent("create") == []\n'
     "\n"
     "\n"
     '@pytest.mark.parametrize("override", ["2026-11-27T22:00:00.000+00:00", "2026-11-27T22:00:00Z"], ids=["+00:00", "Z"])\n'
     '@pytest.mark.parametrize("records", ["one folder", "two folders"])\n'
     '@pytest.mark.parametrize("status", ["RUNNING", "EXITED"])\n'
     "def test_r91_f7_a_cap_without_a_zone_beside_a_cap_override_makes_the_guard_refuse_for_a_stopped_pod_too(\n"
     "        wo, monkeypatch, capsys, status, records, override):\n"
     '    """Fix round 7 (R-95 item 5; VZ-5, from the round-6 re-verifier\'s probe): case (c) of caps_by_pod_id()\'s\n'
     "    docstring, held as R-94's test holds case (a). The lead's decision: no code change, the refusal is the safe side.\n"
     "    A recorded cap WITHOUT a zone lies in a host folder that also holds a cap-override.json whose stop time has a\n"
     "    zone (the pod timer writes +00:00; the kit also reads a Z). The comparison of the recorded cap with the override\n"
     "    raises TypeError in caps_by_pod_id(), with one record of the pod id or with two (the second record's cap has no\n"
     "    zone either, so without the override the two would compare: case (b)). So ``budget.py check`` gives no answer\n"
     "    for a RUNNING pod AND for an EXITED one: the error leaves main() (never 0, never the guard's own 3), nothing is\n"
     "    printed and no budget-checks.jsonl line is written. Two controls show that the override's comparison alone\n"
     "    does it: without the override file the same records give case (b) (only the counted pod refuses), and with the\n"
     '    zone written into the recorded caps the check answers and the counted pod counts to the override\'s time."""\n'
     "    w = wo\n"
     '    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-twice", "recorded-twice", status, cost=2.0)],\n'
     "                                              balance=1000.5)\n"
     "    _fixed_clock(monkeypatch, budget)                         # 12:00 UTC: the override's stop is 10 h after it\n"
     '    here, last = w.root, w.root.parent / "stage1-olmo"\n'
     '    recorded, other = "2026-11-27T21:00:00", "2026-11-27T20:00:00"\n'
     '    override_file = here / "hosts" / "h1" / "cap-override.json"\n'
     "\n"
     "    def write(zone: str) -> None:\n"
     '        write_json(here / "hosts" / "h1" / "pod.json", {"id": "pod-twice", "name": "recorded-twice",\n'
     '                                                        "cap_stop_utc": recorded + zone})\n'
     '        if records == "two folders":\n'
     '            write_json(last / "hosts" / "h1" / "pod.json", {"id": "pod-twice", "name": "recorded-twice",\n'
     '                                                            "cap_stop_utc": other + zone})\n'
     '    write("")\n'
     '    write_json(override_file, {"stop_at_utc": override})\n'
     "    order = [p.name for p in budget.kit_folders()]\n"
     '    assert here.name in order and (records == "one folder" or order.index(here.name) < order.index("stage1-olmo"))\n'
     '    assert budget.dt.datetime.fromisoformat(override.replace("Z", "+00:00")).tzinfo is not None\n'
     "    assert budget.rules.GUARD_REFUSED_EXIT == 3\n"
     '    assert _or_raised(budget.caps_by_pod_id, (TypeError, ValueError)) == {"raised": "TypeError"}\n'
     '    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])    # $1.85 of $1000.50: allowed, but for the cap\n'
     '    assert _or_raised(budget.main, (TypeError, ValueError)) == {"raised": "TypeError"}       # never 0, never 3\n'
     '    assert capsys.readouterr().out == "" and not (w.root / "budget-checks.jsonl").exists()\n'
     "    # Control 1: the same records without the override file are case (b): no error here, only a counted pod refuses.\n"
     "    override_file.unlink()\n"
     '    assert _or_raised(budget.caps_by_pod_id, (TypeError, ValueError)) == {"pod-twice": recorded}\n'
     "    done = _or_raised(budget.main, (TypeError, ValueError))\n"
     '    assert done == ({"raised": "TypeError"} if status == "RUNNING" else 0)\n'
     "    printed = capsys.readouterr().out\n"
     '    assert (printed == "") == (status == "RUNNING")\n'
     '    assert (w.root / "budget-checks.jsonl").exists() == (status == "EXITED")\n'
     "    # Control 2: the override again, and the zone written into the recorded caps: the override is the later cap (10 h\n"
     "    # ahead), the check answers, and a counted pod counts 10 h at $2.\n"
     '    write_json(override_file, {"stop_at_utc": override})\n'
     '    write("+00:00")\n'
     '    assert budget.caps_by_pod_id() == {"pod-twice": override.replace("Z", "+00:00")}\n'
     "    assert budget.main() == 0\n"
     "    answer = json.loads(capsys.readouterr().out)\n"
     '    assert answer["allowed"] is True and answer["committed_upper_usd"] == (20.0 if status == "RUNNING" else 0.0)\n'
     '    assert fake.sent("action") == [] and fake.sent("create") == []\n'
     "\n"
     "\n"
     "def test_r91_f4_the_budget_lock_is_exclusive_and_is_released(wo, monkeypatch, tmp_path):\n")

# VZ-5 and VZ-4: the f6 documents test keeps what round 7 left of its sentences; round 7's own test holds the new ones.
edit(T,
     "    one) and hours_left() (since R-91 it is called for every counted pod, not for a RUNNING one only). VY-4:\n"
     "    caps_by_pod_id()'s docstring and the README's \"Money\" lines say what holds for two caps without a zone. The\n"
     '    README names this round\'s tests."""\n',
     "    one) and hours_left() (since R-91 it is called for every counted pod, not for a RUNNING one only). VY-4:\n"
     "    caps_by_pod_id()'s docstring and the README's \"Money\" lines say what holds for two caps without a zone. The\n"
     "    README names this round's tests. Fix round 7 (VZ-5) wrote those two texts again, with the case of a\n"
     '    cap-override.json: this test keeps what is common to both wordings, and round 7\'s documents test holds the rest."""\n')
edit(T,
     '    caps = docs["caps_by_pod_id"]\n'
     '    assert "If exactly one of the two has no zone, or one is not a time, the comparison raises" in caps\n'
     '    assert "Two caps that both have no zone compare as written" in caps and "only for a counted pod" in caps\n'
     '    readme = " ".join((KIT / "README.md").read_text().split())\n'
     '    assert ("if one of those caps is not a time with a zone, the guard refuses. (Fix round 6: two caps that BOTH have "\n'
     '            "no zone compare as written; the guard then refuses only when that pod is counted, not when it is "\n'
     '            "stopped.)") in readme\n'
     '    assert "`test_r91_f6_*`" in readme and "rounds 2\'s to 6\'s" in readme and "rounds 5\'s and 6\'s `R94-m-*`" in readme\n',
     '    caps = docs["caps_by_pod_id"]\n'
     '    assert "both have no zone compare as written" in caps and "the guard refuses only for a counted pod" in caps\n'
     '    assert "hours_left() raises TypeError for a cap without a zone" in caps and "not for a stopped one" in caps\n'
     '    readme = " ".join((KIT / "README.md").read_text().split())\n'
     '    assert "if one of those caps is not a time with a zone, the guard refuses. (For a counted pod: always." in readme\n'
     '    assert "`test_r91_f6_*`" in readme and "rounds 5\'s and 6\'s `R94-m-*`" in readme\n'
     "\n"
     "\n"
     "def test_r91_f7_the_documents_say_what_the_code_does_for_a_cap_without_a_zone_a_failure_and_the_lock():\n"
     '    """Fix round 7 (R-95 items 2 to 5; VZ-2 to VZ-5): sentences only, no code line changed.\n'
     "    VZ-5: caps_by_pod_id()'s docstring states the three cases of a cap without a zone, (a) to (c), and where the\n"
     "    comparisons are; the README keeps R-94's sentence word for word, and the bracket after it is true in all three\n"
     "    (round 6's bracket, true only without a cap-override.json, is gone). The three tests in ``held_by`` hold what\n"
     "    the cases say. VZ-2: Failure's docstring names the three places it is built, and host.py builds it in three.\n"
     "    VZ-3: lock()'s docstring names the one lock file, and the budget.py of every kit whose working copies\n"
     "    KITS_GLOB matches takes a file of that one name beside the kits; CAP_FALLBACK_H's comment says a counted pod.\n"
     "    VZ-4: the README names the tests of section 4d by all their patterns, this round's among them, and every test\n"
     '    of a round lies in the section the README gives it."""\n'
     "    import ast\n"
     '    text = {name: (KIT / name).read_text() for name in ("host.py", "budget.py", "README.md")}\n'
     '    docs = {name: {node.name: " ".join((ast.get_docstring(node) or "").split()) for node in ast.parse(text[name]).body\n'
     "                   if isinstance(node, (ast.FunctionDef, ast.ClassDef))} for name in (\"host.py\", \"budget.py\")}\n"
     '    readme = " ".join(text["README.md"].split())\n'
     "    # VZ-5\n"
     '    caps = docs["budget.py"]["caps_by_pod_id"]\n'
     "    for part in (\n"
     '            "The caps are compared as times, in two places: a recorded cap with the stop time of the cap-override.json "\n'
     '            "in its host folder, and the caps of one pod id in two kit folders",\n'
     '            "A comparison raises TypeError when exactly one of its two times has a zone, and ValueError when one of them "\n'
     '            "is a text that is not a time",\n'
     '            "for a stopped pod too, because the records are compared before any pod\'s status is looked at",\n'
     '            "(a) exactly one of the two caps of one pod id has no zone, or one of them is not a time: this function "\n'
     '            "raises, and the guard refuses for a counted pod and for a stopped one;",\n'
     '            "(b) both caps of one pod id have no zone, and no cap-override.json with a zone lies beside either: they "\n'
     '            "compare as written, the later one is kept, and the guard refuses only for a counted pod",\n'
     '            "(c) a cap without a zone in a host folder that also holds a cap-override.json",\n'
     '            "the override\'s comparison raises, with one record of the pod id or with two, and the guard refuses for a "\n'
     '            "stopped pod too.",\n'
     '            "A cap that meets no comparison (one record, no override) is not read as a time here"):\n'
     "        assert part in caps, part\n"
     '    assert caps.index("(a) exactly one") < caps.index("(b) both caps") < caps.index("(c) a cap without a zone")\n'
     '    assert "with no error here (fix round 6, VY-4): the guard then refuses only for a counted pod" not in caps\n'
     '    assert ("R-93: a pod id recorded in two kit folders counts to the later of its caps; if one of those caps is not a "\n'
     '            "time with a zone, the guard refuses. (For a counted pod: always. For a stopped pod: whenever a comparison "\n'
     '            "in `budget.caps_by_pod_id()` raises; none does for two caps that both have no zone and have no "\n'
     '            "`cap-override.json` beside them. That function\'s docstring has the cases.) Everything else in this "\n'
     '            "section is the stage-1 kit\'s.") in readme\n'
     '    assert "Fix round 6: two caps that BOTH have no zone" not in readme\n'
     '    held_by = ("test_r91_f5_one_pod_id_in_two_kit_folders_with_a_cap_that_is_no_time_with_a_zone_makes_the_guard_refuse",\n'
     '               "test_r91_f6_caps_without_a_zone_compare_and_the_guard_refuses_only_for_a_counted_pod",\n'
     '               "test_r91_f7_a_cap_without_a_zone_beside_a_cap_override_makes_the_guard_refuse_for_a_stopped_pod_too")\n'
     "    assert all(callable(globals().get(test)) for test in held_by)            # the tests of (a), (b) and (c)\n"
     "    # VZ-2\n"
     '    failure = docs["host.py"]["Failure"]\n'
     '    assert "It holds no text of a reply, and it is built in three places: twice in api()" in failure\n'
     "    assert 'once in create(), {\"error\": \"not a created pod\"} (a fixed text)' in failure\n"
     '    assert "built in api() only" not in failure and text["host.py"].count("Failure(error=") == 3\n'
     "    assert text[\"host.py\"].count('Failure(error=\"not a created pod\")') == 1\n"
     "    # VZ-3\n"
     '    assert docs["budget.py"]["lock"] == ("An exclusive lock on the one lock file beside the kits (LOCK_NAME): every kit "\n'
     '                                         "folder that KITS_GLOB matches takes the same file (blocks until it is free).")\n'
     "    assert 'KITS_GLOB = (\"family-probe-*\", \"gate-b-olmo*\", \"stage1-olmo*\")' in text[\"budget.py\"]\n"
     "    # The kits whose working copies those patterns match: this kit (its copies are family-probe-s78-*) and every\n"
     "    # kit folder beside it whose name starts as a pattern does. Each one's budget.py takes the file of ONE name\n"
     "    # beside the kits.\n"
     '    budgets = [path for path in sorted(KIT.parent.glob("*/budget.py")) if path.parent.name == KIT.name\n'
     '               or path.parent.name.startswith(("family-probe", "gate-b-olmo", "stage1-olmo"))]\n'
     '    assert {KIT.name, "stage1-olmo", "gate-b-olmo"} <= {path.parent.name for path in budgets}\n'
     "    assert '\\nWORKING_COPY_PREFIX = \"family-probe-s78-\"' in (KIT / \"rules_78b.py\").read_text()\n"
     "    for path in budgets:\n"
     "        body = path.read_text()\n"
     "        assert 'LOCK_NAME = \"family-probe-budget.lock\"\\n' in body, str(path)\n"
     "        assert \"    path = HERE.parent / LOCK_NAME\\n\" in body and \"fcntl.flock(handle, fcntl.LOCK_EX)\" in body, str(path)\n"
     '    flat = " ".join(text["budget.py"].split())\n'
     '    assert "CAP_FALLBACK_H = 15.0 # a counted pod with no known cap counts at 15 h PLANNING_PRICE = " in flat\n'
     '    assert "the largest probe cap" not in flat and "family-probe kit beside this one" not in flat\n'
     "    # VZ-4\n"
     '    assert ("4c holds fix round 1\'s and 4d fix rounds 2\'s to 7\'s, the `test_r91_f2_*`, `test_r91_f3_*`, `test_r91_f4_*`, "\n'
     '            "`test_r91_f5_*`, `test_r91_f6_*` and `test_r91_f7_*` tests)") in readme\n'
     '    assert "fix rounds 5\'s and 6\'s `R94-m-*` and fix round 7\'s `R95-m-*`)." in readme\n'
     "    source = Path(__file__).read_text()\n"
     '    start, end = source.index("\\n# ===== 4d. R-91 fix round 2 "), source.index("\\n# ===== 5. orchestrate.py")\n'
     '    one, section = source.index("\\n# ===== 4c. R-91 fix round 1 "), source[start:end]\n'
     "    assert one < start < end\n"
     "    for fix_round in range(1, 8):                             # every test of a round lies in the section the README says\n"
     '        pattern = rf"^def test_r91_f{fix_round}_\\w+"\n'
     "        tests = re.findall(pattern, source, flags=re.M)\n"
     "        inside = re.findall(pattern, section if fix_round > 1 else source[one:start], flags=re.M)\n"
     "        assert tests and tests == inside, fix_round\n"
     '    rounds = set(re.findall(r"^def test_r91_f(\\d+)_", source, flags=re.M))\n'
     '    assert rounds == {str(n) for n in range(1, 8)}, "a new round: name its tests\' pattern in README.md\'s Tests line"\n')

changed = {}
problems = []
for name, edits in EDITS.items():
    body = (kit / name).read_text()
    for find, replace in edits:
        if body.count(find) != 1:
            problems.append((name, body.count(find), find[:90]))
            continue
        body = body.replace(find, replace)
    changed[name] = body
if problems:
    for p in problems:
        print("NOT ONCE:", p)
    sys.exit(1)
for name, body in changed.items():
    (kit / name).write_text(body)
    print(name, len(EDITS[name]), "replacements")
