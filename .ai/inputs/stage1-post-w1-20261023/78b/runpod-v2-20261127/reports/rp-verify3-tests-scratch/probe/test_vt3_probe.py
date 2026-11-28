"""Verifier 3's probe (NOT a kit file; it runs in my own copy of the kit only): one test per mutant of mine that
survives the kit's whole tests folder and that no other round-3 finding holds already. Each test passes on the kit's
code and fails under its mutant, so the mutant is not an equivalent one, and the test's body is the proposed fix.
It uses the kit's own fixtures and fake (tests/test_gated_78b.py)."""
import importlib
import json
import re
import shutil
import sys

import pytest

import test_gated_78b as G
from test_stage1_runkit import w, wf  # noqa: F401
from test_gated_78b import wo, fresh_launch_modules  # noqa: F401

EMPTY_PAGE = {"nextCursor": None, "hasNextPage": False}
NO_PODS = (200, {"pods": [], "pagination": EMPTY_PAGE})


@pytest.mark.parametrize("look", [2, 3])
def test_vt3_a09_a_pod_that_shows_only_at_a_later_look_is_stopped(wo, monkeypatch, look):
    """A create whose reply fails looks for its pod three times, 20 s apart. A pod that is not in the listing at the
    first look and shows at the second or third is found and stopped as an orphan."""
    w = wo
    host, fake, name = G._host_with(w, monkeypatch, answers={"create": [(500, None)], "list": [NO_PODS] * look})
    G._timer_settings(w, monkeypatch, host, {})
    fake.pods[:] = [G.v2_pod("pod-late", host.name_of(name), "RUNNING")]   # hidden by the forced listings before `look`
    with pytest.raises(SystemExit) as done:
        host.create(name)
    assert str(done.value) == ("the create reply failed but the pod exists: it was stopped: stop confirmed for 1 of 1 "
                               "(orphans.jsonl)")
    assert fake.slept == [20] * look and len(fake.sent("list")) == 1 + look
    assert fake.sent("action") == [("POST", "/pods/pod-late/action", {"action": "stop"})]
    line = json.loads((w.root / "hosts" / name / "orphans.jsonl").read_text())
    assert (line["id"], line["why"], line["stop"]["confirmed"]) == \
        ("pod-late", "created although the create reply failed (500)", True)
    assert not (w.root / "hosts" / name / "pod.json").exists()


def test_vt3_a10_a11_an_earlier_attempts_records_are_renamed_only_after_a_listing_without_the_pod(wo, monkeypatch):
    """reconcile: an earlier attempt's create-intent.json stays (and is counted by the budget) while the listing fails
    and while an untracked pod of this name is found; it is renamed, never deleted, only when the whole listing shows
    no pod of this host's name."""
    w = wo
    host, fake, name = G._host_with(w, monkeypatch)
    budget = importlib.import_module("budget")
    folder = w.root / "hosts" / name
    stale = {"utc": "2026-11-20T10:00:00+00:00", "cap_stop_utc": "2026-11-20T20:00:00+00:00", "cap_hours": 8.5}
    G.write_json(folder / "create-intent.json", stale)
    G.write_json(folder / "create-result.json", {"status": 0})
    G.write_json(folder / "timer-settings.json", {"env": {}})
    at = budget.dt.datetime.fromisoformat("2026-11-20T18:00:00+00:00")

    def mine() -> list:
        return [r for r in budget.pending_intents(at) if r["name"] == f"intent:{w.root.name}/{name}"]
    counted = [{"name": f"intent:{w.root.name}/{name}", "costPerHr": 1.85, "hours_left_upper": 2.0, "committed_usd": 3.7}]
    assert mine() == counted
    fake.answers["list"] = [(500, None)]                         # (a) the listing fails: nothing is renamed
    with pytest.raises(SystemExit, match=r"cannot list pods \(500\)"):
        host.reconcile(name)
    assert sorted(p.name for p in folder.iterdir()) == ["create-intent.json", "create-result.json", "timer-settings.json"]
    assert mine() == counted
    fake.pods[:] = [G.v2_pod("pod-x", host.name_of(name), "RUNNING")]    # (b) an untracked pod: stopped, nothing renamed
    with pytest.raises(SystemExit, match=r"existed without pod\.json: it was stopped"):
        host.reconcile(name)
    assert (folder / "create-intent.json").exists() and mine() == counted
    fake.pods.clear()                                            # (c) no pod of this name: renamed, never deleted
    host.reconcile(name)
    names = sorted(p.name for p in folder.iterdir())
    assert mine() == [] and not any(n in names for n in ("create-intent.json", "create-result.json", "timer-settings.json"))
    for stem in ("create-intent", "create-result", "timer-settings"):
        assert len([n for n in names if re.fullmatch(stem + r"-failed-\d{8}T\d{6}Z\.json", n)]) == 1, (stem, names)
    kept = next(n for n in names if n.startswith("create-intent-failed-"))
    assert json.loads((folder / kept).read_text()) == stale
    assert not any(m == "DELETE" for m, _, _ in fake.calls)


