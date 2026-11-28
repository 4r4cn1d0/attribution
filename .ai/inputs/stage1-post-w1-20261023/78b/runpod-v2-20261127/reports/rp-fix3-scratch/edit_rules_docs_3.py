"""Fix round 3 (R-92): tests/test_rules_78b.py (RX-1 a), tests/test_pp10_guard.py and COPY-MANIFEST.json (RV-10),
README.md (RX-7, RW-5, item 6). Each replacement exactly once. Usage: python3 edit_rules_docs_3.py KIT"""
import json, pathlib, sys
kit = pathlib.Path(sys.argv[1])


def edit(rel, pairs):
    path = kit / rel
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, text.count(old), old[:80])
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


edit("tests/test_rules_78b.py", [
("""    # Functional: the stage-1 kit's budget.py, unchanged, inside a 7-8B working copy named by KD7 finds Gate B's and
    # stage 1's hosts/*/pod.json beside it, and the stage-1 kit's copy finds the 7-8B pod; one lock path for both.
""",
"""    # Functional (R-92, RX-1): THIS kit's budget.py (since R-91 its own file: it reads the pods over REST v2, so it
    # is no longer the stage-1 kit's bytes) inside a 7-8B working copy named by KD7 finds Gate B's and stage 1's
    # hosts/*/pod.json beside it. The stage-1 kit's budget.py, unchanged, in its own folder finds the 7-8B pod: that
    # is the FROZEN kit's guard seeing this kit's pods. One lock path for both; the same two lines in both files.
    kit_budget = (KIT / "budget.py").read_text(encoding="utf-8")
    assert kit_budget != budget_text() and ("\\n" + glob_line.group(0) + " ") in kit_budget
    assert re.search(r'^LOCK_NAME = "family-probe-budget.lock"$', kit_budget, re.M)
"""),
("""    for folder in (s78, tmp / "stage1-olmo"):
        for file in ("budget.py", "stage1_rules.py"):
            shutil.copy(STAGE1 / file, folder / file)
""",
"""    for file in ("budget.py", "stage1_rules.py"):
        shutil.copy(KIT / file, s78 / file)                       # this kit's guard in its working copy
        shutil.copy(STAGE1 / file, tmp / "stage1-olmo" / file)    # the stage-1 kit's guard, unchanged, in its own
    assert (s78 / "budget.py").read_bytes() != (tmp / "stage1-olmo" / "budget.py").read_bytes()
"""),
("""    assert caps["pod-s78"] == "2026-11-06T15:00:00+00:00"              # the later cap-override wins
""",
"""    assert caps["pod-s78"] == "2026-11-06T15:00:00+00:00"              # the later cap-override wins
    assert (caps["pod-gateb"], caps["pod-stage1"]) == ("2026-11-06T12:00:00+00:00", "2026-11-06T13:00:00+00:00")
    assert pathlib.Path(b78.__file__).parent == s78 and "def counted_price(" in (s78 / "budget.py").read_text()
"""),
("""    assert "pod-s78" in b1.caps_by_pod_id() and b1.HERE.parent / b1.LOCK_NAME == tmp / "family-probe-budget.lock"
""",
"""    assert "pod-s78" in b1.caps_by_pod_id() and b1.HERE.parent / b1.LOCK_NAME == tmp / "family-probe-budget.lock"
    assert b1.caps_by_pod_id() == caps and not hasattr(b1, "counted_price")      # the frozen file, the same caps
"""),
])

edit("tests/test_pp10_guard.py", [
("would fail this test). account.py is a script (byte-identical to the stage-1 kit's): it calls the RunPod API at",
 "would fail this test). account.py is a script (since R-91 it reads the pods over REST v2 and is no longer the\n"
 "    stage-1 kit's bytes): it calls the RunPod API at"),
])

path = kit / "COPY-MANIFEST.json"
raw = path.read_text(encoding="utf-8")
doc = json.loads(raw)
assert json.dumps(doc, indent=1) + "\n" == raw or json.dumps(doc, indent=1, ensure_ascii=False) + "\n" == raw, "form"
ascii_form = json.dumps(doc, indent=1) + "\n" == raw
old = "the rest stay byte-identical (tests/test_kit_78b_shell.py checks)."
assert doc["note"].count(old) == 1
doc["note"] = doc["note"].replace(old, "the rest stay byte-identical (tests/test_kit_78b_shell.py checks), except budget.py "
                                  "and account.py (R-91, 27 Nov 2026: RunPod REST v2; ADAPTED_BY_R91 in "
                                  "tests/test_stage1_runkit.py).")
path.write_text(json.dumps(doc, indent=1, ensure_ascii=ascii_form) + "\n", encoding="utf-8")

edit("README.md", [
# --- RW-5 choice A
("""is in the committed spend. `account.py`'s `running` list follows the same rule. The create-time price guard reads
`costPerHr` (v2's `cost`): a missing, non-finite or over-limit price stops the pod at once.
""",
"""is in the committed spend. `account.py`'s `running` list follows the same rule. The create-time price guard reads
`costPerHr` (v2's `cost`): a missing, non-finite or over-limit price stops the pod at once, and so does a price that
is not above 0 (the lead's ruling R-92, 28 Nov 2026: `host.price_allowed` and `budget.counted_price` share one rule
for what a price is). Measured on 28 Nov 2026 with read-only calls: v2's `cost` is the pod's hourly price in every
status (2.19 on a stopped A100 pod, the catalog's secure price), so a pod that has a price never shows 0.
"""),
# --- RX-7
("""its 12 reads, confirms nothing and exits 1. The kit never terminates a pod, and the budget guard goes on counting
that pod at each check. The user decides on a delete, by pod name.
""",
"""its 12 reads, confirms nothing and exits 1. The kit never terminates a pod, and the budget guard goes on counting
that pod at each check. The user decides on a delete, by pod name. The orphan check (`host.py reconcile`, and
`host.py create` after a create reply that failed) cannot stop a pod in `ERROR` either: it makes the same tries,
writes the pod to `orphans.jsonl` with `"confirmed": false`, and moves the host to its next name suffix. Its exit
text says for how many pods the stop was confirmed ("stop confirmed for 1 of 2"; "it was stopped" only when that is
every one). Read `confirmed` in `orphans.jsonl`, not the exit text alone.
"""),
# --- item 6: measured
("""| list the pods (the orphan check, `budget.py`, `account.py`) | `GET /pods?includeClusterPods=true&limit=100`, followed over `pagination.nextCursor` until `hasNextPage` is false (both parameters on every page); a page that fails or is not in this form is a refusal, never a shorter list |
""",
"""| list the pods (the orphan check, `budget.py`, `account.py`) | `GET /pods?includeClusterPods=true&limit=100`, followed over `pagination.nextCursor` until `hasNextPage` is false (both parameters on every page); a page that fails or is not in this form is a refusal, never a shorter list. Measured on 28 Nov 2026 (the lead's read-only calls): the live API answers 200 to `includeClusterPods=true` with `limit=100` and with `limit=1`; the account had one pod, so a real second page is not seen yet |
"""),
("""Tests: `tests/test_gated_78b.py` sections 4b, 4c and 4d (the `test_r91_*` tests; 4c holds fix round 1's and 4d fix
round 2's), against""",
"""Tests: `tests/test_gated_78b.py` sections 4b, 4c and 4d (the `test_r91_*` tests; 4c holds fix round 1's and 4d fix
rounds 2's and 3's, the `test_r91_f3_*` tests), against"""),
])
print("ok")
