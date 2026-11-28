"""The re-verifier's probe (NOT a kit file; it runs in a prepared copy of the kit only): one test per mutant of mine
that survives the kit's whole tests folder. Each passes on the kit's code and fails under its mutant, so the mutant
is not an equivalent one, and the test's body is the proposed fix. It uses the kit's own fixtures and fake."""
import importlib
import json

import pytest

import test_gated_78b as G
from test_stage1_runkit import w, wf  # noqa: F401
from test_gated_78b import wo, fresh_launch_modules  # noqa: F401


def test_vx_h2_the_line_of_a_stop_that_is_not_confirmed_is_on_disk_before_the_next_pods_stop_starts(wo, monkeypatch):
    """VM-5's own reason: a stop that v2 does not confirm is the slow one, and its line (confirmed: false) is the one
    the operator needs. Pod a's stop is accepted and never confirmed; when pod b's stop action arrives, pod a's line
    is in the file."""
    w = wo
    host = importlib.import_module("host")
    name = G.host_of(w)
    pod_name = host.name_of(name)
    path = w.root / "hosts" / name / "orphans.jsonl"
    fake = G.FakeRunpod([G.v2_pod("pod-a", pod_name, "RUNNING"), G.v2_pod("pod-b", pod_name, "RUNNING")])
    fake.install(monkeypatch, host)
    on_disk = []

    def at_action(pod_id):
        on_disk.append((pod_id, path.read_text() if path.exists() else None))
        fake.after_stop = "RUNNING" if pod_id == "pod-a" else "EXITED"
    fake.at_action = at_action
    with pytest.raises(SystemExit, match=r"NOT every stop is confirmed: stop confirmed for 1 of 2 \(orphans\.jsonl\)$"):
        host.reconcile(name)
    assert [pod_id for pod_id, _ in on_disk] == ["pod-a", "pod-b"]
    seen = [[(json.loads(entry)["id"], json.loads(entry)["stop"]["confirmed"]) for entry in (text or "").splitlines()]
            for _, text in on_disk]
    assert seen == [[], [("pod-a", False)]]


def test_vx_b2_two_records_of_one_pod_id_are_compared_as_times_not_as_text(wo, monkeypatch):
    """VM-8: the later CAP is the later instant. A cap written with another UTC offset can be the later text and the
    earlier time."""
    w = wo
    budget = importlib.import_module("budget")
    beside = w.root.parent
    G.write_json(w.root / "hosts" / "h1" / "pod.json", {"id": "pod-x", "cap_stop_utc": "2026-12-01T09:00:00+00:00"})
    G.write_json(beside / "stage1-olmo" / "hosts" / "h1" / "pod.json",
                 {"id": "pod-x", "cap_stop_utc": "2026-12-01T10:30:00+05:00"})          # 05:30 UTC
    G.write_json(w.root / "hosts" / "h2" / "pod.json", {"id": "pod-y", "cap_stop_utc": "2026-12-01T10:30:00+05:00"})
    G.write_json(beside / "stage1-olmo" / "hosts" / "h2" / "pod.json",
                 {"id": "pod-y", "cap_stop_utc": "2026-12-01T09:00:00+00:00"})
    assert budget.caps_by_pod_id() == {"pod-x": "2026-12-01T09:00:00+00:00", "pod-y": "2026-12-01T09:00:00+00:00"}