def test_vt3_a12_a_create_intent_counts_until_its_cap_also_above_fifteen_hours(wo, monkeypatch, capsys):
    """An intent counts until its recorded cap; CAP_FALLBACK_H is for an intent WITHOUT a cap, it is no upper limit
    (the plans have caps of 16.5 h and 21 h)."""
    w = wo
    host, budget, fake, asked = G._budget_world(w, monkeypatch, [], balance=1000.5)
    instant = G._fixed_clock(monkeypatch, budget)
    for folder, hours in (("long-20", 20), ("long-21", 21)):
        cap = (instant + hours * budget.dt.timedelta(hours=1)).isoformat(timespec="seconds")
        G.write_json(w.root / "hosts" / folder / "create-intent.json", {"utc": "x", "cap_stop_utc": cap, "cap_hours": hours})
    kit = w.root.name
    assert sorted(budget.pending_intents(instant), key=lambda r: r["name"]) == [
        {"name": f"intent:{kit}/long-20", "costPerHr": 1.85, "hours_left_upper": 20.0, "committed_usd": 37.0},
        {"name": f"intent:{kit}/long-21", "costPerHr": 1.85, "hours_left_upper": 21.0, "committed_usd": 38.85}]
    assert budget.projection()["committed_upper_usd"] == 75.85
    G._guard_decides_at(budget, monkeypatch, capsys, 1000.5, 75.85, "two intents with caps above 15 h")


@pytest.mark.parametrize("price, free, code", [(3.70, 43.0, 0), (3.70, 42.99, 3), (1.0, 16.0, 0), (1.0, 15.99, 3),
                                               (10.0, 106.0, 0), (10.0, 105.99, 3)])
def test_vt3_a14_the_check_counts_the_new_pod_at_the_price_it_is_given(wo, monkeypatch, capsys, price, free, code):
    """budget.py check HOURS PRICE: the new pod is HOURS x PRICE, for a PRICE that is not the planning price."""
    budget = importlib.import_module("budget")
    monkeypatch.setattr(budget, "projection", lambda: {"balance": free, "committed_upper_usd": 0.0,
                                                       "free_after_commitments_usd": free, "reserve_usd": 6.0})
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "10", str(price)])
    assert budget.main() == code
    assert json.loads(capsys.readouterr().out)["new_pod_upper_usd"] == round(10 * price, 2)


NOT_A_PODS_PAGE = {"no pods key": {"pagination": EMPTY_PAGE}, "pods is null": {"pods": None, "pagination": EMPTY_PAGE},
                   "another key": {"items": [], "data": [], "pagination": EMPTY_PAGE},
                   "pods is an empty text": {"pods": "", "pagination": EMPTY_PAGE},
                   "pods is zero": {"pods": 0, "pagination": EMPTY_PAGE}, "pods is false": {"pods": False, "pagination": EMPTY_PAGE}}


@pytest.mark.parametrize("fault", sorted(NOT_A_PODS_PAGE))
@pytest.mark.parametrize("page", [1, 2])
def test_vt3_b04_a_200_page_without_a_list_of_pods_refuses_and_is_never_an_account_without_pods(wo, monkeypatch, fault, page):
    """pods_listing(): a 200 page whose ``pods`` is missing, null or another empty value is not v2's form: a refusal
    (the listing, the orphan check, the budget guard), never a page without pods."""
    w = wo
    host = importlib.import_module("host")
    name = G.host_of(w)
    forced = [None] * (page - 1) + [(200, NOT_A_PODS_PAGE[fault])]
    fake = G.FakeRunpod(G._five_pods(host, name), page_size=2, answers={"list": forced}).install(monkeypatch, host)
    assert host.pods_listing() == (200, None)
    for call in (host.list_pods, lambda: host.named_pods(name), lambda: host.reconcile(name)):
        fake.answers["list"] = list(forced)
        with pytest.raises(SystemExit, match=r"cannot list pods \(200\)"):
            call()
    budget = importlib.import_module("budget")
    monkeypatch.setattr(budget, "call", lambda *a, **k: {"data": {"myself": {"clientBalance": 1000.0, "currentSpendPerHr": 0.0}}})
    fake.answers["list"] = list(forced)
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])
    with pytest.raises(SystemExit, match=r"cannot list pods \(200\)") as refused:
        budget.main()
    assert refused.value.code not in (0, None, 3) and not (w.root / "budget-checks.jsonl").exists()
    assert fake.sent("action") == []


def test_vt3_b14_accounts_running_list_is_the_budgets_rule_for_every_status(wo, monkeypatch, capsys):
    """account.py's "running" is budget.counts_as_running: a TERMINATED pod is not shown as running; a pod in ERROR,
    of an unknown status or without a status is."""
    w = wo
    host = importlib.import_module("host")
    pods = [G.v2_pod("pod-1", "deleted-pod", "TERMINATED"), G.v2_pod("pod-2", "stopped-pod", "EXITED"),
            G.v2_pod("pod-3", "failed-pod", "ERROR", cost=2.0), G.v2_pod("pod-4", "new-status", "SOMETHING_NEW", cost=3.0),
            G.v2_pod("pod-5", "no-status", None, cost=None), G.v2_pod("pod-6", "starting", "PROVISIONING", cost=1.79)]
    G.FakeRunpod(pods).install(monkeypatch, host)
    done, saved = G._run_account(w, monkeypatch)
    assert done == "no exit" and [p["status"] for p in saved["pods"]] == ["TERMINATED", "EXITED", "ERROR", "SOMETHING_NEW",
                                                                        None, "PROVISIONING"]
    printed = json.loads(capsys.readouterr().out)
    assert printed["pods"] == 6
    assert printed["running"] == [["failed-pod", 2.0], ["new-status", 3.0], ["no-status", None], ["starting", 1.79]]


def test_vt3_b15_a_kit_folder_whose_name_matches_no_pattern_still_reads_its_own_hosts(tmp_path):
    """kit_folders() is THIS kit's folder and every folder beside it that matches KITS_GLOB. Run from a folder whose
    own name matches no pattern (runkit/stage1-78b itself), budget.py still reads its own pods' caps and intents."""
    kit, other = tmp_path / "runkit" / "stage1-78b", tmp_path / "runkit" / "stage1-olmo"
    G.write_json(kit / "hosts" / "h1" / "pod.json", {"id": "pod-own", "cap_stop_utc": "2026-11-06T14:00:00+00:00"})
    G.write_json(kit / "hosts" / "h2" / "create-intent.json", {"utc": "x", "cap_stop_utc": "2026-11-06T14:00:00+00:00"})
    G.write_json(other / "hosts" / "s1" / "pod.json", {"id": "pod-stage1", "cap_stop_utc": "2026-11-06T13:00:00+00:00"})
    for file in ("budget.py", "stage1_rules.py", "rules_78b.py"):
        shutil.copy(G.KIT / file, kit / file)
    held = {name: sys.modules.pop(name, None) for name in ("stage1_rules", "rules_78b")}
    try:
        b = G.load_by_path("budget_vt3_b15", kit / "budget.py")
        assert not any(__import__("fnmatch").fnmatch(kit.name, p) for p in b.KITS_GLOB)
        assert {p.name for p in b.kit_folders()} == {"stage1-78b", "stage1-olmo"}
        assert b.caps_by_pod_id() == {"pod-own": "2026-11-06T14:00:00+00:00", "pod-stage1": "2026-11-06T13:00:00+00:00"}
        at = b.dt.datetime.fromisoformat("2026-11-06T12:00:00+00:00")
        assert b.pending_intents(at) == [{"name": "intent:stage1-78b/h2", "costPerHr": 1.85, "hours_left_upper": 2.0,
                                          "committed_usd": 3.7}]
    finally:
        for name in ("stage1_rules", "rules_78b", "budget_vt3_b15"):
            sys.modules.pop(name, None)
        sys.modules.update({name: module for name, module in held.items() if module is not None})
        sys.path[:] = [p for p in sys.path if p != str(kit)]


def test_vt3_x01_a_host_that_has_a_pod_record_is_refused_before_any_call(wo, monkeypatch):
    """host.py create and reconcile refuse a host that has pod.json, before any call: no listing, no stop, no second
    pod; the tracked pod is left as it is."""
    w = wo
    host, fake, name = G._host_with(w, monkeypatch)
    G._timer_settings(w, monkeypatch, host, {})
    assert host.create(name)["id"] == "pod-synthetic"
    fake.pods[0].update(G.v2_pod("pod-synthetic", host.name_of(name), "RUNNING"))
    calls, record = len(fake.calls), (w.root / "hosts" / name / "pod.json").read_bytes()
    for again in (host.reconcile, host.create):
        with pytest.raises(SystemExit) as done:
            again(name)
        assert str(done.value) == "a pod was already created for this host; reconcile before creating another"
    assert len(fake.calls) == calls and len(fake.sent("create")) == 1 and fake.sent("action") == []
    assert [p["status"] for p in fake.pods] == ["RUNNING"]
    assert (w.root / "hosts" / name / "pod.json").read_bytes() == record
    assert not (w.root / "hosts" / name / "orphans.jsonl").exists() and not (w.root / "hosts" / name / "attempt.txt").exists()


def test_vt3_a19_an_extension_written_by_extend_cap_is_the_cap_the_budget_counts(wo, monkeypatch):
    """host.py extend-cap writes cap-override.json with the pod timer's stop_at_utc under the key budget.py reads:
    after an extension the budget's cap of that pod is the new stop."""
    w = wo
    host, ran, runner = G._extend(w, monkeypatch, 0)
    budget = importlib.import_module("budget")
    assert budget.caps_by_pod_id() == {"pod-x": "2026-11-20T12:00:00+00:00"}
    out = host.extend_cap(G.host_of(w), 400 * 24 * 3600, runner=runner)
    saved = json.loads((w.root / "hosts" / G.host_of(w) / "cap-override.json").read_text())
    assert saved == out and set(saved) == {"utc", "lease", "stop_at_utc", "added_hours"}
    assert (saved["stop_at_utc"], saved["lease"]) == ("2026-11-21T00:00:00+00:00", "l1") and saved["added_hours"] > 0
    assert budget.caps_by_pod_id() == {"pod-x": "2026-11-21T00:00:00+00:00"}
    before = budget.dt.datetime.fromisoformat("2026-11-20T06:00:00+00:00")
    assert budget.hours_left(budget.caps_by_pod_id()["pod-x"], before) == 18.0


def test_vt3_a21_a_created_pods_record_holds_the_stop_timers_cap_and_the_budget_counts_to_it(wo, monkeypatch):
    """host.py create writes the stop timer's cap (the settings' cap_stop_utc) to pod.json, and budget.py counts the
    listed pod until that cap."""
    w = wo
    host, budget, fake, asked = G._budget_world(w, monkeypatch, [], balance=1000.0)
    name = G.host_of(w)
    G._timer_settings(w, monkeypatch, host, {})                 # its cap_stop_utc: 2026-11-20T20:00:00+00:00
    record = host.create(name)
    saved = json.loads((w.root / "hosts" / name / "pod.json").read_text())
    assert record["cap_stop_utc"] == saved["cap_stop_utc"] == "2026-11-20T20:00:00+00:00"
    assert saved["created_utc"] != saved["cap_stop_utc"]
    assert budget.caps_by_pod_id() == {"pod-synthetic": "2026-11-20T20:00:00+00:00"}
    before = budget.dt.datetime.fromisoformat("2026-11-20T01:00:00+00:00")
    assert budget.hours_left(budget.caps_by_pod_id()["pod-synthetic"], before) == 19.0
