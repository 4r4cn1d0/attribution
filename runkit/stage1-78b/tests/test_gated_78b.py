"""K3 of T4 step 2: the 7-8B kit's gated-token launch path (runkit/family-probe/launch.py:8-21 ported into launch.py;
the gated download live in setup/download_models_stage1.py for llama31-8b; the stdin hand-over through orchestrate.py
and host.py), plus the launch-path tests the stage-1 kit holds for launch.py, host.py and budget.py, ported to block 0
(the guard-off decision, the $10/h limit, the shared lock, the full-cap count, K6's exit code) and host.py pull-states
(KD5; the OLMo 3 kit's command, K2's job 1).

No network: urllib is replaced at launch.py's one boundary (``get``), ssh and the children by fakes, huggingface_hub by
a fake snapshot_download. Every token is FAKE: a string of the HF token's shape built at test time (rk.fake_token), never
a real one; no secrets file or token variable of the Mac is read (the tests set and delete their own). Every record,
log line, argument list and file the fakes see is searched for the fake token (and secret_scan runs over the trees).

Section 4b (R-91) holds the fake of RunPod REST v2. For RunPod's inventory scanner: rp-migrate: ignore file (this file's
"/pods" paths are sent to the v2 base, its v1 field names are the kit's record keys or v1 keys a test proves are NOT
sent or read).
"""
from __future__ import annotations

import argparse
import hashlib
import http.client
import importlib
import importlib.util
import io
import json
import os
import re
import runpy
import socket
import ssl
import subprocess
import sys
import tarfile
import types
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import pytest

import test_stage1_runkit as rk
from test_stage1_runkit import w, wf  # noqa: F401 - the 7-8B World fixtures (olmo2-7b; both families)

KIT = rk.KIT
STAGE1 = rk.STAGE1
write_json, sha, fake_token = rk.write_json, rk.sha, rk.fake_token
HUB = "https://huggingface.co"
LLAMA_REPO = "meta-llama/Llama-3.1-8B-Instruct"
LLAMA_REV = "0e9e39f249a16976918f6564b8830bc894c89659"
LLAMA_FILES = ["config.json", "generation_config.json", "model.safetensors.index.json",
               "model-00001-of-00004.safetensors", "model-00002-of-00004.safetensors",
               "model-00003-of-00004.safetensors", "model-00004-of-00004.safetensors",
               "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json"]
GUARD_REPO = "Qwen/Qwen3Guard-Gen-4B"
EXTRA_MODULES = ("orchestrate", "job_runner_stage1_for_orchestrate")


def host_of(w) -> str:
    return f"{w.family}-0-1"


def load_by_path(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def files_holding(root: Path, text: str) -> list[str]:
    """Every file under ``root`` whose bytes hold ``text`` (the direct search for the fake token)."""
    needle = text.encode()
    return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and not p.is_symlink()
                  and needle in p.read_bytes())


def no_token_in_env(env: dict, token: str) -> bool:
    return all(name not in env for name in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN")) and \
        not any(token in (v or "") for v in env.values())


@pytest.fixture(autouse=True)
def fresh_launch_modules():
    """orchestrate (and the runner it loads by path) are not in rk.MODULES: every test here starts and ends without a
    cached copy, so a World of the other family never sees a stale module."""
    for name in EXTRA_MODULES:
        sys.modules.pop(name, None)
    yield
    for name in EXTRA_MODULES:
        sys.modules.pop(name, None)


@pytest.fixture
def wl(tmp_path, monkeypatch):
    """A llama31-8b World (its sealed-set pin test-local, as K1's tests do) with block 0's plan written."""
    world = rk.World(tmp_path, monkeypatch, "llama31-8b")
    world.init()
    yield world
    for name in rk.MODULES:
        sys.modules.pop(name, None)


@pytest.fixture
def wo(w):
    """The olmo2-7b World with block 0's plan written."""
    w.init()
    return w


class FakeHub:
    """launch.py's ``get`` boundary: whoami-v2 answers (status, body); every file answers (range_status, b"x").
    Records every call (url, headers, limit) and the token each call carried."""

    def __init__(self, whoami=(200, None), ranges: dict | None = None, default_range: int = 206):
        self.whoami, self.ranges, self.default = whoami, ranges or {}, default_range
        self.calls, self.tokens = [], set()

    def __call__(self, url, token, headers=None, limit=1):
        self.calls.append((url, dict(headers or {}), limit))
        self.tokens.add(token)
        if url.endswith("/api/whoami-v2"):
            status, body = self.whoami
            if body is None:
                body = json.dumps({"auth": {"accessToken": {"role": "read", "fineGrained": {}}}}).encode()
            return status, body
        name = url.rsplit("/", 1)[-1]
        return self.ranges.get(name, self.default), b"x"


def whoami_body(role, scopes=()) -> bytes:
    return json.dumps({"auth": {"accessToken": {"role": role, "fineGrained": {"scoped": [{"permissions": list(scopes)}]}}},
                       "name": "synthetic-user"}).encode()


# ===== 1. the constants and the per-family gated entries ===========================================================
def test_the_token_variable_is_the_first_scrubbed_name_and_only_llamas_plan_is_gated(wf, monkeypatch):
    w = wf
    launch, orch = importlib.import_module("launch"), importlib.import_module("orchestrate")
    assert launch.HF_TOKEN_ENV == orch.HF_TOKEN_ENV == "HF_TOKEN" == w.rules.TOKEN_ENV_NAMES[0]
    assert w.rules.TOKEN_ENV_NAMES == ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN")
    entries = launch.gated_entries()
    assert entries == orch.gated_entries()
    if w.family == "llama31-8b":
        assert [(e["role"], e["repo_id"], e["revision"], e["gated"]) for e in entries] == [("policy", LLAMA_REPO, LLAMA_REV, True)]
        assert entries[0]["patterns"] == LLAMA_FILES                 # exact names: never original/consolidated.00.pth
    else:
        assert entries == []
    token = fake_token()
    monkeypatch.setenv("HF_TOKEN", token)
    env = launch.child_env()                                         # the detached orchestrate child's environment
    assert ("HF_TOKEN" in env) is (w.family == "llama31-8b")
    for module in (launch, orch, importlib.import_module("host")):
        assert no_token_in_env(module.clean_env(), token)            # every other child


# ===== 2. whoami-v2 and the Range check =============================================================================
def test_whoami_refuses_an_http_error_before_any_range_request_and_records_nothing(wl):
    launch = importlib.import_module("launch")
    token = fake_token()
    for status in (401, 403, 500):
        hub = FakeHub(whoami=(status, b""))
        with pytest.raises(SystemExit, match=f"whoami-v2 answered {status}: the token is not valid"):
            launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token}, get=hub)
        assert len(hub.calls) == 1 and hub.calls[0][0] == f"{HUB}/api/whoami-v2" and hub.calls[0][2] == launch.WHOAMI_LIMIT
    hub = FakeHub(whoami=(launch.NO_REPLY, b"URLError: synthetic no reply"))     # D4: no reply is its own refusal
    with pytest.raises(SystemExit, match="whoami-v2 got no reply \\(URLError: synthetic no reply\\): the network or TLS"):
        launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token}, get=hub)
    assert len(hub.calls) == 1
    assert not (wl.root / "hosts" / host_of(wl) / "token-check.json").exists()


@pytest.mark.parametrize("body", [b"not json at all", b"[1, 2, 3]", b'{"auth": "a string"}',
                                  b'{"auth": {"accessToken": [1]}}', b'{"type": "org", "name": "x"}', b"", b"null"])
def test_an_unreadable_or_oddly_shaped_whoami_reply_only_warns_and_the_range_check_decides(wl, body, capsys):
    """The family-probe kit's review fix 6 (the user waived the read-only precondition): the role is recorded as
    unknown with a token-scope-warning; every gated file must still answer 206, else the launch refuses."""
    launch = importlib.import_module("launch")
    token = fake_token()
    hub = FakeHub(whoami=(200, body))
    record = launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token}, get=hub)
    assert record["role"] in ("unknown (whoami-v2 reply unreadable)", None)
    assert [x["event"] for x in record["warnings"]] == ["token-scope-warning"] and record["warnings"][0]["extra_scopes"] == []
    assert set(record["range_status"].values()) == {206} and len(record["range_status"]) == len(LLAMA_FILES)
    printed = capsys.readouterr().out.strip().splitlines()
    assert len(printed) == 1 and json.loads(printed[0])["event"] == "token-scope-warning" and token not in printed[0]
    hub = FakeHub(whoami=(200, body), ranges={"config.json": 403})
    with pytest.raises(SystemExit, match="gated access check failed"):
        launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token}, get=hub)


@pytest.mark.parametrize("role, scopes, warned, extra", [
    ("read", (), False, []),
    ("fineGrained", ("repo.content.read", "user.billing.read"), False, []),
    ("fineGrained", ("repo.content.read", "repo.write", "inference.serverless.write"), True,
     ["inference.serverless.write", "repo.write"]),
    ("write", (), True, []),
    (None, (), True, [])])
def test_the_role_and_the_scope_names_are_recorded_and_a_write_role_or_scope_only_warns(wl, role, scopes, warned, extra,
                                                                                        capsys):
    launch = importlib.import_module("launch")
    token = fake_token()
    hub = FakeHub(whoami=(200, whoami_body(role, scopes)))
    record = launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token}, get=hub)
    assert record["role"] == role and record["family"] == "llama31-8b" and record["host"] == host_of(wl)
    if warned:
        assert record["warnings"] == [{"event": "token-scope-warning", "role": role, "extra_scopes": extra}]
    else:
        assert record["warnings"] == []
    saved = json.loads((wl.root / "hosts" / host_of(wl) / "token-check.json").read_text())
    assert saved == record and set(saved) == {"utc", "family", "host", "role", "warnings", "range_status"}
    text = json.dumps(saved) + capsys.readouterr().out
    assert token not in text and "synthetic-user" not in text          # the reply's other fields are not kept either


def test_the_range_requests_cover_every_gated_file_at_the_pinned_revision_and_a_non_206_refuses(wl):
    launch = importlib.import_module("launch")
    token = fake_token()
    hub = FakeHub()
    record = launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token}, get=hub)
    ranged = [(u, h) for u, h, limit in hub.calls if not u.endswith("whoami-v2")]
    assert [u for u, _ in ranged] == [f"{HUB}/{LLAMA_REPO}/resolve/{LLAMA_REV}/{n}" for n in LLAMA_FILES]
    assert all(h == {"Range": "bytes=0-0"} for _, h in ranged) and all(limit == 1 for u, _, limit in hub.calls[1:])
    assert record["range_status"] == {f"{LLAMA_REPO}/{n}": 206 for n in LLAMA_FILES} and hub.tokens == {token}
    for name, status in (("model-00003-of-00004.safetensors", 403), ("tokenizer.json", 200), ("config.json", 404)):
        hub = FakeHub(ranges={name: status})
        with pytest.raises(SystemExit, match=rf"gated access check failed \(status codes \{{'{LLAMA_REPO}/{name}': {status}\}}\)"):
            launch.token_checks(token, launch.gated_entries(), get=hub)
    empty = [{**launch.gated_entries()[0], "patterns": []}]
    with pytest.raises(SystemExit, match="status codes none"):
        launch.token_checks(token, empty, get=FakeHub())
    open_only = [{"role": "guard", "repo_id": GUARD_REPO, "revision": "a" * 40, "gated": False, "patterns": ["x.json"]}]
    with pytest.raises(SystemExit, match="status codes none"):           # an open entry gets no Range request
        launch.token_checks(token, open_only, get=FakeHub())


REDIRECT_CODES = (301, 302, 303, 307, 308)      # RV2-3: every code urllib follows (http_error_301 ... _308)


@pytest.mark.parametrize("code", REDIRECT_CODES)
def test_the_redirect_handler_drops_the_authorization_header_when_the_redirect_leaves_the_hub(wl, code):
    launch = importlib.import_module("launch")
    token = fake_token()
    handler = launch.SameHostAuthRedirect()
    for newurl, kept in ((f"{HUB}/{LLAMA_REPO}/resolve/{LLAMA_REV}/config.json?x=1", True),
                         ("https://cdn-lfs.example.net/signed/blob?token=abc", False),
                         ("https://cas-bridge.xethub.hf.co/x", False)):
        req = urllib.request.Request(f"{HUB}/{LLAMA_REPO}/resolve/{LLAMA_REV}/config.json",
                                     headers={"Authorization": "Bearer " + token, "Range": "bytes=0-0"})
        new = handler.redirect_request(req, None, code, "Redirect", {}, newurl)
        assert new is not None and new.full_url == newurl
        assert ("Authorization" in new.headers) is kept and new.headers.get("Range") == "bytes=0-0"


# ===== 3. launch.py end to end with fake children =====================================================================
def _launch(w, monkeypatch, hub, create_ok=True, hosts=None, popen_env=None):
    """launch.main for block 0's host with fake children (reconcile and the guard exit 0; host.py create writes
    pod.json when ``create_ok``), a fake clock and a recorded timeline. Returns the run calls, the popen calls, the log
    lines and the timeline of events (get, run, popen)."""
    launch = importlib.import_module("launch")
    hosts = list(hosts or [host_of(w)])
    clock = [1_000_000.0]
    monkeypatch.setattr(launch, "time", types.SimpleNamespace(time=lambda: clock[0]))
    ran, started, logged, timeline = [], [], [], []
    seen_get = hub.__call__

    def get(*a, **k):
        timeline.append("get")
        return seen_get(*a, **k)

    def run(args, **kwargs):
        timeline.append(("run", args[1:3], (w.root / "hosts" / hosts[0] / "token-check.json").exists()))
        ran.append((list(args), dict(kwargs.get("env") or {})))
        if args[1:3] == ["host.py", "create"]:
            if create_ok:
                write_json(w.root / "hosts" / args[3] / "pod.json", {"id": f"pod-{args[3]}"})
            return subprocess.CompletedProcess(args, 0 if create_ok else 1, "", "create refused (synthetic 409)")
        return subprocess.CompletedProcess(args, 0, '{"allowed": true}', "")

    def popen(args, **kwargs):
        timeline.append(("popen", args[3:6]))
        started.append((list(args), dict(kwargs.get("env") or {})))

    def sleep(seconds):
        clock[0] += seconds
    monkeypatch.setattr(launch, "log", lambda **f: logged.append(f))
    monkeypatch.setattr(launch, "http_get", get)                     # the one network boundary, resolved at the call
    code = launch.main(hosts, run=run, popen=popen, sleep=sleep)
    launch.kit_lock().close()                                        # the kit lock was released either way
    return code, ran, started, logged, timeline


def test_a_llama_launch_checks_the_token_before_any_create_scrubs_every_child_but_the_detached_orchestrate_and_forgets_it(
        wl, monkeypatch, capsys):
    token = fake_token()
    monkeypatch.setenv("HF_TOKEN", token)
    monkeypatch.setenv("RENAMED_COPY_OF_THE_TOKEN", token)            # a renamed variable is scrubbed too (its value)
    monkeypatch.setenv("HARMLESS", "kept")
    hub = FakeHub(whoami=(200, whoami_body("fineGrained", ("repo.content.read",))))
    code, ran, started, logged, timeline = _launch(wl, monkeypatch, hub)
    assert code == 0 and [f["event"] for f in logged] == ["created", "all hosts created"]
    # the precheck ran before any child: whoami and the ten Range requests, then token-check.json, then the children
    gets = [t for t in timeline if t == "get"]
    assert len(gets) == 1 + len(LLAMA_FILES) and timeline[:len(gets)] == gets
    assert all(t[2] for t in timeline if t[0] == "run"), "token-check.json must exist before the first child runs"
    assert [t[1] for t in timeline if t[0] == "run"] == [["host.py", "reconcile"], ["budget.py", "check"], ["host.py", "create"]]
    # every run child (reconcile, the guard, create) gets a scrubbed environment; the argument lists hold no token
    for args, env in ran:
        assert no_token_in_env(env, token) and env.get("HARMLESS") == "kept" and token not in json.dumps(args)
    # the detached orchestrate child keeps the environment (it hands the token over stdin); nothing else does
    assert [t for t in timeline if t[0] == "popen"] == [("popen", ["orchestrate.py", "after-create", host_of(wl)])]
    (args, env), = started
    assert args[:2] == ["caffeinate", "-i"] and env.get("HF_TOKEN") == token and token not in json.dumps(args)
    # when the loop ends the token is gone from this process's environment
    assert "HF_TOKEN" not in os.environ and "RENAMED_COPY_OF_THE_TOKEN" not in os.environ and os.environ["HARMLESS"] == "kept"
    # no record, log line or file holds the token; the scanner finds no secret in the working copy
    record = json.loads((wl.root / "hosts" / host_of(wl) / "token-check.json").read_text())
    assert record["role"] == "fineGrained" and record["warnings"] == [] and set(record["range_status"].values()) == {206}
    assert token not in json.dumps(logged) and token not in capsys.readouterr().out
    assert files_holding(wl.root, token) == [] and files_holding(wl.repo, token) == []
    scan = importlib.import_module("secret_scan").scan_tree(wl.root)
    assert scan["secret_hits"] == [] and scan["model_text_pattern_hits"] == []
    assert (wl.root / f"hosts-full-{host_of(wl)}.log").exists()


def test_a_llama_launch_without_the_token_variable_refuses_before_any_child_and_releases_the_lock(wl, monkeypatch):
    launch = importlib.import_module("launch")
    monkeypatch.delenv("HF_TOKEN", raising=False)
    monkeypatch.delenv("HUGGING_FACE_HUB_TOKEN", raising=False)
    ran = []
    hub = FakeHub()
    monkeypatch.setattr(launch, "http_get", hub)
    with pytest.raises(SystemExit, match="HF_TOKEN is not set: a gated family \\(llama31-8b\\) needs the HF token"):
        launch.main([host_of(wl)], run=lambda *a, **k: ran.append(a), popen=lambda *a, **k: ran.append(a), sleep=lambda s: None)
    assert ran == [] and hub.calls == [] and not (wl.root / "hosts" / host_of(wl) / "token-check.json").exists()
    launch.kit_lock().close()                                        # released by the finally
    monkeypatch.setenv("HUGGING_FACE_HUB_TOKEN", fake_token())       # the other name is not read: HF_TOKEN_ENV only
    with pytest.raises(SystemExit, match="HF_TOKEN is not set"):
        launch.gated_precheck(host_of(wl), get=hub)
    assert hub.calls == []


def test_an_olmo_launch_never_touches_the_gated_path_and_still_scrubs_its_children_and_itself(wo, monkeypatch, capsys):
    token = fake_token()
    monkeypatch.setenv("HF_TOKEN", token)

    class Never:
        calls = []

        def __call__(self, *a, **k):
            raise AssertionError("an open family must not call the Hub")
    hub = Never()
    launch = importlib.import_module("launch")
    assert launch.gated_precheck(host_of(wo), get=hub) is None and launch.gated_entries() == []
    code, ran, started, logged, timeline = _launch(wo, monkeypatch, hub)
    assert code == 0 and "get" not in timeline and not (wo.root / "hosts" / host_of(wo) / "token-check.json").exists()
    assert all(no_token_in_env(env, token) for _, env in ran) and len(ran) == 3
    (args, env), = started
    assert no_token_in_env(env, token) and args[3:5] == ["orchestrate.py", "after-create"]   # the open child is scrubbed too
    assert "HF_TOKEN" not in os.environ
    assert token not in capsys.readouterr().out and files_holding(wo.root, token) == []


def test_k6_launch_exits_non_zero_when_a_host_it_should_create_has_no_pod(wf, monkeypatch):
    """K6 (the stage-1 kit's round 31, cert runbook D7) on block 0's host, both families: every create refused for
    launch.py's 2 h (24 rounds, 300 s apart): exit 4 after the log line naming the host; a created host: exit 0, its
    after-create started, no such line. A host whose pod.json exists already: exit 0 and no create. For llama31-8b
    the token precheck runs once per main, before the loop."""
    w = wf
    w.init()
    monkeypatch.setenv("HF_TOKEN", fake_token())
    h = host_of(w)
    hub = FakeHub()
    code, ran, started, logged, timeline = _launch(w, monkeypatch, hub, create_ok=False)
    creates = [a[3] for a, _ in ran if a[1:3] == ["host.py", "create"]]
    assert code == 4 and creates == [h] * 24 and started == []
    assert logged[-1] == {"event": "hosts-not-created", "hosts": [h], "exit": 4}
    assert [f["event"] for f in logged].count("create-failed") == 24
    assert len(hub.calls) == ((1 + len(LLAMA_FILES)) if w.family == "llama31-8b" else 0)   # once, not per round
    monkeypatch.setenv("HF_TOKEN", fake_token())
    code, ran, started, logged, timeline = _launch(w, monkeypatch, hub, create_ok=True)
    creates = [a[3] for a, _ in ran if a[1:3] == ["host.py", "create"]]
    assert code == 0 and creates == [h] and [a[3:6] for a, _ in started] == [["orchestrate.py", "after-create", h]]
    assert [f["event"] for f in logged] == ["created", "all hosts created"]
    monkeypatch.setenv("HF_TOKEN", fake_token())
    code, ran, started, logged, timeline = _launch(w, monkeypatch, hub, create_ok=False)
    assert (code, [a for a, _ in ran], [f["event"] for f in logged]) == (0, [], ["all hosts created"])


def test_launch_refuses_a_wrong_cap_another_familys_plan_or_an_unknown_host_and_gives_no_child_a_token(wf, monkeypatch):
    w = wf
    w.init()
    launch = importlib.import_module("launch")
    plan = w.plan()
    launch.check_hosts(plan, [host_of(w)])
    bad = json.loads(json.dumps(plan))
    bad["hosts"][host_of(w)]["cap_hours"] = 1.5
    with pytest.raises(SystemExit, match="the plan's cap differs from the cap of its jobs"):
        launch.check_hosts(bad, [host_of(w)])
    for change in ({"family": w.other}, {"kit_block": "A"}):
        with pytest.raises(SystemExit, match="plan.json is not this working copy's"):
            launch.check_hosts({**plan, **change}, [host_of(w)])
    with pytest.raises(SystemExit, match="is not a host of plan.json"):
        launch.check_hosts(plan, [f"{w.other}-0-1"])
    with pytest.raises(SystemExit, match="give at least one host"):
        launch.main([], run=None, popen=None, sleep=None)
    token = fake_token()
    monkeypatch.setenv("HF_TOKEN", token)
    monkeypatch.setenv("SOMETHING_ELSE", token)
    assert no_token_in_env(launch.clean_env(), token) and "PATH" in launch.clean_env()


# ===== 4. the guard-off decision, the $10/h limit, the shared lock, the full cap (ported from the stage-1 kit) =========
def _guard_off(w, **change) -> tuple[str, str]:
    rec = {"kind": "stage1 user decision: budget guard off", "user_words": rk.USER_WORDS, "utc": "2026-10-25T12:00:00Z",
           "recorded_by": "test", **change}
    return w.record(rec)


class _StopLoop(Exception):
    pass


def _launch_round(w, monkeypatch, guard_exit: int) -> tuple[list, list]:
    """launch.py's create loop for block 0's host with fake children: reconcile ok, budget.py check exits ``guard_exit``
    with a balance line, host.py create writes pod.json. Returns (the children run, the log lines)."""
    launch = importlib.import_module("launch")
    plan = w.plan()
    ran, logged = [], []
    line = json.dumps({"balance": 3.21, "committed_upper_usd": 9.0, "new_pod_upper_usd": 15.73, "reserve_usd": 6.0,
                       "allowed": guard_exit == 0})

    def run(args, **kwargs):
        ran.append(args[1:3])
        assert "HF_TOKEN" not in (kwargs.get("env") or {})
        if args[1:3] == ["host.py", "create"]:
            write_json(w.root / "hosts" / args[3] / "pod.json", {"id": "pod-x"})
        out = line if args[1] == "budget.py" else ""
        return subprocess.CompletedProcess(args, guard_exit if args[1] == "budget.py" else 0, out, "")

    def sleep(seconds):
        raise _StopLoop()
    monkeypatch.setattr(launch, "log", lambda **f: logged.append(f))
    try:
        launch._create_all(plan, [host_of(w)], run, lambda *a, **k: None, sleep)
    except _StopLoop:
        pass
    return ran, logged


@pytest.mark.parametrize("recorded, guard_exit, created", [(False, 3, False), (False, 0, True), (False, 1, False),
                                                           (True, 3, True), (True, 0, True), (True, 1, False)])
def test_launch_goes_past_the_guards_refusal_only_with_the_users_recorded_decision(wo, monkeypatch, recorded, guard_exit,
                                                                                    created):
    """Without the record the guard is as before (a refusal, exit 3, stops the create); with it, a refusal is logged
    beside the decision and the create goes on; the guard's live-balance read must still succeed (any other exit
    refuses either way), and budget.py check runs before every create (the stage-1 kit's test, on block 0)."""
    w = wo
    h = w.tool.record_simple("guard_off", *_guard_off(w))["sha256"] if recorded else None
    ran, logged = _launch_round(w, monkeypatch, guard_exit)
    assert ["budget.py", "check"] in ran and ran.index(["budget.py", "check"]) < len(ran)
    assert (["host.py", "create"] in ran) is created
    events = [f.get("event") for f in logged]
    assert ("budget-guard-refused" in events) is (not created)
    off = [f for f in logged if f.get("event") == "budget-guard-off"]
    if recorded and created:
        assert off == [{"host": host_of(w), "event": "budget-guard-off", "guard_exit": guard_exit, "decision_sha256": h,
                        "detail": json.dumps({"balance": 3.21, "committed_upper_usd": 9.0, "new_pod_upper_usd": 15.73,
                                              "reserve_usd": 6.0, "allowed": guard_exit == 0})}]
    else:
        assert off == []


def _extend(w, monkeypatch, guard_exit: int):
    host = importlib.import_module("host")
    write_json(w.root / "hosts" / host_of(w) / "pod.json", {"id": "pod-x", "name": host.name_of(host_of(w)),
                                                            "cap_stop_utc": "2026-11-20T12:00:00+00:00"})
    monkeypatch.setattr(host, "ssh_base", lambda h: [])
    ran = []

    def runner(args, **kwargs):
        ran.append(args[1] if args[0] != "ssh" else "ssh")
        assert "HF_TOKEN" not in (kwargs.get("env") or {})
        if args[0] == "ssh":
            return subprocess.CompletedProcess(args, 0, json.dumps({"governs": True, "acknowledged": True, "lease": "l1",
                                                                    "stop_at_utc": "2026-11-21T00:00:00+00:00"}), "")
        return subprocess.CompletedProcess(args, guard_exit, '{"allowed": false}', "")
    return host, ran, runner


@pytest.mark.parametrize("recorded, guard_exit, extended", [(False, 3, False), (True, 3, True), (True, 1, False),
                                                            (False, 0, True)])
def test_extend_cap_goes_past_the_guards_refusal_only_with_the_users_recorded_decision(wo, monkeypatch, recorded,
                                                                                       guard_exit, extended):
    w = wo
    monkeypatch.setenv("HF_TOKEN", fake_token())
    h = w.tool.record_simple("guard_off", *_guard_off(w))["sha256"] if recorded else None
    host, ran, runner = _extend(w, monkeypatch, guard_exit)
    far = 400 * 24 * 3600                                            # past the recorded stop: the guard runs
    if not extended:
        with pytest.raises(SystemExit, match="the budget guard refused the extension"):
            host.extend_cap(host_of(w), far, runner=runner)
        assert ran[-1].endswith("budget.py") and "ssh" not in ran
        return
    out = host.extend_cap(host_of(w), far, runner=runner)
    assert ran[0].endswith("budget.py") and ran[-1] == "ssh"                 # the guard still runs first (the read)
    saved = json.loads((w.root / "hosts" / host_of(w) / "cap-override.json").read_text())
    if recorded:
        assert out["budget_guard"] == saved["budget_guard"] == "off" and out["decision_sha256"] == h
        assert out["guard_exit"] == guard_exit
    else:
        assert "budget_guard" not in out                                     # as before


ABSENT = object()


# ===== 4b. RunPod REST v2 (the lead's ruling R-91): the transport, the one record mapping, create, read, stop, the ====
# listing over every page, the budget's count by status, account.py; nothing of a pod's env in a file or a printout.
# The fake answers behind host.api's urlopen (no network): the real api() builds every request, so each test also holds
# the v2 base URL, the Authorization header and the JSON body. tests/fixtures/runpod_v2_pods_openapi_extract.json is
# RunPod's own v2 OpenAPI file (SHA-256 in the extract), structure only: the fake's replies and the kit's request
# bodies are checked against it by spec_errors (a small JSON Schema reader; this Python has no jsonschema).
V2_SPEC = json.loads((Path(__file__).resolve().parent / "fixtures" / "runpod_v2_pods_openapi_extract.json").read_text())
V2_SCHEMAS = V2_SPEC["schemas"]
V2_BASE = "https://api.runpod.io/v2"
V2_STATUSES = ("PROVISIONING", "STARTING", "RUNNING", "EXITED", "ERROR", "TERMINATED")
OPERATOR_KEY = "fake-operator-key-for-the-r91-tests"
ENV_CANARY = "r91-reply-env-canary-" + "q7" * 10           # in every fake pod's env, args and cmd, and in error texts
REQUEST_ENV_CANARY = "r91-request-env-canary-" + "k3" * 10   # in the env a create sends
RECORD_KEYS = ("id", "name", "desiredStatus", "costPerHr", "machineId", "lastStartedAt", "lastStatusChange", "publicIp",
               "portMappings", "gpu", "volumeInGb", "containerDiskInGb")
PUBLIC_KEY_TEXT = "synthetic public key " + REQUEST_ENV_CANARY   # ssh/key.pub: the request's PUBLIC_KEY (RV-7)
INTENT_KEYS = {"utc", "cap_stop_utc", "cap_hours", "request_without_env", "env_names"}   # create-intent.json, all of it
SSH_IP, SSH_PORT = "203.0.113.7", 40022                     # TEST-NET-3: never a real address


def _schema(node: dict) -> dict:
    return V2_SCHEMAS[node["$ref"].rsplit("/", 1)[-1]] if "$ref" in node else node


def declared_properties(node: dict) -> set:
    """The property names a schema evaluates, through $ref and allOf (what unevaluatedProperties: false allows)."""
    node = _schema(node)
    names = set(node.get("properties", {}))
    for part in node.get("allOf", []):
        names |= declared_properties(part)
    return names


def _is_type(value, name: str) -> bool:
    return {"object": isinstance(value, dict), "array": isinstance(value, list), "string": isinstance(value, str),
            "boolean": isinstance(value, bool), "null": value is None,
            "integer": isinstance(value, int) and not isinstance(value, bool),
            "number": isinstance(value, (int, float)) and not isinstance(value, bool)}[name]


def spec_errors(value, node: dict, where: str = "$") -> list[str]:
    """Why ``value`` does not match a schema of the v2 extract ([] when it matches). Reads the keywords the extract's
    pod schemas use: $ref, allOf, anyOf, not, if/then, type, enum, required, properties, additionalProperties,
    unevaluatedProperties: false, items, minimum, maximum, minLength, minItems, maxItems, pattern."""
    node = _schema(node)
    known = {"$ref", "allOf", "anyOf", "not", "if", "then", "type", "enum", "required", "properties", "format", "default",
             "additionalProperties", "unevaluatedProperties", "items", "minimum", "maximum", "minLength", "minItems",
             "maxItems", "pattern"}
    assert set(node) <= known, f"{where}: a schema keyword this reader does not know: {sorted(set(node) - known)}"
    out = []
    for part in node.get("allOf", []):
        out += spec_errors(value, part, where)
    if "anyOf" in node and all(spec_errors(value, part, where) for part in node["anyOf"]):
        out.append(f"{where}: matches no anyOf branch")
    if "not" in node and not spec_errors(value, node["not"], where):
        out.append(f"{where}: matches a schema it must not")
    if "if" in node and not spec_errors(value, node["if"], where):
        out += spec_errors(value, node.get("then", {}), where)
    if "type" in node:
        types_ = node["type"] if isinstance(node["type"], list) else [node["type"]]
        if not any(_is_type(value, t) for t in types_):
            return out + [f"{where}: not of type {'/'.join(types_)}"]
    if "enum" in node and value not in node["enum"]:
        out.append(f"{where}: {value!r} is not one of {node['enum']}")
    if isinstance(value, dict):
        out += [f"{where}: missing property {name!r}" for name in node.get("required", []) if name not in value]
        for name, sub in node.get("properties", {}).items():
            if name in value:
                out += spec_errors(value[name], sub, f"{where}.{name}")
        extra = node.get("additionalProperties")
        if extra is False or isinstance(extra, dict):
            for name in sorted(set(value) - set(node.get("properties", {}))):
                out += [f"{where}: additional property {name!r}"] if extra is False else \
                    spec_errors(value[name], extra, f"{where}.{name}")
        if node.get("unevaluatedProperties") is False:
            out += [f"{where}: additional property {name!r}" for name in sorted(set(value) - declared_properties(node))]
    if isinstance(value, list):
        if "items" in node:
            for i, item in enumerate(value):
                out += spec_errors(item, node["items"], f"{where}[{i}]")
        if len(value) < node.get("minItems", 0) or len(value) > node.get("maxItems", len(value)):
            out.append(f"{where}: wrong number of items")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value < node.get("minimum", value) or value > node.get("maximum", value):
            out.append(f"{where}: {value!r} is out of range")
    if isinstance(value, str):
        if len(value) < node.get("minLength", 0) or ("pattern" in node and not re.search(node["pattern"], value)):
            out.append(f"{where}: {value!r} has the wrong form")
    return out


def v2_pod(pod_id: str = "pod-synthetic", name: str = "a-pod", status: str = "RUNNING", cost=1.79, **change) -> dict:
    """A REST v2 pod object in the specification's form (test_r91_the_fakes_have_the_specifications_form holds it
    to the extract's Pod schema): the live SSH mapping only while RUNNING, and the canary in env, args and cmd."""
    running = status == "RUNNING"
    direct = {"host": SSH_IP, "port": SSH_PORT, "username": "root", "command": f"ssh root@{SSH_IP} -p {SSH_PORT}"}
    pod = {"id": pod_id, "name": name, "status": status,
           "actions": ["stop", "restart", "terminate"] if running else ["start", "terminate"],
           "image": "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404", "args": "echo " + ENV_CANARY,
           "cmd": ["bash", "-c", "echo " + ENV_CANARY], "entrypoint": [], "disk": 60,
           "mounts": {"persistent": {"size": 50, "path": "/workspace"}}, "ports": ["22/tcp"],
           "env": {"PUBLIC_KEY": ENV_CANARY, "POD_TIMER_B64_00": ENV_CANARY}, "registry": None, "cloud": "SECURE",
           "dataCenterId": "US-XX-1", "cudaVersion": "12.8",
           "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1, "vcpuCount": 16, "memory": 117},
           "ssh": {"proxy": None, "direct": direct if running else None}, "template": None, "cost": cost,
           "locked": False, "globalNetworking": {"enabled": False},
           "runtime": {"uptime": 60, "ports": [{"private": 22, "public": SSH_PORT, "type": "tcp", "ip": SSH_IP}]}
           if running else None,
           "createdAt": "2026-11-27T12:00:00Z", "startedAt": "2026-11-27T12:02:00Z" if running else None}
    pod.update(change)
    return {k: v for k, v in pod.items() if v is not ABSENT}


class FakeRunpod:
    """RunPod REST v2 behind host.api's urlopen: GET /pods (pages of ``page_size``, the server's default, or of the
    request's ``limit`` when that is smaller: v2's rule, 1-1000; a cursor that needs URL quoting),
    POST /pods (201, the created pod, PROVISIONING), GET /pods/ID, POST /pods/ID/action ({"action": "stop"} moves the
    pod to ``after_stop``). Any other method, path, host or Authorization header fails the test. ``answers`` forces
    replies per kind of call ("list", "create", "read", "action"), in order: (status, body), or None for the usual
    reply; when a kind's list is used up the usual replies go on. ``calls`` holds (method, path, body) as sent;
    ``slept`` the seconds host.SLEEP was asked for. ``at_create`` (fix round 3), when set, is called with the body
    of each POST /pods as it arrives, before any reply: what is on disk at that moment is what a create in flight
    leaves. ``at_action`` (fix round 4), when set, is called with the pod id of each POST /pods/ID/action as it
    arrives, before the action is done or any reply is made."""

    def __init__(self, pods=(), page_size: int = 1000, price=1.79, after_stop="EXITED", answers: dict | None = None,
                 created: dict | None = None):
        self.pods, self.page_size, self.price, self.after_stop = [dict(p) for p in pods], page_size, price, after_stop
        self.created = dict(created or {})                    # more fields of the pod a create makes
        self.answers = {kind: list(queue) for kind, queue in (answers or {}).items()}
        self.calls, self.kinds, self.slept = [], [], []
        self.at_create = None
        self.at_action = None

    def install(self, monkeypatch, host):
        monkeypatch.setenv("RUNPOD_OPERATOR_API_KEY", OPERATOR_KEY)
        monkeypatch.setattr(host, "urllib", types.SimpleNamespace(
            request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=self.urlopen),
            error=urllib.error, parse=urllib.parse))
        monkeypatch.setattr(host, "SLEEP", self.slept.append)
        return self

    def urlopen(self, request, timeout=None):
        url, method = request.full_url, request.get_method()
        assert url.startswith(V2_BASE + "/"), f"not a REST v2 URL: {url}"
        assert request.get_header("Authorization") == "Bearer " + OPERATOR_KEY and timeout == 60
        path = url[len(V2_BASE):]
        body = json.loads(request.data) if request.data else None
        self.calls.append((method, path, body))
        status, reply = self.answer(method, path, body)
        data = b"" if reply is None else json.dumps(reply).encode()
        if status >= 400:
            raise urllib.error.HTTPError(url, status, "synthetic", None, io.BytesIO(data))
        return FakeResponse(status, data)

    def find(self, pod_id: str):
        return next((p for p in self.pods if p.get("id") == pod_id), None)

    def answer(self, method: str, path: str, body):
        route, _, query = path.partition("?")
        params = urllib.parse.parse_qs(query, keep_blank_values=True, strict_parsing=bool(query))
        one, action = re.fullmatch(r"/pods/([^/?]+)", route), re.fullmatch(r"/pods/([^/?]+)/action", route)
        kind = ("list" if (method, route) == ("GET", "/pods") else "create" if (method, route) == ("POST", "/pods")
                else "read" if method == "GET" and one else "action" if method == "POST" and action else None)
        assert kind, f"not a REST v2 call this kit makes: {method} {path}"
        self.kinds.append(kind)
        if kind == "create" and self.at_create is not None:
            self.at_create(body)
        if kind == "action" and self.at_action is not None:
            self.at_action(action.group(1))
        queue = self.answers.get(kind) or []
        forced = queue.pop(0) if queue else None
        if forced is not None:
            return forced
        if kind == "list":
            assert set(params) <= {"includeClusterPods", "cursor", "limit"}
            limit = params.get("limit", [str(self.page_size)])
            assert len(limit) == 1 and re.fullmatch(r"[1-9]\d{0,3}", limit[0]) and int(limit[0]) <= 1000   # v2: 1-1000
            start = int(re.fullmatch(r"cur/(\d+)\+=", params["cursor"][0]).group(1)) if "cursor" in params else 0
            end = start + min(self.page_size, int(limit[0]))
            more = end < len(self.pods)
            return 200, {"pods": self.pods[start:end],
                         "pagination": {"nextCursor": f"cur/{end}+=" if more else None, "hasNextPage": more}}
        if kind == "create":
            pod = v2_pod("pod-synthetic", body["name"], "PROVISIONING", cost=self.price, **self.created)
            self.pods.append(pod)
            return 201, pod
        pod = self.find((one or action).group(1))
        if pod is None:
            return 404, {"title": "Not Found", "status": 404, "detail": "pod not found " + ENV_CANARY}
        if kind == "action":
            if body != {"action": "stop"}:
                return 422, {"title": "Unprocessable Entity", "status": 422, "detail": "Request validation failed."}
            pod.update(status=self.after_stop, runtime=None, ssh={"proxy": None, "direct": None})
        return 200, pod

    def sent(self, kind: str) -> list:
        return [call for call, k in zip(self.calls, self.kinds) if k == kind]


def _host_with(w, monkeypatch, **fake):
    """The World's host module with a FakeRunpod behind its api() and block 0's host folder."""
    host = importlib.import_module("host")
    return host, FakeRunpod(**fake).install(monkeypatch, host), host_of(w)


def _pod_record(w, host, pod_id: str = "pod-synthetic", **more) -> None:
    write_json(w.root / "hosts" / host_of(w) / "pod.json", {"id": pod_id, "name": host.name_of(host_of(w)), **more})


def _settings_env(cap_minutes: str) -> dict:
    """The fake stop timer settings' env: each value holds the request's canary."""
    return {"POD_TIMER_CAP_MINUTES": f"{cap_minutes} {REQUEST_ENV_CANARY}", "POD_TIMER_B64_00": REQUEST_ENV_CANARY,
            "POD_TIMER_STATE_DIR": "/workspace/.pod-timer/" + REQUEST_ENV_CANARY}


def _timer_settings(w, monkeypatch, host, seen: dict) -> None:
    """Replaces host.py's one child (the stop timer's settings): records the cap and the child's environment. EVERY
    value of the settings' env and the public key hold the request's canary (RV-7), so one env value in a saved file
    or a printout is seen whichever variable it is."""
    (w.root / "ssh").mkdir(exist_ok=True)
    (w.root / "ssh" / "key.pub").write_text(PUBLIC_KEY_TEXT + "\n")

    def timer_settings(args, **kwargs):
        seen["cap_minutes"] = args[args.index("--cap-minutes") + 1]
        seen["env_clean"] = "HF_TOKEN" not in kwargs["env"]
        out = Path(args[args.index("--out") + 1])
        out.write_text(json.dumps({"env": _settings_env(seen["cap_minutes"]),
                                   "docker_start_cmd": ["bash", "-c", "set -o pipefail; echo 'two words'"],
                                   "cap_stop_utc": "2026-11-20T20:00:00+00:00"}))
        return subprocess.CompletedProcess(args, 0)
    monkeypatch.setattr(host, "subprocess", argparse.Namespace(run=timer_settings, DEVNULL=subprocess.DEVNULL))


@pytest.mark.parametrize("price, created", [(1.79, True), (10.0, True), (10.01, False), (float("nan"), False),
                                            (float("inf"), False), (None, False), (ABSENT, False), ("1.79", False),
                                            (True, False), (10 ** 400, False), (0, False), (0.0, False), (-1, False),
                                            (-0.01, False), (0.01, True)])
def test_create_refuses_a_missing_non_finite_or_over_ten_dollar_price_and_names_the_78b_pod(wf, monkeypatch, price,
                                                                                            created):
    """The $10/h create-time limit, the stop timer settings at the host's cap and stop-never-delete, with the user's
    guard-off decision recorded (not part of the switch); the pod is named attribution-s78-<host> (rules_78b's prefix,
    never stage 1's or Gate B's); an integer too large for a float is refused cleanly (the OLMo 3 kit's fix). R-91
    point 7: the price is REST v2's ``cost`` (the record's costPerHr); a reply that holds only v1's costPerHr has no
    price, so the pod is stopped at once by the v2 stop action. R-92 (RW-5, choice A): a price that is not above 0
    (0, 0.0, a negative number) is no price either, so that pod is stopped at once too."""
    w = wf
    w.init()
    w.tool.record_simple("guard_off", *_guard_off(w))
    assert w.rules.guard_off_record(w.root) is not None
    host, fake, name = _host_with(w, monkeypatch, price=price)
    assert host.MAX_PRICE == 10.0 and host.name_of(name) == f"attribution-s78-{w.family}-0-1"
    assert host.price_allowed(10 ** 400) is False and host.price_allowed(10.0) is True and host.price_allowed(True) is False
    cap = w.plan()["hosts"][name]["cap_hours"]
    seen = {}
    _timer_settings(w, monkeypatch, host, seen)
    monkeypatch.setenv("HF_TOKEN", fake_token())
    if created:
        record = host.create(name)
        assert record["id"] == "pod-synthetic" and record["costPerHr"] == price and fake.sent("action") == []
    else:
        with pytest.raises(SystemExit, match=r"above \$10\.00/h"):
            host.create(name)
        assert fake.sent("action")[0] == ("POST", "/pods/pod-synthetic/action", {"action": "stop"})
        assert (w.root / "hosts" / name / "price-guard-stop.json").exists()    # fix round 6 (VY-3), as VX-5's assert
        guard = json.loads((w.root / "hosts" / name / "price-guard-stop.json").read_text())
        assert guard["stop"]["confirmed"] is True and guard["stop"]["desiredStatus"] == "EXITED"
        assert fake.kinds == ["list", "create", "action", "read"]          # stopped at once: nothing between
    assert seen["cap_minutes"] == str(int(cap * 60)) and seen["env_clean"]  # the in-pod stop timer at the cap
    assert not any(m == "DELETE" for m, _, _ in fake.calls)                  # stop, never delete
    names = [body["name"] for _, _, body in fake.sent("create")]
    assert names == [f"attribution-s78-{w.family}-0-1"] and not any("s1-" in n or "gateb" in n for n in names)
    intent = json.loads((w.root / "hosts" / name / "create-intent.json").read_text())
    assert "env" not in intent["request_without_env"] and "HF_TOKEN" not in intent["env_names"]


def test_r91_a_reply_with_only_the_v1_price_key_has_no_price_and_the_pod_is_stopped(wo, monkeypatch):
    """R-91 point 7: costPerHr is read from v2's ``cost``. A created pod whose reply holds costPerHr (v1's key) and
    no cost is a pod without a price: stopped at once."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch, price=ABSENT, created={"costPerHr": 1.5})
    _timer_settings(w, monkeypatch, host, {})
    with pytest.raises(SystemExit, match=r"price None/h is missing"):
        host.create(name)
    assert [body for _, _, body in fake.sent("action")] == [{"action": "stop"}]
    assert json.loads((w.root / "hosts" / name / "pod.json").read_text())["costPerHr"] is None


def test_the_guard_reads_every_kit_folder_beside_the_working_copy_and_shares_the_lock(wo):
    """budget.py's KITS_GLOB and LOCK_NAME are the stage-1 kit's (KD7, C7): KITS_GLOB family-probe-* sees every 7-8B
    working copy (tmp/family-probe-s78-<family>-<block>) and the one lock file is beside the kits. R-91 (27 Nov): this
    kit's budget.py reads the pods over REST v2, so it is no longer the stage-1 kit's file byte for byte; the two
    shared names still are the same lines in both files."""
    w = wo
    budget = importlib.import_module("budget")
    assert budget.KITS_GLOB == ("family-probe-*", "gate-b-olmo*", "stage1-olmo*")
    assert budget.LOCK_NAME == "family-probe-budget.lock" == w.r78.LOCK_NAME
    assert budget.RESERVE_USD == 6.0 and budget.PLANNING_PRICE == 1.85
    for name in ("family-probe-s78-llama31-8b-0", "gate-b-olmo", "stage1-olmo", "family-probe-x", "other-kit", "s78-elsewhere"):
        (w.root.parent / name).mkdir(exist_ok=True)
    found = {p.name for p in budget.kit_folders()}
    assert {"family-probe-s78-olmo2-7b-0", "family-probe-s78-llama31-8b-0", "gate-b-olmo", "stage1-olmo", "family-probe-x"} <= found
    assert not found & {"other-kit", "s78-elsewhere"}
    assert all(n.startswith(("family-probe-", "gate-b-olmo", "stage1-olmo")) for n in found)   # the World's fixture folder too
    with budget.lock():
        assert (w.root.parent / "family-probe-budget.lock").exists()
    text = (w.root / "budget.py").read_text()
    for line in ('\nKITS_GLOB = ("family-probe-*", "gate-b-olmo*", "stage1-olmo*")', '\nLOCK_NAME = "family-probe-budget.lock"\n'):
        assert line in text and line in (STAGE1 / "budget.py").read_text()     # the same lines in both kits' files
    assert "def main() -> int:" in text and "RUNPOD_OPERATOR_API_KEY" in text and "HF_TOKEN" not in text


def test_the_guard_counts_the_new_pod_at_its_full_cap(wo, monkeypatch, capsys):
    """8.5 h x $1.85 = $15.725: with $21.725 free the pod leaves exactly the $6 reserve (allowed); $21.72 refuses."""
    budget = importlib.import_module("budget")
    for free, code in ((21.725, 0), (21.72, 3)):
        monkeypatch.setattr(budget, "projection", lambda free=free: {"balance": free, "committed_upper_usd": 0.0,
                                                                     "free_after_commitments_usd": free, "reserve_usd": 6.0})
        monkeypatch.setattr(sys, "argv", ["budget.py", "check", "8.5", "1.85"])
        assert budget.main() == code
        assert json.loads(capsys.readouterr().out)["new_pod_upper_usd"] == rk.cents(8.5 * 1.85)
    assert (wo.root / "budget-checks.jsonl").read_text().count("\n") == 2


def test_r91_the_fakes_have_the_specifications_form(wo):
    """The fake's pods, its listing and its error reply match RunPod's v2 schemas (Pod, ListPodsResponse,
    ErrorResponse), for every status of the specification; the kit's status list is the specification's; and the
    reader has teeth (a missing required field, a wrong type and an unknown enum value are each reported)."""
    assert V2_SPEC["openapi"] == "3.1.0" and V2_SPEC["server"] + "/v2" == V2_BASE and len(V2_SPEC["source_sha256"]) == 64
    assert tuple(V2_SCHEMAS["PodStatus"]["enum"]) == V2_STATUSES
    for status in V2_STATUSES:
        assert spec_errors(v2_pod(status=status), V2_SCHEMAS["Pod"]) == [], status
    fake = FakeRunpod([v2_pod(f"p{i}", status=s) for i, s in enumerate(V2_STATUSES)], page_size=4)
    for path in ("/pods", "/pods?cursor=" + urllib.parse.quote("cur/4+=", safe="")):
        assert spec_errors(fake.answer("GET", path, None)[1], V2_SCHEMAS["ListPodsResponse"]) == []
    assert spec_errors(fake.answer("GET", "/pods/none", None)[1], V2_SCHEMAS["ErrorResponse"]) == []
    assert spec_errors(fake.answer("POST", "/pods", {"name": "n"})[1], V2_SCHEMAS["Pod"]) == []
    broken = v2_pod()
    del broken["cost"]
    assert spec_errors(broken, V2_SCHEMAS["Pod"]) == ["$: missing property 'cost'"]
    assert spec_errors(v2_pod(status="PAUSED"), V2_SCHEMAS["Pod"]) != []
    assert spec_errors(v2_pod(disk="60"), V2_SCHEMAS["Pod"]) == ["$.disk: not of type integer"]
    assert spec_errors({"pods": []}, V2_SCHEMAS["ListPodsResponse"]) == ["$: missing property 'pagination'"]
    operations = V2_SPEC["operations"]                      # the four calls the kit makes are operations of the file
    assert {"GET /v2/pods", "POST /v2/pods", "GET /v2/pods/{id}", "POST /v2/pods/{id}/action"} == set(operations)
    assert {p["name"] for p in operations["GET /v2/pods"]["parameters"]} >= {"includeClusterPods", "cursor", "limit"}
    assert operations["POST /v2/pods"]["request"] == "CreatePodRequest"
    assert operations["POST /v2/pods"]["responses_2xx"] == {"201": "Pod", "202": "QueuedPod"}
    assert operations["POST /v2/pods/{id}/action"]["request"] == "PodActionRequest"


def test_r91_api_calls_rest_v2_with_the_bearer_key_and_keeps_only_the_names_of_an_errors_fields(wo, monkeypatch):
    """R-91 point 1: one transport, https://api.runpod.io/v2, the key in the Authorization header only. A reply that is
    not 2xx gives its status and the NAMES of the v2 error fields: no text of the reply (it can repeat the request's
    env) is returned. Without a reply the status is 0 and the exception's class name is all that is kept."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-1")])
    assert host.REST == V2_BASE == "https://api.runpod.io/v2"
    assert host.ERROR_FIELDS == tuple(V2_SCHEMAS["ErrorResponse"]["required"]) + ("errors", "code")
    assert set(host.ERROR_FIELDS) == set(V2_SCHEMAS["ErrorResponse"]["properties"])
    for file in ("host.py", "budget.py", "account.py"):        # no REST v1 host or path is left in the three tools
        text = (w.root / file).read_text()
        assert "rest.runpod.io" not in text and "/stop\"" not in text and "/v1" not in text, file
    status, body = host.api("GET", "/pods/pod-1")
    assert status == 200 and body["id"] == "pod-1" and fake.calls == [("GET", "/pods/pod-1", None)]
    status, body = host.api("POST", "/pods/pod-1/action", {"action": "stop"})
    assert status == 200 and fake.calls[-1] == ("POST", "/pods/pod-1/action", {"action": "stop"})
    error = {"title": "Unprocessable Entity", "status": 422, "detail": "bad env " + ENV_CANARY,
             "errors": ["$.env: " + ENV_CANARY], "extra_" + ENV_CANARY: 1}
    for code, reply, fields in ((422, error, ["title", "status", "detail", "errors"]),
                                (409, {**error, "code": "POD_BUSY"}, ["title", "status", "detail", "errors", "code"]),
                                (500, [ENV_CANARY], []), (404, None, []), (401, ENV_CANARY, [])):
        fake.answers["read"] = [(code, reply)]
        status, body = host.api("GET", "/pods/pod-1")
        assert status == code and body == {"error": {"fields": fields}} and isinstance(body, host.Failure)
        assert ENV_CANARY not in json.dumps(body)

    def no_reply(request, timeout=None):
        raise urllib.error.URLError("no route " + ENV_CANARY)
    monkeypatch.setattr(host.urllib.request, "urlopen", no_reply)
    assert host.api("GET", "/pods/pod-1") == (0, {"error": "URLError"})
    monkeypatch.delenv("RUNPOD_OPERATOR_API_KEY")
    with pytest.raises(SystemExit, match="RUNPOD_OPERATOR_API_KEY is not set"):
        host.api("GET", "/pods/pod-1")


def test_r91_record_of_gives_the_kits_record_keys_each_from_its_v2_field(wo):
    """R-91 point 2: ONE mapping from a v2 pod object to the kit's record. The key set is SAFE's twelve keys (the
    kit's record fields, unchanged); each key comes from its v2 field and from no other; nothing else of the pod (its
    env, args, cmd) is in the record; a reply that is not an object gives every key as None."""
    host = importlib.import_module("host")
    assert host.SAFE == RECORD_KEYS
    pod = v2_pod("pod-9", "the-name", "RUNNING", cost=2.25, disk=61, startedAt="2026-11-27T12:02:03Z",
                 mounts={"persistent": {"size": 52, "path": "/workspace"}}, dataCenterId="US-ZZ-9",
                 machineId="v1-machine", desiredStatus="EXITED", costPerHr=9.0, publicIp="198.51.100.1",
                 portMappings={"22": 1}, volumeInGb=1, containerDiskInGb=2, lastStartedAt="v1", lastStatusChange="v1")
    record = host.record_of(pod)
    assert tuple(record) == RECORD_KEYS                                    # exactly the kit's keys, in SAFE's order
    assert record == {"id": "pod-9", "name": "the-name", "desiredStatus": "RUNNING", "costPerHr": 2.25,
                      "machineId": None, "lastStartedAt": "2026-11-27T12:02:03Z", "lastStatusChange": None,
                      "publicIp": SSH_IP, "portMappings": {"22": SSH_PORT},
                      "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1, "vcpuCount": 16, "memory": 117},
                      "volumeInGb": 52, "containerDiskInGb": 61}
    assert ENV_CANARY not in json.dumps(record)
    sources = {"id": ("id", "other-id"), "name": ("name", "other-name"), "desiredStatus": ("status", "STARTING"),
               "costPerHr": ("cost", 3.5), "lastStartedAt": ("startedAt", "2026-11-28T00:00:00Z"),
               "gpu": ("gpu", {"id": "another", "count": 2, "vcpuCount": 1, "memory": 1}),
               "volumeInGb": ("mounts", {"persistent": {"size": 77, "path": "/workspace"}}),
               "containerDiskInGb": ("disk", 88)}
    expected = {**{key: value for key, (_, value) in sources.items()}, "volumeInGb": 77}
    for key, (field, value) in sources.items():                           # one v2 field moves one record key
        changed = host.record_of({**pod, field: value})
        moved = {k for k in RECORD_KEYS if changed[k] != record[k]}
        assert moved == {key}, (key, moved)
        assert changed[key] == expected[key]
    for field in ("env", "args", "cmd", "entrypoint", "image", "ports", "dataCenterId", "cudaVersion", "actions",
                  "template", "locked", "registry", "cloud", "createdAt", "globalNetworking", "machineId",
                  "desiredStatus", "costPerHr", "publicIp", "portMappings", "volumeInGb", "containerDiskInGb",
                  "lastStartedAt", "lastStatusChange"):                    # no other field of the pod is read
        assert host.record_of({**pod, field: "moved-" + ENV_CANARY}) == record, field
    for no_status in ({k: v for k, v in pod.items() if k != "status"}, {**pod, "status": None}):   # RV-3: v1's key
        assert no_status["desiredStatus"] == "EXITED" and host.record_of(no_status)["desiredStatus"] is None   # is no status
    nothing = dict.fromkeys(RECORD_KEYS)
    for reply in (None, [], "text", 7, host.Failure(error="URLError")):
        assert host.record_of(reply) == nothing
    assert host.record_of({"mounts": {"network": [{"volumeId": "v", "path": "/workspace"}]}})["volumeInGb"] is None
    assert host.record_of({"mounts": "odd", "runtime": "odd", "ssh": "odd"}) == nothing


RUNTIME_22 = {"private": 22, "public": SSH_PORT, "type": "tcp", "ip": SSH_IP}
DIRECT = {"host": "198.51.100.9", "port": 41000, "username": "root", "command": "ssh"}
SSH_CASES = {
    "runtime ports: 22 over tcp among others": ("RUNNING", [{"private": 8888, "public": 1, "type": "http", "ip": "192.0.2.1"},
                                                            {"private": 22, "public": 2, "type": "udp", "ip": "192.0.2.2"},
                                                            RUNTIME_22], None, (SSH_IP, SSH_PORT)),
    "runtime ports win over ssh.direct": ("RUNNING", [RUNTIME_22], DIRECT, (SSH_IP, SSH_PORT)),
    "type in capitals": ("RUNNING", [{**RUNTIME_22, "type": "TCP"}], None, (SSH_IP, SSH_PORT)),
    "runtime ports of a pod that is still starting": ("STARTING", [RUNTIME_22], None, (SSH_IP, SSH_PORT)),
    "runtime ports left on a stopped pod (R-93: the record keeps the last address)": ("EXITED", [RUNTIME_22], None,
                                                                                      (SSH_IP, SSH_PORT)),
    "runtime ports left on a stopped pod win over ssh.direct": ("EXITED", [RUNTIME_22], DIRECT, (SSH_IP, SSH_PORT)),
    "runtime ports on a pod in ERROR": ("ERROR", [RUNTIME_22], None, (SSH_IP, SSH_PORT)),
    "another private port only": ("RUNNING", [{**RUNTIME_22, "private": 2222}], None, (None, None)),
    "port 22 over udp only": ("RUNNING", [{**RUNTIME_22, "type": "udp"}], None, (None, None)),
    "no public port yet": ("RUNNING", [{**RUNTIME_22, "public": None}], None, (None, None)),
    "no ip yet": ("RUNNING", [{**RUNTIME_22, "ip": None}], None, (None, None)),
    "a public port that is no port": ("RUNNING", [{**RUNTIME_22, "public": 70000}], None, (None, None)),
    "a public port that is a boolean (not the specification's form)": ("RUNNING", [{**RUNTIME_22, "public": True}], None,
                                                                       (None, None)),
    "no runtime: ssh.direct while RUNNING": ("RUNNING", None, DIRECT, ("198.51.100.9", 41000)),
    "no usable runtime port: ssh.direct while RUNNING": ("RUNNING", [{**RUNTIME_22, "public": None}], DIRECT,
                                                         ("198.51.100.9", 41000)),
    "ssh.direct left on a stopped pod": ("EXITED", None, DIRECT, (None, None)),
    "ssh.direct on a pod that is starting": ("STARTING", None, DIRECT, (None, None)),
    "ssh.direct on a pod in ERROR": ("ERROR", None, DIRECT, (None, None)),
    "ssh.direct without a port (not the specification's form)": ("RUNNING", None, {**DIRECT, "port": None}, (None, None)),
    "neither": ("RUNNING", None, None, (None, None)),
    "provisioning": ("PROVISIONING", None, None, (None, None)),
}


@pytest.mark.parametrize("case", sorted(SSH_CASES))
def test_r91_the_ssh_address_is_port_22_over_tcp_from_the_v2_ports_and_connection_refuses_without_one(wo, monkeypatch,
                                                                                                      case):
    """R-91 point 2 (publicIp, portMappings) and connection(): the address is the public mapping of the pod's own
    port 22 over TCP (runtime.ports[]; else ssh.direct, only while RUNNING: the specification says it can stay on a
    stopped pod). A pod without one (starting, stopped, no port yet) refuses: no SSH address yet. R-93 (VR-4):
    runtime.ports[] is read in EVERY status, so a stopped pod that still lists its port (the account's last create
    (24 Nov 2026, over REST v2) showed one for some seconds) keeps its last address in the record, as the v1 records
    did; ssh to it then ends in its connection timeout (ConnectTimeout=15), not in a refusal."""
    w = wo
    status, ports, direct, want = SSH_CASES[case]
    pod = v2_pod("pod-synthetic", status=status, runtime=None if ports is None else {"uptime": 1, "ports": ports},
                 ssh={"proxy": None, "direct": direct})
    assert (spec_errors(pod, V2_SCHEMAS["Pod"]) == []) is ("not the specification's form" not in case)
    host, fake, name = _host_with(w, monkeypatch, pods=[pod])
    record = host.record_of(pod)
    assert (record["publicIp"], (record["portMappings"] or {}).get("22")) == want
    assert record["portMappings"] == ({"22": want[1]} if want[1] else None)
    _pod_record(w, host)
    if want == (None, None):
        with pytest.raises(SystemExit, match=r"no SSH address yet \(the pod may still be starting\)"):
            host.connection(name)
        with pytest.raises(SystemExit, match="no SSH address yet"):
            host.ssh_base(name)
    else:
        assert host.connection(name) == want
        base = host.ssh_base(name)
        assert base[-1] == f"root@{want[0]}" and base[base.index("-p") + 1] == str(want[1])
        assert base[base.index("ConnectTimeout=15") - 1] == "-o"             # what ends ssh to a stopped pod's old address
    assert fake.calls[0] == ("GET", "/pods/pod-synthetic", None) and set(fake.kinds) == {"read"}
    latest = json.loads((w.root / "hosts" / name / "pod-latest.json").read_text())
    assert set(latest) == set(RECORD_KEYS) | {"utc"} and latest["desiredStatus"] == status
    assert files_holding(w.root / "hosts", ENV_CANARY) == []


CREATE_KEYS = {"name", "image", "gpu", "cloud", "disk", "mounts", "ports", "env", "cmd"}
V1_CREATE_KEYS = {"imageName", "gpuTypeIds", "gpuCount", "cloudType", "interruptible", "containerDiskInGb", "volumeInGb",
                  "volumeMountPath", "supportPublicIp", "dockerStartCmd", "dockerEntrypoint"}


def test_r91_the_create_body_is_the_specifications_create_pod_request_with_todays_values(wf, monkeypatch):
    """R-91 point 3: POST /pods with v2's CreatePodRequest (allOf resolved; every required field present, no field
    the schema lacks), built from exactly the values the kit always sent: the name, the image, one
    NVIDIA A100-SXM4-80GB, the secure cloud, the container disk, a persistent volume of volume_gb at /workspace, port
    22/tcp, the env, and the start command as an argument list (v2's cmd; never joined into one string).
    create-intent.json records the request without env."""
    w = wf
    w.init()
    host, fake, name = _host_with(w, monkeypatch)
    seen = {}
    _timer_settings(w, monkeypatch, host, seen)
    sizes = w.plan()["hosts"][name]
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
    assert (method, path) == ("POST", "/pods") and fake.kinds[0] == "list"          # the reconcile's listing first
    assert spec_errors(body, V2_SCHEMAS["CreatePodRequest"]) == []
    assert set(body) == CREATE_KEYS and not set(body) & V1_CREATE_KEYS
    env = {**_settings_env(seen["cap_minutes"]),
           "PUBLIC_KEY": PUBLIC_KEY_TEXT, "CUBLAS_WORKSPACE_CONFIG": ":4096:8", "TOKENIZERS_PARALLELISM": "false"}
    assert all(REQUEST_ENV_CANARY in v for k, v in env.items() if k not in ("CUBLAS_WORKSPACE_CONFIG", "TOKENIZERS_PARALLELISM"))
    assert body == {"name": f"attribution-s78-{w.family}-0-1", "image": "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404",
                    "gpu": {"id": "NVIDIA A100-SXM4-80GB", "count": 1}, "cloud": "SECURE",
                    "disk": sizes["container_disk_gb"],
                    "mounts": {"persistent": {"size": sizes["volume_gb"], "path": "/workspace"}},
                    "ports": ["22/tcp"], "env": env, "cmd": ["bash", "-c", "set -o pipefail; echo 'two words'"]}
    assert (sizes["container_disk_gb"], sizes["volume_gb"]) == (60, 50)
    assert body == host.create_body(body["name"], sizes, env, body["cmd"])
    intent = json.loads((w.root / "hosts" / name / "create-intent.json").read_text())
    assert intent["request_without_env"] == {k: v for k, v in body.items() if k != "env"}
    assert intent["env_names"] == sorted(env) and REQUEST_ENV_CANARY not in json.dumps(intent)
    assert set(intent) == INTENT_KEYS and set(intent["request_without_env"]) == CREATE_KEYS - {"env"}   # RV-7: no other key
    # RX-5 (review fix 12, BW-1): create-intent.json is written BEFORE the create call, with its five keys and no env
    # value, and pod.json is not there yet. So while the create is in flight (and after a reply that never comes) the
    # budget guard of every kit counts this host as a pending intent.
    assert in_flight == {"intent": intent, "others": [], "counted": [f"intent:{w.root.name}/{name}"]}
    # The reader refuses what the API would: a v1 key, a missing name or image, a broken volume, GPU or disk.
    declared = declared_properties(V2_SCHEMAS["CreatePodRequest"])
    assert CREATE_KEYS <= declared and not V1_CREATE_KEYS & declared
    for key in sorted(V1_CREATE_KEYS):
        assert spec_errors({**body, key: False}, V2_SCHEMAS["CreatePodRequest"]) == [f"$: additional property {key!r}"]
    for key in ("name", "image"):
        assert spec_errors({k: v for k, v in body.items() if k != key}, V2_SCHEMAS["CreatePodRequest"]) == \
            [f"$: missing property {key!r}"]
    for change in ({"mounts": {"persistent": {"size": 50}}}, {"mounts": {"persistent": {"size": 5, "path": "/workspace"}}},
                   {"mounts": {"volume": 50}}, {"gpu": {"count": 1}}, {"gpu": {"id": "x", "count": 0}}, {"disk": 60.5},
                   {"gpu": {"id": "x", "gpuCount": 1}}, {"cloud": "ALL"}, {"cmd": "bash -c x"}, {"ports": "22/tcp"},
                   {"env": {"A": 1}}, {"name": ""}):
        assert spec_errors({**body, **change}, V2_SCHEMAS["CreatePodRequest"]) != [], change


@pytest.mark.parametrize("after_stop", V2_STATUSES + ("SOMETHING_NEW", None, "exited", "Exited", " EXITED", "EXITED ",
                                                      "EXITED\n", "STOPPED"))
def test_r91_stop_sends_the_stop_action_and_only_the_status_exited_confirms(wo, monkeypatch, after_stop):
    """R-91 point 4: stop is POST /pods/ID/action {"action": "stop"} (v2's PodActionRequest), then GET /pods/ID until
    the status is EXITED, with the same tries and sleeps as before. PROVISIONING, STARTING, RUNNING, ERROR, TERMINATED,
    a status this kit does not know or no status is never a confirmed stop; nor is EXITED in another case or with
    spaces around it (RV-6). Never a DELETE, never terminate."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic")], after_stop=after_stop)
    assert host.STOP_ACTION == {"action": "stop"} and spec_errors(host.STOP_ACTION, V2_SCHEMAS["PodActionRequest"]) == []
    assert (host.STOP_TRIES, host.CONFIRM_TRIES) == (5, 12)
    _pod_record(w, host)
    result = host.stop(name)
    assert fake.sent("action") == [("POST", "/pods/pod-synthetic/action", {"action": "stop"})]
    assert result["confirmed"] is (after_stop == "EXITED") and result["desiredStatus"] == after_stop
    assert (result["status"], result["attempts"]) == (200, 1)
    reads = fake.sent("read")
    assert set(reads) == {("GET", "/pods/pod-synthetic", None)}
    assert len(reads) == (1 if after_stop == "EXITED" else 12) and fake.slept == ([] if after_stop == "EXITED" else [10] * 12)
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)
    assert json.loads((w.root / "hosts" / name / "stops.jsonl").read_text()) == result
    monkeypatch.setattr(sys, "argv", ["host.py", "stop", name])
    assert host.main() == (0 if after_stop == "EXITED" else 1)


def test_r91_a_refused_stop_action_is_retried_with_the_same_sleeps_and_the_read_still_decides(wo, monkeypatch):
    """The stop action that is not 2xx (409: not valid for the pod's status; 500) is retried STOP_TRIES times with the
    sleeps of before (5, 10, 20, 40, 60 s); the confirmation is the read alone, so a pod that is EXITED already is a
    confirmed stop, and one that stays RUNNING is not."""
    w = wo
    conflict = (409, {"title": "Conflict", "status": 409, "detail": "not valid " + ENV_CANARY})
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic", status="EXITED")],
                                  answers={"action": [conflict] * 5})
    result = host.stop_id("pod-synthetic")
    assert (result["status"], result["attempts"], result["confirmed"]) == (409, 5, True)
    assert fake.slept == [5, 10, 20, 40, 60] and len(fake.sent("action")) == 5 and len(fake.sent("read")) == 1
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic", status="RUNNING")],
                                  answers={"action": [(500, None), None]})
    result = host.stop_id("pod-synthetic")                              # the second try is accepted
    assert (result["status"], result["attempts"], result["confirmed"]) == (200, 2, True) and fake.slept == [5]
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic", status="RUNNING")],
                                  answers={"action": [conflict] * 5, "read": [(500, None)] * 12})
    result = host.stop_id("pod-synthetic")                              # no read answers: nothing is confirmed
    assert (result["confirmed"], result["desiredStatus"]) == (False, None) and len(fake.sent("read")) == 12
    assert ENV_CANARY not in json.dumps(result)


NOT_2XX = (400, 401, 403, 404, 409, 413, 422, 429, 500, 503)


@pytest.mark.parametrize("code", NOT_2XX + (0,))
def test_r91_a_reply_that_is_not_2xx_refuses_the_read_the_listing_and_the_create(wo, monkeypatch, code):
    """R-91 point 1: the same refusal on any reply that is not 2xx (0: no reply at all). The read refuses and writes
    no pod-latest.json; the listing refuses (so reconcile and create do); a create whose reply fails writes the status
    and the error's field names to create-result.json, never a pod.json, and looks for the pod three times."""
    w = wo
    reply = (code, {"title": "t", "status": code, "detail": ENV_CANARY}) if code else None
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic")])
    if not code:
        def no_reply(request, timeout=None):
            raise TimeoutError("timed out " + ENV_CANARY)
        monkeypatch.setattr(host.urllib.request, "urlopen", no_reply)
    _pod_record(w, host)
    fake.answers["read"] = [reply] if code else []
    with pytest.raises(SystemExit, match=rf"pod read failed \({code}\)"):
        host.get(name)
    assert not (w.root / "hosts" / name / "pod-latest.json").exists()
    fake.answers["list"] = [reply] if code else []
    with pytest.raises(SystemExit, match=rf"cannot list pods \({code}\)"):
        host.named_pods(name)
    (w.root / "hosts" / name / "pod.json").unlink()
    fake.answers["list"] = [reply] if code else []
    with pytest.raises(SystemExit, match=rf"cannot list pods \({code}\)"):
        host.reconcile(name)
    if not code:
        return
    _timer_settings(w, monkeypatch, host, {})
    fake.pods.clear()
    fake.answers["create"] = [reply]
    with pytest.raises(SystemExit, match=rf"pod creation failed \({code}\); see create-result.json"):
        host.create(name)
    result = json.loads((w.root / "hosts" / name / "create-result.json").read_text())
    assert result["status"] == code and result["pod"] == {"error": {"fields": ["title", "status", "detail"]}}
    assert not (w.root / "hosts" / name / "pod.json").exists() and fake.slept == [20, 20, 20]
    assert len(fake.sent("list")) == 4 + 2                         # the two refused above, reconcile's, then three looks
    assert files_holding(w.root / "hosts", ENV_CANARY) == []


def test_r91_a_read_that_is_not_a_pod_object_refuses(wo, monkeypatch):
    w = wo
    host, fake, name = _host_with(w, monkeypatch)
    _pod_record(w, host)
    for body in (None, [v2_pod()], "text"):
        fake.answers["read"] = [(200, body)]
        with pytest.raises(SystemExit, match=r"pod read failed \(200\)"):
            host.get(name)
    for code in (201, 202, 203, 206):                       # RV-5: a pod object under a status that is not 200
        fake.answers["read"] = [(code, v2_pod("pod-synthetic", status="EXITED"))]
        with pytest.raises(SystemExit, match=rf"pod read failed \({code}\)"):
            host.get(name)
    assert not (w.root / "hosts" / name / "pod-latest.json").exists()


def _five_pods(host, name: str) -> list:
    """Five pods over three pages of two; the pod with this host's name is on the LAST page."""
    return [v2_pod("pod-a", "attribution-s78-other-1", "RUNNING"), v2_pod("pod-b", "someone-elses", "EXITED"),
            v2_pod("pod-c", "attribution-s1-x", "STARTING"), v2_pod("pod-d", "attribution-s78-other-2", "PROVISIONING"),
            v2_pod("pod-e", host.name_of(name), "RUNNING")]


def test_r91_the_listing_follows_the_pagination_to_the_last_page(wo, monkeypatch):
    """R-91 point 5: GET /pods is followed over pagination.nextCursor until hasNextPage is false: three pages here,
    the cursor passed back as it was given (URL-quoted), includeClusterPods=true on every page. The orphan check
    finds a pod of this host's name on the last page and stops it; every record is the kit's (no env)."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    pod_name = host.name_of(name)
    fake = FakeRunpod(_five_pods(host, name), page_size=2).install(monkeypatch, host)
    records = host.list_pods()
    assert [r["id"] for r in records] == ["pod-a", "pod-b", "pod-c", "pod-d", "pod-e"]
    assert all(tuple(r) == RECORD_KEYS for r in records) and ENV_CANARY not in json.dumps(records)
    assert [r["desiredStatus"] for r in records] == ["RUNNING", "EXITED", "STARTING", "PROVISIONING", "RUNNING"]
    assert [path for _, path, _ in fake.calls] == ["/pods?includeClusterPods=true&limit=100",
                                                   "/pods?includeClusterPods=true&limit=100&cursor=cur%2F2%2B%3D",
                                                   "/pods?includeClusterPods=true&limit=100&cursor=cur%2F4%2B%3D"]
    assert host.pods_listing() == (200, records)
    assert [r["id"] for r in host.named_pods(name)] == ["pod-e"]
    with pytest.raises(SystemExit, match=r"existed without pod\.json: it was stopped: stop confirmed for 1 of 1 "
                                         r"\(orphans\.jsonl\)$"):
        host.reconcile(name)                                   # an untracked pod of this name, on page three
    assert fake.sent("action") == [("POST", "/pods/pod-e/action", {"action": "stop"})]
    orphan = json.loads((w.root / "hosts" / name / "orphans.jsonl").read_text())
    assert (orphan["id"], orphan["name"], orphan["stop"]["confirmed"], orphan["stop"]["desiredStatus"]) == \
        ("pod-e", pod_name, True, "EXITED")
    assert (w.root / "hosts" / name / "attempt.txt").read_text() == "-r2\n"
    assert files_holding(w.root / "hosts", ENV_CANARY) == []


LISTING_FAULTS = {
    "the second page fails": {"list": [None, (500, None)]},
    "the second page has no pagination block": {"list": [None, (200, {"pods": [v2_pod("pod-x")]})]},
    "hasNextPage is not a boolean": {"list": [(200, {"pods": [], "pagination": {"nextCursor": None, "hasNextPage": None}})]},
    "a next page without a cursor": {"list": [(200, {"pods": [v2_pod("pod-x")],
                                                     "pagination": {"nextCursor": None, "hasNextPage": True}})]},
    "a next page with an empty cursor": {"list": [(200, {"pods": [], "pagination": {"nextCursor": "", "hasNextPage": True}})]},
    "the same cursor again": {"list": [None, (200, {"pods": [], "pagination": {"nextCursor": "cur/2+=", "hasNextPage": True}})]},
    "an item that is not an object": {"list": [None, (200, {"pods": [v2_pod("pod-x"), "pod-y"],
                                                            "pagination": {"nextCursor": None, "hasNextPage": False}})]},
    "pods is not a list": {"list": [(200, {"pods": {"pod-x": v2_pod("pod-x")},
                                           "pagination": {"nextCursor": None, "hasNextPage": False}})]},
    # R-93 (VT-1): a 200 page WITH a pagination block and without a list of pods is not a page without pods
    "no pods key": {"list": [(200, {"pagination": {"nextCursor": None, "hasNextPage": False}})]},
    "pods is null": {"list": [(200, {"pods": None, "pagination": {"nextCursor": None, "hasNextPage": False}})]},
    "pods is an empty text": {"list": [(200, {"pods": "", "pagination": {"nextCursor": None, "hasNextPage": False}})]},
    "pods under another key": {"list": [(200, {"items": [], "data": [], "pagination": {"nextCursor": None, "hasNextPage": False}})]},
    "the second page has no pods key": {"list": [None, (200, {"pagination": {"nextCursor": None, "hasNextPage": False}})]},
    "the second page's pods is null": {"list": [None, (200, {"pods": None, "pagination": {"nextCursor": None, "hasNextPage": False}})]},
    "a bare list (REST v1's form)": {"list": [(200, [v2_pod("pod-x")])]},
    "no body": {"list": [(200, None)]},
    "a whole listing under a status that is not 200": {"list": [(206, {"pods": [v2_pod("pod-x")],
                                                                       "pagination": {"nextCursor": None, "hasNextPage": False}})]},
}
LISTING_FAULT_STATUS = {"the second page fails": 500, "a whole listing under a status that is not 200": 206}


@pytest.mark.parametrize("fault", sorted(LISTING_FAULTS))
def test_r91_a_listing_that_is_not_complete_refuses_and_never_gives_a_shorter_list(wo, monkeypatch, fault):
    """R-91 point 5: the orphan check and the budget must see EVERY pod. A page that fails, has no pagination block,
    names a next page without a new cursor, holds an item that is not an object, has no list of pods (no ``pods`` key,
    null, another empty value: R-93, VT-1) or comes under a status that is not 200 is a refusal (list_pods, the
    orphan check and the budget guard), never the pods read so far and never an account without pods."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    fake = FakeRunpod(_five_pods(host, name), page_size=2, answers=LISTING_FAULTS[fault]).install(monkeypatch, host)
    status, records = host.pods_listing()
    assert records is None and status == LISTING_FAULT_STATUS.get(fault, 200)
    for call in (host.list_pods, lambda: host.named_pods(name), lambda: host.reconcile(name)):
        fake.answers = {k: list(v) for k, v in LISTING_FAULTS[fault].items()}
        with pytest.raises(SystemExit, match=rf"cannot list pods \({status}\)"):
            call()
    budget = importlib.import_module("budget")
    monkeypatch.setattr(budget, "call", lambda *a, **k: {"data": {"myself": {"clientBalance": 1000.0, "currentSpendPerHr": 0.0}}})
    fake.answers = {k: list(v) for k, v in LISTING_FAULTS[fault].items()}
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])
    with pytest.raises(SystemExit, match=rf"cannot list pods \({status}\)") as refused:
        budget.main()
    assert refused.value.code not in (0, None, 3)                # not "allowed", not the guard's own refusal code
    assert not (w.root / "budget-checks.jsonl").exists() and fake.sent("action") == []


def test_r91_a_listing_without_an_end_refuses_at_the_page_limit(wo, monkeypatch):
    w = wo
    host = importlib.import_module("host")
    fake = FakeRunpod().install(monkeypatch, host)
    pages = iter(range(10 ** 6))
    fake.answer = lambda method, path, body: (200, {"pods": [v2_pod(f"pod-{next(pages)}")],
                                                    "pagination": {"nextCursor": f"c{next(pages)}", "hasNextPage": True}})
    assert host.LIST_PAGES_MAX == 50 and host.pods_listing() == (200, None) and len(fake.calls) == 50
    with pytest.raises(SystemExit, match=r"cannot list pods \(200\)"):
        host.list_pods()


def _budget_world(w, monkeypatch, pods, page_size: int = 1000, balance: float = 100.0):
    """budget.py with the balance on a fake GraphQL reply (its only own call) and the pods on the fake REST v2."""
    host = importlib.import_module("host")
    budget = importlib.import_module("budget")
    fake = FakeRunpod(pods, page_size=page_size).install(monkeypatch, host)
    asked = []

    def graphql(method, url, payload=None):
        asked.append((method, url, payload))
        return {"data": {"myself": {"clientBalance": balance, "currentSpendPerHr": 0.0}}}
    monkeypatch.setattr(budget, "call", graphql)
    return host, budget, fake, asked


@pytest.mark.parametrize("status, counted", [("PROVISIONING", True), ("STARTING", True), ("RUNNING", True),
                                             ("ERROR", True), ("SOMETHING_NEW", True), (None, True), (ABSENT, True),
                                             (7, True), ("exited", True), ("Exited", True), (" EXITED", True),
                                             ("EXITED ", True), ("EXITED\n", True), ("terminated", True),
                                             ("EXITED", False), ("TERMINATED", False)])
def test_r91_the_budget_counts_every_pod_whose_status_is_not_exited_or_terminated(wo, monkeypatch, capsys, status,
                                                                                  counted):
    """R-91 point 6 (money safety): a pod counts as running, at its full remaining cap (CAP_FALLBACK_H without one),
    unless its status is EXITED or TERMINATED, the two statuses the v2 specification defines as stopped and deleted.
    A pod that is provisioning or starting, in ERROR, of a status this kit does not know, or without a status is in
    the committed spend, and a new pod is refused (exit 3) when that leaves less than the reserve. The balance is
    the GraphQL call's; the price is v2's cost."""
    w = wo
    capped = v2_pod("pod-capped", "with-a-cap", status, cost=2.0)
    # R-93 (VT-10): the stopped pod is listed FIRST and a deleted pod lies between the two counted pods, so a count
    # that ends at the first stopped pod leaves both out (the account's listing holds a stopped pod today).
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-old", "stopped-long-ago", "EXITED", cost=9.0),
                                                               capped, v2_pod("pod-gone", "deleted", "TERMINATED", cost=9.0),
                                                               v2_pod("pod-free", "without-a-cap", status, cost=3.0)])
    assert budget.NOT_RUNNING == ("EXITED", "TERMINATED") and set(budget.NOT_RUNNING) < set(V2_STATUSES)
    assert budget.counts_as_running(None if status is ABSENT else status) is counted
    cap = (budget.dt.datetime.now(budget.dt.timezone.utc) + budget.dt.timedelta(hours=3)).isoformat(timespec="seconds")
    _pod_record(w, host, "pod-capped", cap_stop_utc=cap)
    proj = budget.projection()
    assert asked == [("POST", "https://api.runpod.io/graphql", {"query": "query { myself { clientBalance currentSpendPerHr } }"})]
    assert [path for _, path, _ in fake.calls] == ["/pods?includeClusterPods=true&limit=100"]
    if counted:
        assert [r["name"] for r in proj["running"]] == ["with-a-cap", "without-a-cap"]
        (a, b) = proj["running"]
        assert a["costPerHr"] == 2.0 and 2.9 < a["hours_left_upper"] <= 3.0 and 5.8 < a["committed_usd"] <= 6.0
        assert (b["costPerHr"], b["hours_left_upper"], b["committed_usd"]) == (3.0, 15.0, 45.0)
        assert proj["committed_upper_usd"] == round(a["committed_usd"] + 45.0, 2)
        assert all(set(r) == {"name", "costPerHr", "hours_left_upper", "committed_usd"} for r in proj["running"])
    else:
        assert proj["running"] == [] and proj["committed_upper_usd"] == 0.0
    assert proj["balance"] == 100.0 and proj["reserve_usd"] == 6.0 and ENV_CANARY not in json.dumps(proj)
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "30", "1.85"])    # $55.50: fits $100 only with no pod counted
    assert budget.main() == (3 if counted else 0)
    out = capsys.readouterr().out
    assert json.loads(out)["allowed"] is (not counted) and ENV_CANARY not in out
    assert ENV_CANARY not in (w.root / "budget-checks.jsonl").read_text()


def test_r91_the_budget_sees_the_pods_of_every_page(wo, monkeypatch):
    """R-91 points 5 and 6: two pages; the starting pod on the second page is in the committed spend."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-1", "first-page", "RUNNING", cost=1.0),
                                                               v2_pod("pod-2", "second-page", "PROVISIONING", cost=2.0)],
                                              page_size=1)
    proj = budget.projection()
    assert [(r["name"], r["committed_usd"]) for r in proj["running"]] == [("first-page", 15.0), ("second-page", 30.0)]
    assert proj["committed_upper_usd"] == 45.0 and proj["free_after_commitments_usd"] == 55.0
    assert [path for _, path, _ in fake.calls] == ["/pods?includeClusterPods=true&limit=100",
                                                   "/pods?includeClusterPods=true&limit=100&cursor=cur%2F1%2B%3D"]
    assert budget.list_pods() == host.list_pods()


@pytest.mark.parametrize("balance, code", [(37.85, 0), (37.84, 3)])
def test_r91_budget_py_run_as_a_script_reads_the_balance_over_graphql_and_the_pods_over_rest_v2(wo, monkeypatch, capsys,
                                                                                               balance, code):
    """budget.py as launch.py and host.py extend-cap run it (a script: ``__main__``, which imports host.py, which
    imports budget.py as a module): its own call() asks GraphQL for the balance and nothing else, host.py lists the
    pods over REST v2 (two pages), and the starting pod's 15 h x $2.00 is committed: $37.85 leaves exactly the $6
    reserve after a new $1.85 pod (exit 0), $37.84 does not (exit 3)."""
    w = wo
    host = importlib.import_module("host")
    fake = FakeRunpod([v2_pod("pod-1", "starting-pod", "STARTING", cost=2.0),
                       v2_pod("pod-2", "stopped-pod", "EXITED", cost=9.0)], page_size=1).install(monkeypatch, host)
    asked = []

    def graphql(request, timeout=None):
        asked.append((request.get_method(), request.full_url, json.loads(request.data), timeout))
        assert request.get_header("Authorization") == "Bearer " + OPERATOR_KEY
        return FakeResponse(200, json.dumps({"data": {"myself": {"clientBalance": balance, "currentSpendPerHr": 2.0}}}).encode())
    monkeypatch.setattr(urllib.request, "urlopen", graphql)
    monkeypatch.setattr(sys, "argv", [str(w.root / "budget.py"), "check", "1", "1.85"])
    with pytest.raises(SystemExit) as done:
        runpy.run_path(str(w.root / "budget.py"), run_name="__main__")
    assert done.value.code == code
    assert asked == [("POST", "https://api.runpod.io/graphql",
                      {"query": "query { myself { clientBalance currentSpendPerHr } }"}, 60)]
    assert [path for _, path, _ in fake.calls] == ["/pods?includeClusterPods=true&limit=100",
                                                   "/pods?includeClusterPods=true&limit=100&cursor=cur%2F1%2B%3D"]
    out = capsys.readouterr().out
    assert json.loads(out) == {"balance": balance, "committed_upper_usd": 30.0, "new_pod_upper_usd": 1.85,
                               "reserve_usd": 6.0, "allowed": code == 0}
    logged = json.loads((w.root / "budget-checks.jsonl").read_text())
    assert logged["running"] == [{"name": "starting-pod", "costPerHr": 2.0, "hours_left_upper": 15.0, "committed_usd": 30.0}]
    assert ENV_CANARY not in out + json.dumps(logged) and OPERATOR_KEY not in out + json.dumps(logged)


def test_r91_account_lists_the_pods_the_same_way_and_prints_the_same_summary_fields(wo, monkeypatch, capsys):
    """R-91 point 6: account.py reads the balance over GraphQL (its only own call) and the pods through
    host.pods_listing() (every page, the kit's records). account-latest.json and the printed summary keep their
    fields; "running" follows the budget guard's rule, so a pod that is starting is shown and a stopped one is not."""
    w = wo
    host = importlib.import_module("host")
    fake = FakeRunpod([v2_pod("pod-1", "running-pod", "RUNNING", cost=1.79), v2_pod("pod-2", "starting-pod", "STARTING", cost=2.5),
                       v2_pod("pod-3", "stopped-pod", "EXITED", cost=1.79, mounts={"persistent": {"size": 70, "path": "/workspace"}})],
                      page_size=2).install(monkeypatch, host)
    asked = []

    def graphql(request, timeout=None):
        asked.append((request.get_method(), request.full_url, json.loads(request.data)))
        assert request.get_header("Authorization") == "Bearer " + OPERATOR_KEY
        return FakeResponse(200, json.dumps({"data": {"myself": {"clientBalance": 12.5, "currentSpendPerHr": 1.79,
                                                                  "spendLimit": 55}}}).encode())
    monkeypatch.setattr(urllib.request, "urlopen", graphql)
    sys.modules.pop("account", None)
    try:
        importlib.import_module("account")
    finally:
        sys.modules.pop("account", None)
    assert asked == [("POST", "https://api.runpod.io/graphql",       # R-93 (VR-9): the query's three field names
                      {"query": "query { myself { clientBalance currentSpendPerHr spendLimit } }"})]
    assert [path for _, path, _ in fake.calls] == ["/pods?includeClusterPods=true&limit=100",
                                                   "/pods?includeClusterPods=true&limit=100&cursor=cur%2F2%2B%3D"]
    saved_text = (w.root / "account-latest.json").read_text()
    saved = json.loads(saved_text)
    assert set(saved) == {"utc", "graphql_status", "myself", "pods_status", "pods"}
    assert (saved["graphql_status"], saved["pods_status"]) == (200, 200)
    assert saved["myself"] == {"clientBalance": 12.5, "currentSpendPerHr": 1.79, "spendLimit": 55}
    assert saved["pods"] == [{"name": "running-pod", "status": "RUNNING", "costPerHr": 1.79, "volumeInGb": 50},
                             {"name": "starting-pod", "status": "STARTING", "costPerHr": 2.5, "volumeInGb": 50},
                             {"name": "stopped-pod", "status": "EXITED", "costPerHr": 1.79, "volumeInGb": 70}]
    out = capsys.readouterr().out
    assert json.loads(out) == {"myself": saved["myself"], "pods": 3, "running": [["running-pod", 1.79], ["starting-pod", 2.5]]}
    assert ENV_CANARY not in saved_text + out and OPERATOR_KEY not in saved_text + out
    fake.answers["list"] = [(403, {"title": "Forbidden", "status": 403, "detail": ENV_CANARY})]   # a listing that fails
    with pytest.raises(SystemExit, match=r"cannot list pods \(403\): the account's pods are NOT known"):
        try:
            importlib.import_module("account")
        finally:
            sys.modules.pop("account", None)
    saved = json.loads((w.root / "account-latest.json").read_text())
    out = capsys.readouterr().out                            # RV-2: not known, never "no pods"
    assert (saved["pods_status"], saved["pods"]) == (403, None) and ENV_CANARY not in out
    assert json.loads(out) == {"myself": saved["myself"], "pods": None, "running": None}


def test_r91_nothing_of_a_pods_env_reaches_a_saved_file_or_a_printout(wo, monkeypatch, capsys):
    """R-91 points 1 and 2: through create, get, the SSH address, stop, the orphan path, a create whose reply is a
    queued pod (202) and one whose error text repeats the env, no file under the kit and no printed line holds a
    value of a pod's env, args or cmd (the reply's canary) or of the env a create sent (the request's canary), nor
    the operator key. Each command is run through host.main(), as the kit's other tools run it."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch)
    _timer_settings(w, monkeypatch, host, {})
    folder = w.root / "hosts" / name

    def run(*args) -> int:
        monkeypatch.setattr(sys, "argv", ["host.py", *args])
        return host.main()
    assert run("create", name) == 0
    fake.pods[0].update(v2_pod("pod-synthetic", host.name_of(name), "RUNNING"))      # the pod came up
    assert run("get", name) == 0 and host.connection(name) == (SSH_IP, SSH_PORT)
    assert run("stop", name) == 0
    for record in ("pod.json", "pod-latest.json", "create-result.json", "create-intent.json", "stops.jsonl"):
        assert (folder / record).exists(), record
    created = json.loads((folder / "create-result.json").read_text())
    assert created["status"] == 201 and tuple(sorted(created["pod"])) == tuple(sorted(RECORD_KEYS))
    assert created["pod"]["desiredStatus"] == "PROVISIONING" and created["pod"]["costPerHr"] == 1.79
    pod = json.loads((folder / "pod.json").read_text())
    assert set(pod) == set(RECORD_KEYS) | {"host", "created_utc", "cap_stop_utc"}
    assert set(json.loads((folder / "create-intent.json").read_text())) == INTENT_KEYS          # RV-7: its five keys only
    sent_env = fake.sent("create")[0][2]["env"]              # every value the request's env held, whichever variable
    assert sent_env["PUBLIC_KEY"] == PUBLIC_KEY_TEXT and len(sent_env) == 6
    for variable, value in sent_env.items():
        if variable != "TOKENIZERS_PARALLELISM":            # its value is the word false (a JSON literal too)
            assert files_holding(folder, value) in ([], ["timer-settings.json"]), variable
    # The same host again, without its pod record: the create reply is 202 with a queued pod's body (a reply that is
    # not a created pod: never saved); the pod then shows in the listing, so it is an orphan: stopped and recorded.
    for path in (folder / "pod.json", folder / "create-intent.json", folder / "create-result.json"):
        path.unlink()
    queued = {"id": "queued-1", "status": "QUEUED", "env": {"A": ENV_CANARY}, "error": ENV_CANARY}
    fake.pods[:] = [v2_pod("pod-late", host.name_of(name), "STARTING")]
    fake.answers["create"] = [(202, queued)]
    fake.answers["list"] = [(200, {"pods": [], "pagination": {"nextCursor": None, "hasNextPage": False}})]   # reconcile's
    with pytest.raises(SystemExit, match="the create reply failed but the pod exists: it was stopped"):
        run("create", name)
    result = json.loads((folder / "create-result.json").read_text())
    assert result == {"utc": result["utc"], "status": 202, "pod": {"error": "not a created pod"}}
    assert not (folder / "pod.json").exists() and fake.sent("action")[-1] == ("POST", "/pods/pod-late/action", {"action": "stop"})
    # A create whose error text repeats the request's env.
    fake.pods.clear()
    fake.answers["create"] = [(422, {"title": "Unprocessable Entity", "status": 422, "detail": REQUEST_ENV_CANARY,
                                     "errors": ["$.env.POD_TIMER_B64_00: " + REQUEST_ENV_CANARY + ENV_CANARY]})]
    with pytest.raises(SystemExit, match=r"pod creation failed \(422\)"):
        run("create", name)
    assert json.loads((folder / "create-result.json").read_text())["pod"] == \
        {"error": {"fields": ["title", "status", "detail", "errors"]}}
    printed = capsys.readouterr()
    for canary in (ENV_CANARY, REQUEST_ENV_CANARY, OPERATOR_KEY):
        held = files_holding(w.root, canary)       # timer-settings*.json is the stop timer tool's own output and
        sources = [f for f in held if Path(f).name.startswith("timer-settings") or f == "ssh/key.pub"]   # ssh/key.pub the
        assert held == sources, canary             # kit's own key file: the env's two sources, not a reply or a record
        assert held == [] or canary == REQUEST_ENV_CANARY
        assert canary not in printed.out + printed.err
    assert secret_scan_clean(w.root / "hosts")


def secret_scan_clean(root: Path) -> bool:
    scan = importlib.import_module("secret_scan")
    return scan.scan_paths([p for p in root.rglob("*") if p.is_file()]) == []


# ===== 4c. R-91 fix round 1 (the verifier's findings RV-1 to RV-9, 27 Nov 2026) ========================================
NO_PRICE = {"no cost": ABSENT, "null": None, "zero": 0, "zero as a float": 0.0, "negative": -5, "a little below zero": -0.01,
            "text": "2.0", "true": True, "false": False, "a list": [2.0], "an object": {"usd": 2.0}, "NaN": float("nan"),
            "infinite": float("inf"), "minus infinite": float("-inf"), "too large for a float": 10 ** 400}
A_PRICE = {"a cent": 0.01, "an integer": 2, "the planning price": 1.85, "the limit": 10.0,
           "above the limit (not a pod of a kit)": 25.0}


@pytest.mark.parametrize("case", sorted(NO_PRICE) + sorted(A_PRICE))
def test_r91_f1_a_counted_pod_without_a_price_counts_at_the_ten_dollar_limit_never_at_zero(wo, monkeypatch, capsys, case):
    """RV-1 (money safety): a pod that is counted (here PROVISIONING, without a recorded cap: 15 h) adds its hours at
    its price when v2's cost is a finite number above 0, and at MAX_PRICE ($10/h, the create-time limit) when it is
    not: no cost, null, 0, a negative number, text, a boolean, a list, an object, NaN, an infinite or too large
    number. Never $0, and a negative price never lowers the committed spend. The guard allows the last whole hour of
    a new $1.85 pod that leaves the $6 reserve and refuses (exit 3) the next one."""
    w = wo
    cost = {**NO_PRICE, **A_PRICE}[case]
    price = A_PRICE.get(case, 10.0)
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-new", "starting-pod", "PROVISIONING", cost=cost),
                                                               v2_pod("pod-old", "stopped-pod", "EXITED", cost=cost)],
                                              balance=1000.0)
    assert budget.MAX_PRICE == host.MAX_PRICE == 10.0 and budget.CAP_FALLBACK_H == 15.0
    counted = budget.counted_price(None if cost is ABSENT else cost)
    assert counted == price and type(counted) in (int, float) and counted > 0
    committed = round(15.0 * price, 2)
    proj = budget.projection()
    assert proj["running"] == [{"name": "starting-pod", "costPerHr": price, "hours_left_upper": 15.0,
                                "committed_usd": committed}]
    assert proj["committed_upper_usd"] == committed and proj["free_after_commitments_usd"] == round(1000.0 - committed, 2)
    if case in NO_PRICE:
        assert committed == 150.0                            # 15 h x $10: in the list, so in the money
    hours = int((1000.0 - committed - 6.0) / 1.85)           # the last whole hour of a new pod that keeps the reserve
    for asked_hours, code in ((hours, 0), (hours + 1, 3)):
        monkeypatch.setattr(sys, "argv", ["budget.py", "check", str(asked_hours), "1.85"])
        assert budget.main() == code, asked_hours
        assert json.loads(capsys.readouterr().out)["committed_upper_usd"] == committed
    logged = [json.loads(line) for line in (w.root / "budget-checks.jsonl").read_text().splitlines()]
    assert [entry["allowed"] for entry in logged] == [True, False]
    assert all(entry["running"][0]["costPerHr"] == price for entry in logged)


def test_r91_f1_a_pod_with_only_the_v1_status_key_has_no_status_so_it_is_counted_and_confirms_no_stop(wo, monkeypatch):
    """RV-3: the status is v2's ``status`` and never v1's ``desiredStatus``. A pod object without status and with
    desiredStatus EXITED has no status in the kit's record: the budget counts it (15 h), and reading it never
    confirms a stop."""
    w = wo
    v1_form = v2_pod("pod-synthetic", "v1-form", ABSENT, cost=2.0, desiredStatus="EXITED")
    assert "status" not in v1_form and v1_form["desiredStatus"] == "EXITED"
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v1_form])
    assert host.record_of(v1_form)["desiredStatus"] is None
    assert host.list_pods()[0]["desiredStatus"] is None
    assert budget.projection()["running"] == [{"name": "v1-form", "costPerHr": 2.0, "hours_left_upper": 15.0,
                                               "committed_usd": 30.0}]
    fake.answers = {"action": [(200, v1_form)], "read": [(200, v1_form)] * 12}
    result = host.stop_id("pod-synthetic")
    assert (result["confirmed"], result["desiredStatus"], result["status"]) == (False, None, 200)
    assert len(fake.sent("read")) == 12 and fake.slept == [10] * 12


@pytest.mark.parametrize("pod_id", [ABSENT, None, ""])
def test_r91_f1_a_created_reply_without_an_id_is_not_a_created_pod(wo, monkeypatch, pod_id):
    """RV-4: a 201 reply whose object has no id is not a created pod: no pod.json (a pod.json with id null would make
    reconcile refuse, so the orphan check could never run for a pod that may exist), the three looks at the listing,
    then "pod creation failed (201)". When the pod shows in the listing later, the next create stops it as an orphan."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch)
    _timer_settings(w, monkeypatch, host, {})
    folder = w.root / "hosts" / name
    fake.answers["create"] = [(201, v2_pod(pod_id, host.name_of(name), "PROVISIONING"))]
    with pytest.raises(SystemExit, match=r"pod creation failed \(201\); see create-result\.json"):
        host.create(name)
    assert not (folder / "pod.json").exists() and not (folder / "price-guard-stop.json").exists()
    assert fake.slept == [20, 20, 20] and len(fake.sent("list")) == 1 + 3 and fake.sent("action") == []
    result = json.loads((folder / "create-result.json").read_text())
    assert result["status"] == 201 and not result["pod"]["id"] and set(result["pod"]) == set(RECORD_KEYS)
    fake.pods[:] = [v2_pod("pod-late", host.name_of(name), "STARTING")]        # the pod exists after all
    with pytest.raises(SystemExit, match=r"existed without pod\.json: it was stopped: stop confirmed for 1 of 1 "
                                         r"\(orphans\.jsonl\)$"):
        host.create(name)                                                    # the orphan check is not blocked
    assert fake.sent("action") == [("POST", "/pods/pod-late/action", {"action": "stop"})]
    assert len(fake.sent("create")) == 1 and files_holding(w.root / "hosts", ENV_CANARY) == []


@pytest.mark.parametrize("code", [201, 202, 203, 206])
def test_r91_f1_a_pod_read_under_a_status_that_is_not_200_confirms_no_stop(wo, monkeypatch, code):
    """RV-5: the stop confirmation reads a pod only from a 200 reply. An EXITED pod object under 201, 202, 203 or
    206 is not a read: nothing is confirmed after the 12 tries, and ``host.py stop`` exits 1."""
    w = wo
    exited = v2_pod("pod-synthetic", status="EXITED")
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic")], answers={"read": [(code, exited)] * 12})
    _pod_record(w, host)
    result = host.stop(name)
    assert (result["confirmed"], result["desiredStatus"], result["status"]) == (False, None, 200)
    assert len(fake.sent("read")) == 12 and fake.slept == [10] * 12
    fake.answers["read"] = [(code, exited)] * 12
    monkeypatch.setattr(sys, "argv", ["host.py", "stop", name])
    assert host.main() == 1


def test_r91_f1_a_failed_read_after_a_good_one_keeps_the_status_that_was_read(wo, monkeypatch):
    """RV-5: a read that fails is not a status. RUNNING is read once, then eleven reads fail (500, 404, no reply):
    the result still says RUNNING (the last status that was read), not confirmed."""
    w = wo
    failed = [(500, None), (404, {"title": "Not Found", "status": 404, "detail": ENV_CANARY}), (503, [ENV_CANARY])]
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic")], after_stop="RUNNING",
                                  answers={"read": [None] + (failed * 4)[:11]})
    result = host.stop_id("pod-synthetic")
    assert (result["confirmed"], result["desiredStatus"]) == (False, "RUNNING") and len(fake.sent("read")) == 12
    assert ENV_CANARY not in json.dumps(result)


@pytest.mark.parametrize("pod_id", [ABSENT, None, ""])
def test_r91_f1_the_budget_counts_a_listed_pod_without_an_id_at_the_fallback_cap(wo, monkeypatch, pod_id):
    """RV-6: a pod of the listing without an id (no kit record can give its cap) is still a pod of the account: it is
    counted, for CAP_FALLBACK_H hours."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod(pod_id, "no-id", "STARTING", cost=3.0)])
    cap = (budget.dt.datetime.now(budget.dt.timezone.utc) + budget.dt.timedelta(hours=1)).isoformat(timespec="seconds")
    _pod_record(w, host, "pod-of-this-host", cap_stop_utc=cap)                # another pod's cap is not this pod's
    proj = budget.projection()
    assert proj["running"] == [{"name": "no-id", "costPerHr": 3.0, "hours_left_upper": 15.0, "committed_usd": 45.0}]
    assert proj["committed_upper_usd"] == 45.0


def _run_account(w, monkeypatch) -> tuple:
    """account.py as it runs (a script: its work is at module level), with the balance on a fake GraphQL reply:
    (its exit text, or "no exit"; account-latest.json). The reply's three values are made up (fix round 6, VY-1:
    none is a figure of the account; R-94)."""
    def graphql(request, timeout=None):
        assert request.full_url == "https://api.runpod.io/graphql"
        return FakeResponse(200, json.dumps({"data": {"myself": {"clientBalance": 12.5, "currentSpendPerHr": 1.79,
                                                                  "spendLimit": 55}}}).encode())
    monkeypatch.setattr(urllib.request, "urlopen", graphql)
    sys.modules.pop("account", None)
    try:
        importlib.import_module("account")
        done = "no exit"
    except SystemExit as exc:
        done = exc.code
    finally:
        sys.modules.pop("account", None)
    return done, json.loads((w.root / "account-latest.json").read_text())


ACCOUNT_FAULT_STATUS = {**LISTING_FAULT_STATUS, "no reply": 0}      # every other fault comes under status 200


@pytest.mark.parametrize("fault", sorted(LISTING_FAULTS) + ["more than 50 pages", "no reply"])
def test_r91_f1_account_never_shows_a_listing_that_is_not_complete_as_an_account_without_pods(wo, monkeypatch, capsys,
                                                                                                fault):
    """RV-2: with running pods behind it, a listing that failed or is not complete (no pagination block, a next page
    without a cursor, a bare list, more than LIST_PAGES_MAX pages, ...) is NOT "no pods": account-latest.json holds
    "pods": null and a pods_status that is not 200 (the failing code, or "incomplete" for replies under 200), the
    summary prints "pods": null and "running": null, and account.py exits non-zero. The file's keys are unchanged."""
    w = wo
    host = importlib.import_module("host")
    fake = FakeRunpod(_five_pods(host, host_of(w)), page_size=2, answers=LISTING_FAULTS.get(fault)).install(monkeypatch, host)
    if fault == "more than 50 pages":
        pages = iter(range(10 ** 6))
        fake.answer = lambda method, path, body: (200, {"pods": [v2_pod(f"pod-{next(pages)}")],
                                                        "pagination": {"nextCursor": f"c{next(pages)}", "hasNextPage": True}})
    if fault == "no reply":
        def no_reply(request, timeout=None):
            raise TimeoutError("timed out " + ENV_CANARY)
        monkeypatch.setattr(host.urllib.request, "urlopen", no_reply)
    want = ACCOUNT_FAULT_STATUS.get(fault, "incomplete")
    done, saved = _run_account(w, monkeypatch)
    assert isinstance(done, str) and done.startswith(f"cannot list pods ({want}): the account's pods are NOT known")
    assert set(saved) == {"utc", "graphql_status", "myself", "pods_status", "pods"}
    assert (saved["pods_status"], saved["pods"]) == (want, None) and saved["pods_status"] != 200
    assert saved["myself"] == {"clientBalance": 12.5, "currentSpendPerHr": 1.79, "spendLimit": 55}   # the balance is shown
    printed = capsys.readouterr()
    assert json.loads(printed.out) == {"myself": saved["myself"], "pods": None, "running": None}
    assert ENV_CANARY not in printed.out + printed.err + json.dumps(saved) + done


def test_r91_f1_account_shows_no_pods_only_for_a_whole_listing_that_is_empty(wo, monkeypatch, capsys):
    """RV-2, the other side: "pods": [] and "pods": 0 mean the whole listing was read and holds no pod (exit 0)."""
    w = wo
    host = importlib.import_module("host")
    fake = FakeRunpod([]).install(monkeypatch, host)
    done, saved = _run_account(w, monkeypatch)
    assert done == "no exit" and (saved["pods_status"], saved["pods"]) == (200, [])
    assert json.loads(capsys.readouterr().out) == {"myself": saved["myself"], "pods": 0, "running": []}
    assert [path for _, path, _ in fake.calls] == ["/pods?includeClusterPods=true&limit=100"]


class CutResponse:
    """A reply whose body ends before its Content-Length: http.client raises IncompleteRead from read()."""

    def __init__(self, status: int, body: bytes):
        self.status, self.body = status, body

    def read(self, limit=-1):
        raise http.client.IncompleteRead(self.body[:20] + ENV_CANARY.encode(), 100)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class CutBody(io.BytesIO):
    def read(self, *args):
        raise http.client.IncompleteRead(ENV_CANARY.encode(), 100)


def _cut_replies(monkeypatch, host, fake, cut: dict) -> None:
    """The fake still takes each call (a stop is done, a pod is made), but the first ``cut[kind]`` replies of a kind
    of call ("list", "create", "read", "action") come back cut short."""
    whole = fake.urlopen

    def urlopen(request, timeout=None):
        response = whole(request, timeout)
        kind = fake.kinds[-1]
        if cut.get(kind, 0):
            cut[kind] -= 1
            return CutResponse(response.status, response.body)
        return response
    monkeypatch.setattr(host.urllib.request, "urlopen", urlopen)


def _or_raised(call, errors=(http.client.HTTPException,)):
    """call()'s result, or the class name of the error of ``errors`` it let through (http.client's errors when not
    given), so a test fails on an assert and not on an exception that passes through its body."""
    try:
        return call()
    except errors as exc:
        return {"raised": type(exc).__name__}


def test_r91_f1_a_reply_cut_short_is_no_reply_so_the_stops_tries_go_on_and_a_create_looks_for_its_pod(wo, monkeypatch):
    """RV-8: a reply cut short (http.client.IncompleteRead, not an OSError) is "no reply": status 0 and the error's
    class name only. So a stop whose replies are cut is tried again with the same sleeps, confirmed by the read and
    written to stops.jsonl (no traceback); a listing that is cut refuses; a create whose reply is cut looks for its
    pod in the listing and stops it as an orphan; an HTTP error whose body is cut has no field names."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic")])
    _pod_record(w, host)
    folder = w.root / "hosts" / name
    cut = {"read": 1}
    _cut_replies(monkeypatch, host, fake, cut)
    reply = _or_raised(lambda: host.api("GET", "/pods/pod-synthetic"))
    assert reply == (0, {"error": "IncompleteRead"}) and isinstance(reply[1], host.Failure)
    cut.update(action=2, read=2)                                  # the stop: two cut action replies, two cut reads
    result = _or_raised(lambda: host.stop(name))
    assert {k: result.get(k) for k in ("status", "attempts", "desiredStatus", "confirmed")} == \
        {"status": 200, "attempts": 3, "desiredStatus": "EXITED", "confirmed": True}
    assert fake.slept == [5, 10, 10, 10] and len(fake.sent("action")) == 3 and len(fake.sent("read")) == 1 + 3
    assert json.loads((folder / "stops.jsonl").read_text()) == result
    cut.update(list=1)
    with pytest.raises(SystemExit, match=r"cannot list pods \(0\)"):
        _or_raised(host.list_pods)
    assert cut == {"read": 0, "action": 0, "list": 0}
    # A create whose 201 reply is cut: the pod exists (the fake made it), so it is found and stopped.
    for record in ("pod.json", "stops.jsonl"):
        (folder / record).unlink()
    fake.pods.clear()
    fake.slept.clear()
    _timer_settings(w, monkeypatch, host, {})
    cut.update(create=1)
    with pytest.raises(SystemExit, match="the create reply failed but the pod exists: it was stopped"):
        _or_raised(lambda: host.create(name))
    assert json.loads((folder / "create-result.json").read_text())["pod"] == {"error": "IncompleteRead"}
    assert json.loads((folder / "create-result.json").read_text())["status"] == 0 and not (folder / "pod.json").exists()
    orphan = json.loads((folder / "orphans.jsonl").read_text())
    assert (orphan["id"], orphan["why"], orphan["stop"]["confirmed"]) == \
        ("pod-synthetic", "created although the create reply failed (0)", True)
    # An HTTP error whose body is cut: the status code, no field name.
    error = urllib.error.HTTPError(V2_BASE + "/pods/pod-synthetic", 502, "synthetic", None, CutBody())
    assert _or_raised(lambda: host.error_field_names(error)) == []

    def bad_gateway(request, timeout=None):
        raise urllib.error.HTTPError(request.full_url, 502, "synthetic", None, CutBody())
    monkeypatch.setattr(host.urllib.request, "urlopen", bad_gateway)
    assert _or_raised(lambda: host.api("GET", "/pods/pod-synthetic")) == (502, {"error": {"fields": []}})
    assert files_holding(w.root / "hosts", ENV_CANARY) == []


def test_r91_f1_the_listing_asks_for_pages_of_100_with_both_parameters_on_every_page(wo, monkeypatch):
    """RV-9: the listing sends limit=100 (v2: 1-1000, default 1000; a reply over v2's size cap answers 413, which the
    kit could only refuse, and each pod of a kit adds about 12 kB of env to a page). 250 pods on a server whose own
    page is 1000 come in three pages of 100; includeClusterPods and limit are on every page (a cursor is valid only
    with the parameters that issued it). LIST_PAGES_MAX pages hold 5,000 pods."""
    host = importlib.import_module("host")
    fake = FakeRunpod([v2_pod(f"pod-{i}", f"n{i}", "EXITED") for i in range(250)]).install(monkeypatch, host)
    limit = next(p for p in V2_SPEC["operations"]["GET /v2/pods"]["parameters"] if p["name"] == "limit")
    assert limit["in"] == "query" and host.LIST_PAGE_SIZE == 100 and host.LIST_PAGE_SIZE * host.LIST_PAGES_MAX == 5000
    assert [r["id"] for r in host.list_pods()] == [f"pod-{i}" for i in range(250)]
    assert [path for _, path, _ in fake.calls] == ["/pods?includeClusterPods=true&limit=100",
                                                   "/pods?includeClusterPods=true&limit=100&cursor=cur%2F100%2B%3D",
                                                   "/pods?includeClusterPods=true&limit=100&cursor=cur%2F200%2B%3D"]


# ===== 4d. R-91 fix round 2 (the re-verifier's findings RW-1 to RW-4, 27 Nov 2026) =====================================
def _fixed_clock(monkeypatch, budget):
    """budget.py's clock held at one instant, so a recorded cap gives an exact number of hours. Returns the instant."""
    real = budget.dt
    instant = real.datetime(2026, 11, 27, 12, 0, 0, tzinfo=real.timezone.utc)

    class Clock(real.datetime):
        @classmethod
        def now(cls, tz=None):
            return instant.astimezone(tz) if tz else instant.replace(tzinfo=None)
    monkeypatch.setattr(budget, "dt", types.SimpleNamespace(datetime=Clock, timezone=real.timezone,
                                                            timedelta=real.timedelta))
    return instant


def _guard_decides_at(budget, monkeypatch, capsys, balance: float, committed: float, where) -> None:
    """The guard allows the last whole hour of a new $1.85 pod that keeps the $6 reserve and refuses (exit 3) the
    next one: a pod left out, or counted at a lower price or for fewer hours, moves this boundary."""
    hours = int((balance - committed - 6.0) / 1.85)
    for asked_hours, code in ((hours, 0), (hours + 1, 3)):
        monkeypatch.setattr(sys, "argv", ["budget.py", "check", str(asked_hours), "1.85"])
        assert budget.main() == code, (where, asked_hours)
        assert json.loads(capsys.readouterr().out)["committed_upper_usd"] == committed, where


COUNTED_STATUSES = {"PROVISIONING": "PROVISIONING", "STARTING": "STARTING", "RUNNING": "RUNNING", "ERROR": "ERROR",
                    "an unknown name": "SOMETHING_NEW", "null": None, "no status": ABSENT}


@pytest.mark.parametrize("status_case", sorted(COUNTED_STATUSES))
def test_r91_f2_the_price_rule_holds_for_every_counted_status_with_a_recorded_cap_and_without_one(wo, monkeypatch, capsys,
                                                                                                  status_case):
    """RW-1 (money safety): RV-1's rule is not only for a PROVISIONING pod without a recorded cap. For EVERY counted
    status (RUNNING too), a pod with a recorded cap in a kit's pod.json (the kit's own pod: the usual case in block 0;
    here 3 h ahead) and a pod without one (15 h) each add their hours at v2's cost when that is a finite number above
    0, and at MAX_PRICE ($10/h) when it is not: never $0. The EXITED and the TERMINATED pod of the same listing are
    not counted. The clock is held, so the hours and the guard's decision are exact."""
    w = wo
    status = COUNTED_STATUSES[status_case]
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=1000.5)
    instant = _fixed_clock(monkeypatch, budget)
    _pod_record(w, host, "pod-capped", cap_stop_utc=(instant + budget.dt.timedelta(hours=3)).isoformat(timespec="seconds"))
    assert budget.counts_as_running(None if status is ABSENT else status) is True
    assert budget.MAX_PRICE == 10.0 and budget.CAP_FALLBACK_H == 15.0 and budget.caps_by_pod_id().keys() == {"pod-capped"}
    for case, cost in {**NO_PRICE, **A_PRICE}.items():
        price = A_PRICE.get(case, 10.0)
        fake.pods[:] = [v2_pod("pod-capped", "the-kits-own-pod", status, cost=cost),
                        v2_pod("pod-free", "without-a-cap", status, cost=cost),
                        v2_pod("pod-old", "stopped-pod", "EXITED", cost=cost),
                        v2_pod("pod-gone", "deleted-pod", "TERMINATED", cost=cost)]
        with_cap, without_cap = round(3.0 * price, 2), round(15.0 * price, 2)
        proj = budget.projection()
        assert proj["running"] == [
            {"name": "the-kits-own-pod", "costPerHr": price, "hours_left_upper": 3.0, "committed_usd": with_cap},
            {"name": "without-a-cap", "costPerHr": price, "hours_left_upper": 15.0, "committed_usd": without_cap}], case
        committed = round(with_cap + without_cap, 2)
        assert proj["committed_upper_usd"] == committed and committed > 0, case
        assert proj["free_after_commitments_usd"] == round(1000.5 - (with_cap + without_cap), 2), case
        if case in NO_PRICE:
            assert (with_cap, without_cap, committed) == (30.0, 150.0, 180.0), case     # in the list, so in the money
        _guard_decides_at(budget, monkeypatch, capsys, 1000.5, committed, case)
    log = (w.root / "budget-checks.jsonl").read_text()
    logged = [json.loads(line) for line in log.splitlines()]
    assert [entry["allowed"] for entry in logged] == [True, False] * 20 and ENV_CANARY not in log
    assert all([r["name"] for r in entry["running"]] == ["the-kits-own-pod", "without-a-cap"] for entry in logged)


CAP_PASSED = {"one second ago": 1, "one hour ago": 3600, "four days ago": 4 * 24 * 3600, "at this very second": 0}


@pytest.mark.parametrize("passed", sorted(CAP_PASSED))
def test_r91_f2_a_counted_pod_whose_recorded_cap_has_passed_counts_for_the_fallback_fifteen_hours(wo, monkeypatch, capsys,
                                                                                                  passed):
    """RW-2 (money safety): a counted pod that is still listed after its recorded cap (its stop timer failed) counts
    for CAP_FALLBACK_H (15 h), with a price and without one ($10/h): never 0 h and never a negative number of hours.
    A cap that is the present second has passed too. One second before the cap the pod counts for that second."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=1000.5)
    instant = _fixed_clock(monkeypatch, budget)
    second = budget.dt.timedelta(seconds=1)
    cap = (instant - CAP_PASSED[passed] * second).isoformat(timespec="seconds")
    _pod_record(w, host, "pod-late", cap_stop_utc=cap)
    assert budget.caps_by_pod_id() == {"pod-late": cap}
    assert budget.hours_left(cap, instant) == 15.0 == budget.CAP_FALLBACK_H and budget.hours_left(None, instant) == 15.0
    assert budget.hours_left((instant + second).isoformat(timespec="seconds"), instant) == 1 / 3600
    for status in ("RUNNING", "ERROR", "PROVISIONING", None):
        for cost, price in ((2.0, 2.0), (None, 10.0), (0, 10.0), (25.0, 25.0)):
            fake.pods[:] = [v2_pod("pod-late", "past-its-cap", status, cost=cost),
                            v2_pod("pod-old", "stopped-pod", "EXITED", cost=cost)]
            proj = budget.projection()
            committed = 15.0 * price
            assert proj["running"] == [{"name": "past-its-cap", "costPerHr": price, "hours_left_upper": 15.0,
                                        "committed_usd": committed}], (status, cost)
            assert proj["committed_upper_usd"] == committed
            assert proj["free_after_commitments_usd"] == 1000.5 - committed
            _guard_decides_at(budget, monkeypatch, capsys, 1000.5, committed, (status, cost))


HTTP_CLIENT_ERRORS = {      # http.client raises these from getresponse(): urlopen itself raises, no response is read
    "a status line that is not HTTP": lambda: http.client.BadStatusLine("garbage " + ENV_CANARY),
    "a header line that is too long": lambda: http.client.LineTooLong("header line"),
    "an unknown protocol version": lambda: http.client.UnknownProtocol("HTTP/9.9 " + ENV_CANARY),
    "a connection in the wrong state": lambda: http.client.ResponseNotReady(ENV_CANARY)}


def _broken_replies(monkeypatch, host, fake, broken: dict, make) -> None:
    """The fake still takes each call (a stop is done, a pod is made), but for the first ``broken[kind]`` calls of a
    kind ("list", "create", "read", "action") urlopen raises make() in place of returning a response."""
    whole = fake.urlopen

    def urlopen(request, timeout=None):
        response = whole(request, timeout)
        kind = fake.kinds[-1]
        if broken.get(kind, 0):
            broken[kind] -= 1
            raise make()
        return response
    monkeypatch.setattr(host.urllib.request, "urlopen", urlopen)


@pytest.mark.parametrize("kind", sorted(HTTP_CLIENT_ERRORS))
def test_r91_f2_every_http_client_error_is_no_reply_for_the_read_the_stop_the_listing_and_the_create(wo, monkeypatch,
                                                                                                     capsys, kind):
    """RW-3: not only a reply cut short (IncompleteRead, RV-8). A status line that is not HTTP (BadStatusLine) and
    http.client's other errors, none of them an OSError or a ValueError, are "no reply" too: status 0 and the error's
    class name only, never its text. So a read refuses, a stop's tries go on with the same sleeps and the read
    confirms it, a listing refuses, and a create looks for its pod in the listing and stops it as an orphan."""
    w = wo
    make = HTTP_CLIENT_ERRORS[kind]
    error = type(make()).__name__
    assert isinstance(make(), http.client.HTTPException)
    assert not isinstance(make(), (OSError, ValueError, http.client.IncompleteRead))
    host, fake, name = _host_with(w, monkeypatch, pods=[v2_pod("pod-synthetic")])
    _pod_record(w, host)
    folder = w.root / "hosts" / name
    broken = {"read": 1}
    _broken_replies(monkeypatch, host, fake, broken, make)
    reply = _or_raised(lambda: host.api("GET", "/pods/pod-synthetic"))
    assert reply == (0, {"error": error}) and isinstance(reply[1], host.Failure)
    broken.update(read=1)
    with pytest.raises(SystemExit, match=r"pod read failed \(0\)"):
        _or_raised(lambda: host.get(name))
    assert not (folder / "pod-latest.json").exists()
    broken.update(action=2, read=2)                              # the stop: two action replies and two reads are broken
    result = _or_raised(lambda: host.stop(name))
    assert {k: result.get(k) for k in ("status", "attempts", "desiredStatus", "confirmed")} == \
        {"status": 200, "attempts": 3, "desiredStatus": "EXITED", "confirmed": True}
    assert fake.slept == [5, 10, 10, 10] and len(fake.sent("read")) == 2 + 3
    assert fake.sent("action") == [("POST", "/pods/pod-synthetic/action", {"action": "stop"})] * 3
    assert json.loads((folder / "stops.jsonl").read_text()) == result
    broken.update(list=1)
    with pytest.raises(SystemExit, match=r"cannot list pods \(0\)"):
        _or_raised(host.list_pods)
    assert broken == {"read": 0, "action": 0, "list": 0}
    # A create whose 201 reply is broken: the pod exists (the fake made it), so it is found and stopped.
    for record in ("pod.json", "stops.jsonl"):
        (folder / record).unlink()
    fake.pods.clear()
    fake.slept.clear()
    _timer_settings(w, monkeypatch, host, {})
    broken.update(create=1)
    with pytest.raises(SystemExit, match="the create reply failed but the pod exists: it was stopped"):
        _or_raised(lambda: host.create(name))
    assert json.loads((folder / "create-result.json").read_text())["pod"] == {"error": error}
    assert json.loads((folder / "create-result.json").read_text())["status"] == 0 and not (folder / "pod.json").exists()
    orphan = json.loads((folder / "orphans.jsonl").read_text())
    assert (orphan["id"], orphan["why"], orphan["stop"]["confirmed"]) == \
        ("pod-synthetic", "created although the create reply failed (0)", True)
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)
    printed = capsys.readouterr()
    assert files_holding(w.root / "hosts", ENV_CANARY) == [] and ENV_CANARY not in printed.out + printed.err


def test_r91_f2_a_pod_in_error_is_never_stopped_over_rest_v2_the_stop_exits_1_and_nothing_terminates_it(wo, monkeypatch,
                                                                                                        capsys):
    """RW-4 (the README's "Statuses" paragraph): v2 takes ``stop`` for a RUNNING, PROVISIONING or STARTING pod only;
    a pod in ERROR allows start and terminate, and a stop answers 409. So host.py stop makes its 5 tries (sleeps 5,
    10, 20, 40, 60 s), reads 12 times, confirms nothing and exits 1. It sends no other action (never terminate, never
    start, never a DELETE), and the budget goes on counting the pod: the user decides on a delete by pod name."""
    w = wo
    conflict = (409, {"title": "Conflict", "status": 409, "detail": "not valid for ERROR " + ENV_CANARY})
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=100.0)
    name = host_of(w)
    failed = v2_pod("pod-synthetic", host.name_of(name), "ERROR", cost=1.79, actions=["start", "terminate"])
    assert spec_errors(failed, V2_SCHEMAS["Pod"]) == [] and "stop" not in failed["actions"]
    fake.pods[:] = [failed]
    fake.answers["action"] = [conflict] * 5
    _pod_record(w, host)
    monkeypatch.setattr(sys, "argv", ["host.py", "stop", name])
    assert host.main() == 1
    result = json.loads((w.root / "hosts" / name / "stops.jsonl").read_text())
    assert {k: result[k] for k in ("status", "attempts", "desiredStatus", "confirmed")} == \
        {"status": 409, "attempts": 5, "desiredStatus": "ERROR", "confirmed": False}
    assert fake.sent("action") == [("POST", "/pods/pod-synthetic/action", {"action": "stop"})] * 5
    assert fake.sent("read") == [("GET", "/pods/pod-synthetic", None)] * 12
    assert fake.slept == [5, 10, 20, 40, 60] + [10] * 12 and sum(fake.slept[:5]) == 135
    assert {method for method, _, _ in fake.calls} == {"POST", "GET"} and fake.find("pod-synthetic")["status"] == "ERROR"
    printed = capsys.readouterr()
    assert json.loads(printed.out) == result and ENV_CANARY not in printed.out + printed.err + json.dumps(result)
    proj = budget.projection()                                   # still a pod of the account: 15 h at its price
    assert proj["running"] == [{"name": failed["name"], "costPerHr": 1.79, "hours_left_upper": 15.0, "committed_usd": 26.85}]

def test_r91_f2_a_create_intent_without_a_pod_record_is_in_the_committed_spend_until_its_cap(wo, monkeypatch, capsys):
    """BW-1 (the builder's own finding in fix round 2, money safety; "review fix 12", held by no test of this kit
    before): a create-intent.json without a pod.json beside it is a pod whose create may be in flight, or whose reply
    never came (R-91: a create whose reply is broken and that finds no pod leaves its intent). It counts at
    PLANNING_PRICE ($1.85/h) until its recorded cap, for CAP_FALLBACK_H without one, and for 0 h (never a negative
    number) after it; with a pod.json beside it, it is no intent: that pod is counted from the listing, at its own
    price and cap. The intents come after the listed pods, and the guard's decision moves with them."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=1000.5)
    instant = _fixed_clock(monkeypatch, budget)
    hosts, kit = w.root / "hosts", w.root.name
    assert budget.PLANNING_PRICE == 1.85 and budget.pending_intents(instant) == [] and budget.projection()["running"] == []

    def cap(hours: int) -> str:
        return (instant + hours * budget.dt.timedelta(hours=1)).isoformat(timespec="seconds")

    def intent(folder: str, **record) -> None:
        (hosts / folder).mkdir(parents=True, exist_ok=True)
        write_json(hosts / folder / "create-intent.json", {"utc": cap(0), **record})
    intent("in-flight", cap_stop_utc=cap(4), cap_hours=4)
    intent("no-cap")
    intent("past-its-cap", cap_stop_utc=cap(-1), cap_hours=3)
    intent("created", cap_stop_utc=cap(4), cap_hours=4)
    write_json(hosts / "created" / "pod.json", {"id": "pod-made", "name": "made", "cap_stop_utc": cap(4)})
    rows = {"in-flight": {"name": f"intent:{kit}/in-flight", "costPerHr": 1.85, "hours_left_upper": 4.0, "committed_usd": 7.4},
            "no-cap": {"name": f"intent:{kit}/no-cap", "costPerHr": 1.85, "hours_left_upper": 15.0, "committed_usd": 27.75},
            "past": {"name": f"intent:{kit}/past-its-cap", "costPerHr": 1.85, "hours_left_upper": 0.0, "committed_usd": 0.0}}
    by_name = lambda found: sorted(found, key=lambda r: r["name"])
    assert by_name(budget.pending_intents(instant)) == [rows["in-flight"], rows["no-cap"], rows["past"]]
    listed = {"name": "listed-pod", "costPerHr": 2.0, "hours_left_upper": 15.0, "committed_usd": 30.0}
    fake.pods[:] = [v2_pod("pod-run", "listed-pod", "RUNNING", cost=2.0), v2_pod("pod-old", "stopped-pod", "EXITED")]
    proj = budget.projection()
    assert proj["running"][0] == listed and by_name(proj["running"][1:]) == [rows["in-flight"], rows["no-cap"], rows["past"]]
    assert proj["committed_upper_usd"] == 65.15 and proj["free_after_commitments_usd"] == 935.35   # 30 + 7.40 + 27.75 + 0
    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 65.15, "three intents and a listed pod")
    # The create answers: pod.json is written beside the intent. It is no intent now; the listing's pod is counted.
    write_json(hosts / "in-flight" / "pod.json", {"id": "pod-new", "name": "new", "cap_stop_utc": cap(4)})
    fake.pods.append(v2_pod("pod-new", "new", "PROVISIONING", cost=None))
    proj = budget.projection()
    assert proj["running"][:2] == [listed, {"name": "new", "costPerHr": 10.0, "hours_left_upper": 4.0, "committed_usd": 40.0}]
    assert by_name(proj["running"][2:]) == [rows["no-cap"], rows["past"]] and proj["committed_upper_usd"] == 97.75
    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 97.75, "the pod of one intent is listed")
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
    # host.py create itself leaves this state when the create is refused and no pod shows: the intent, no pod.json.
    name = host_of(w)
    _timer_settings(w, monkeypatch, host, {})                    # its cap_stop_utc: 2026-11-20T20:00:00+00:00
    fake.pods.clear()                                            # a forced reply: the fake makes no pod
    fake.answers["create"] = [(500, {"title": "Internal Server Error", "status": 500, "detail": ENV_CANARY})]
    with pytest.raises(SystemExit, match=r"pod creation failed \(500\); see create-result.json"):
        host.create(name)
    assert (hosts / name / "create-intent.json").exists() and not (hosts / name / "pod.json").exists()
    assert fake.pods == [] and len(fake.sent("create")) == 1 and fake.slept == [20, 20, 20]      # three looks, no pod
    two_hours_before = budget.dt.datetime.fromisoformat("2026-11-20T18:00:00+00:00")
    mine = [r for r in budget.pending_intents(two_hours_before) if r["name"] == f"intent:{kit}/{name}"]
    assert mine == [{"name": f"intent:{kit}/{name}", "costPerHr": 1.85, "hours_left_upper": 2.0, "committed_usd": 3.7}]
    log = (w.root / "budget-checks.jsonl").read_text()
    assert [json.loads(line)["allowed"] for line in log.splitlines()] == [True, False] * 3 and ENV_CANARY not in log


# ----- 4d, continued. R-91 fix round 3 (the lead's ruling R-92, 28 Nov 2026: the re-verifier's RX-1 to RX-7, RW-5) -----
def _z(moment) -> str:
    """An instant in the ``Z`` form (the pod timer's stop_at_utc can come in it)."""
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def test_r91_f3_a_pods_cap_is_the_later_of_its_record_and_its_override_over_every_kit_beside_this_one(wo, monkeypatch,
                                                                                                    capsys):
    """RX-1 (money safety; THIS kit's budget.py, which since R-91 is no longer the stage-1 kit's file): a counted pod
    counts until the LATER of its recorded cap (pod.json's cap_stop_utc) and its host's cap-override.json
    (host.py extend-cap writes it; stop_at_utc in the ``Z`` or the ``+00:00`` form). An override that is earlier than
    the cap or equal to it, or a file without stop_at_utc, leaves the recorded cap. The caps come from EVERY kit
    folder beside this one (KITS_GLOB: Gate B's, stage 1's, another family-probe working copy), so a pod of another
    kit counts at its own cap; a pod whose record is in a folder that is no kit, or that has no record, counts for
    CAP_FALLBACK_H. The clock is held, so every number of hours and the guard's decision are exact."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=5000.5)
    instant = _fixed_clock(monkeypatch, budget)
    assert (w.root / "budget.py").read_bytes() == (KIT / "budget.py").read_bytes() != (STAGE1 / "budget.py").read_bytes()
    assert Path(budget.__file__).resolve() == (w.root / "budget.py").resolve()
    hour = budget.dt.timedelta(hours=1)

    def ahead(hours) -> str:
        return (instant + hours * hour).isoformat(timespec="seconds")

    def record(kit_root: Path, folder: str, pod_id: str, cap_hours, override=ABSENT) -> None:
        write_json(kit_root / "hosts" / folder / "pod.json", {"id": pod_id, "name": folder, "cap_stop_utc": ahead(cap_hours)})
        if override is not ABSENT:
            write_json(kit_root / "hosts" / folder / "cap-override.json", override)
    here, beside = w.root, w.root.parent
    record(here, "h-none", "pod-none", 2)
    record(here, "h-later-z", "pod-later-z", 2, {"stop_at_utc": _z(instant + 6 * hour), "lease": 2})
    record(here, "h-later-offset", "pod-later-offset", 2, {"stop_at_utc": ahead(6)})
    record(here, "h-earlier", "pod-earlier", 2, {"stop_at_utc": _z(instant + 1 * hour)})
    record(here, "h-equal", "pod-equal", 2, {"stop_at_utc": _z(instant + 2 * hour)})
    record(here, "h-no-stop-at", "pod-no-stop-at", 2, {"lease": 3, "added_hours": 4.0})
    record(here, "h-far", "pod-far", 20, {"stop_at_utc": ahead(40)})
    record(beside / "gate-b-olmo", "g1", "pod-gateb", 4)
    record(beside / "stage1-olmo", "s1", "pod-stage1", 5)
    record(beside / "family-probe-x", "x1", "pod-probe-x", 3, {"stop_at_utc": _z(instant + 9 * hour)})
    record(beside / "other-kit", "o1", "pod-no-kit", 7, {"stop_at_utc": ahead(8)})
    expected = {"pod-none": 2.0, "pod-later-z": 6.0, "pod-later-offset": 6.0, "pod-earlier": 2.0, "pod-equal": 2.0,
                "pod-no-stop-at": 2.0, "pod-far": 40.0, "pod-gateb": 4.0, "pod-stage1": 5.0, "pod-probe-x": 9.0,
                "pod-no-kit": 15.0, "pod-unrecorded": 15.0}
    caps = budget.caps_by_pod_id()
    assert caps == {pod_id: ahead(int(hours)) for pod_id, hours in expected.items()
                    if pod_id not in ("pod-no-kit", "pod-unrecorded")}      # the Z form comes back as +00:00
    for status, cost, price in (("RUNNING", 1.0, 1.0), ("PROVISIONING", None, 10.0), ("ERROR", 2.5, 2.5)):
        fake.pods[:] = [v2_pod(pod_id, "name-of-" + pod_id, status, cost=cost) for pod_id in expected] + \
            [v2_pod("pod-old", "stopped-pod", "EXITED", cost=cost)]
        proj = budget.projection()
        assert proj["running"] == [{"name": "name-of-" + pod_id, "costPerHr": price, "hours_left_upper": hours,
                                    "committed_usd": hours * price} for pod_id, hours in expected.items()], status
        committed = sum(expected.values()) * price
        assert sum(expected.values()) == 108.0 and proj["committed_upper_usd"] == committed, status
        _guard_decides_at(budget, monkeypatch, capsys, 5000.5, committed, status)
    # The override is read at each check: an extension written now counts at the next one, and only if it is later.
    write_json(here / "hosts" / "h-none" / "cap-override.json", {"stop_at_utc": _z(instant + 3 * hour)})
    write_json(here / "hosts" / "h-far" / "cap-override.json", {"stop_at_utc": ahead(19)})
    rows = {r["name"]: r["hours_left_upper"] for r in budget.projection()["running"]}
    assert (rows["name-of-pod-none"], rows["name-of-pod-far"]) == (3.0, 20.0)


def test_r91_f3_every_untracked_pod_of_the_hosts_name_is_stopped_on_whichever_page_it_is(wo, monkeypatch):
    """RX-4: the orphan check stops EVERY pod of this host's name that has no pod.json (not only the first), over a
    listing in pages and in whatever counted status each one is; each gets its stop action and its line in
    orphans.jsonl. A pod of another name (the next suffix's name too) is left alone; the host moves on one suffix."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    pod_name = host.name_of(name)
    pods = [v2_pod("pod-a", pod_name, "RUNNING"), v2_pod("pod-b", "someone-elses", "RUNNING"),
            v2_pod("pod-c", pod_name + "-r2", "RUNNING"), v2_pod("pod-d", pod_name, "PROVISIONING"),
            v2_pod("pod-e", pod_name, "STARTING")]
    fake = FakeRunpod(pods, page_size=2).install(monkeypatch, host)
    assert [r["id"] for r in host.named_pods(name)] == ["pod-a", "pod-d", "pod-e"] and len(fake.sent("list")) == 3
    with pytest.raises(SystemExit, match=r"existed without pod\.json: it was stopped: stop confirmed for 3 of 3 "
                                         r"\(orphans\.jsonl\)$"):
        host.reconcile(name)
    assert fake.sent("action") == [("POST", f"/pods/{pod_id}/action", {"action": "stop"})
                                   for pod_id in ("pod-a", "pod-d", "pod-e")]
    lines = [json.loads(line) for line in (w.root / "hosts" / name / "orphans.jsonl").read_text().splitlines()]
    assert [(line["id"], line["name"], line["stop"]["confirmed"], line["stop"]["desiredStatus"]) for line in lines] == \
        [(pod_id, pod_name, True, "EXITED") for pod_id in ("pod-a", "pod-d", "pod-e")]
    assert [p["status"] for p in fake.pods] == ["EXITED", "RUNNING", "RUNNING", "EXITED", "EXITED"]
    assert (w.root / "hosts" / name / "attempt.txt").read_text() == "-r2\n"
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)
    assert files_holding(w.root / "hosts", ENV_CANARY) == []


def test_r91_f3_an_orphan_exit_says_for_how_many_pods_the_stop_was_confirmed(wo, monkeypatch):
    """RX-7 (the README's "A pod in ERROR" paragraph): the orphan check cannot stop a pod in ERROR either (v2
    answers 409 to its stop). The two orphan exits (reconcile's and create's) say for how many of the pods the stop
    was confirmed, and say "it was stopped" only when that is every one; orphans.jsonl holds each pod's ``confirmed``.
    Nothing else changes: the same tries, sleeps and reads, the new name suffix, never terminate, never a DELETE."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    pod_name = host.name_of(name)
    folder = w.root / "hosts" / name
    conflict = (409, {"title": "Conflict", "status": 409, "detail": "not valid for ERROR " + ENV_CANARY})
    assert host.stops_text([{"confirmed": True}]) == "it was stopped: stop confirmed for 1 of 1 (orphans.jsonl)"
    assert host.stops_text([{"confirmed": True}, {"confirmed": True}]) == \
        "it was stopped: stop confirmed for 2 of 2 (orphans.jsonl)"
    for stops, said in (([{"confirmed": False}], "0 of 1"), ([{"confirmed": True}, {"confirmed": False}], "1 of 2"),
                        ([{"confirmed": False}, {"confirmed": True}, {"confirmed": False}], "1 of 3"),
                        ([{"confirmed": None}, {}], "0 of 2"), ([{"confirmed": "EXITED"}, {"confirmed": 1}], "0 of 2"),
                        ([], "0 of 0")):
        assert host.stops_text(stops) == f"NOT every stop is confirmed: stop confirmed for {said} (orphans.jsonl)", stops
    # reconcile: a running pod and a pod in ERROR, both of this host's name and without pod.json.
    fake = FakeRunpod([v2_pod("pod-ok", pod_name, "RUNNING"),
                       v2_pod("pod-failed", pod_name, "ERROR", actions=["start", "terminate"])],
                      answers={"action": [None] + [conflict] * 5}).install(monkeypatch, host)
    with pytest.raises(SystemExit) as done:
        host.reconcile(name)
    assert str(done.value) == ("a pod with this host's name existed without pod.json: NOT every stop is confirmed: "
                               "stop confirmed for 1 of 2 (orphans.jsonl)")
    lines = [json.loads(line) for line in (folder / "orphans.jsonl").read_text().splitlines()]
    assert [(line["id"], line["stop"]["confirmed"], line["stop"]["desiredStatus"], line["stop"]["attempts"])
            for line in lines] == [("pod-ok", True, "EXITED", 1), ("pod-failed", False, "ERROR", 5)]
    assert len(fake.sent("action")) == 1 + 5 and len(fake.sent("read")) == 1 + 12
    assert fake.slept == [5, 10, 20, 40, 60] + [10] * 12 and (folder / "attempt.txt").read_text() == "-r2\n"
    assert [p["status"] for p in fake.pods] == ["EXITED", "ERROR"]
    # create: the reply fails, the pod exists and is in ERROR, so its stop is not confirmed.
    (folder / "orphans.jsonl").unlink()
    host, fake, name = _host_with(w, monkeypatch, answers={"create": [(500, None)], "action": [conflict] * 5})
    _timer_settings(w, monkeypatch, host, {})
    fake.at_create = lambda body: fake.pods.append(v2_pod("pod-made", body["name"], "ERROR"))
    with pytest.raises(SystemExit) as done:
        host.create(name)
    assert str(done.value) == ("the create reply failed but the pod exists: NOT every stop is confirmed: "
                               "stop confirmed for 0 of 1 (orphans.jsonl)")
    line = json.loads((folder / "orphans.jsonl").read_text())
    assert (line["id"], line["name"], line["why"], line["stop"]["confirmed"], line["stop"]["status"]) == \
        ("pod-made", pod_name + "-r2", "created although the create reply failed (500)", False, 409)
    assert (folder / "attempt.txt").read_text() == "-r3\n" and not (folder / "pod.json").exists()
    assert {method for method, _, _ in fake.calls} == {"POST", "GET"}
    assert not any((body or {}).get("action") not in (None, "stop") for _, _, body in fake.calls)
    assert files_holding(w.root / "hosts", ENV_CANARY) == []


NOT_JSON_BODIES = {"text": b"<html>bad gateway " + ENV_CANARY.encode() + b"</html>",
                   "JSON that is cut": b'{"id": "pod-synthetic", "status": "EXI',
                   "bytes that are not UTF-8": b"\x80\x81 " + ENV_CANARY.encode(),
                   "two documents": b'{"status": "EXITED"}{"status": "EXITED"}'}


@pytest.mark.parametrize("kind", sorted(NOT_JSON_BODIES))
def test_r91_f3_a_200_reply_whose_body_is_not_json_is_no_reply_for_the_read_the_stop_the_listing_and_the_create(
        wo, monkeypatch, capsys, kind):
    """RX-6: a reply under status 200 whose body is not JSON (a gateway's page, a body cut inside the JSON, bytes
    that are not UTF-8, two documents) is "no reply" too: status 0 and the error's class name only, never its text.
    So a read refuses, a stop's tries go on with the same sleeps and the read confirms it (stops.jsonl is written, no
    traceback), a listing refuses, the budget check refuses with an exit that is not 0 and not 3 and writes no log
    line, and a create looks for its pod in the listing and stops it as an orphan."""
    w = wo
    body = NOT_JSON_BODIES[kind]
    with pytest.raises(ValueError) as not_json:
        json.loads(body)
    error = type(not_json.value).__name__
    assert not isinstance(not_json.value, (OSError, http.client.HTTPException))
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-synthetic")], balance=1000.0)
    name = host_of(w)
    _pod_record(w, host)
    folder = w.root / "hosts" / name
    broken = {"read": 1}
    whole = fake.urlopen

    def urlopen(request, timeout=None):                      # the fake still takes each call; the reply's body is not JSON
        response = whole(request, timeout)
        call_kind = fake.kinds[-1]
        if broken.get(call_kind, 0):
            broken[call_kind] -= 1
            return FakeResponse(200, body)
        return response
    monkeypatch.setattr(host.urllib.request, "urlopen", urlopen)
    reply = _or_raised(lambda: host.api("GET", "/pods/pod-synthetic"), ValueError)      # R-93 (VT-12): fails on an assert
    assert reply == (0, {"error": error}) and isinstance(reply[1], host.Failure)
    broken.update(read=1)
    with pytest.raises(SystemExit, match=r"pod read failed \(0\)"):
        _or_raised(lambda: host.get(name), ValueError)
    assert not (folder / "pod-latest.json").exists()
    broken.update(action=2, read=2)                              # the stop: two action replies and two reads are not JSON
    result = _or_raised(lambda: host.stop(name), ValueError)
    assert {k: result.get(k) for k in ("status", "attempts", "desiredStatus", "confirmed")} == \
        {"status": 200, "attempts": 3, "desiredStatus": "EXITED", "confirmed": True}
    assert fake.slept == [5, 10, 10, 10] and len(fake.sent("read")) == 2 + 3
    assert fake.sent("action") == [("POST", "/pods/pod-synthetic/action", {"action": "stop"})] * 3
    assert json.loads((folder / "stops.jsonl").read_text()) == result
    broken.update(list=1)
    with pytest.raises(SystemExit, match=r"cannot list pods \(0\)"):
        _or_raised(host.list_pods, ValueError)
    broken.update(list=1)
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])
    with pytest.raises(SystemExit, match=r"cannot list pods \(0\)") as refused:
        _or_raised(budget.main, ValueError)
    assert refused.value.code not in (0, None, 3) and not (w.root / "budget-checks.jsonl").exists()
    assert broken == {"read": 0, "action": 0, "list": 0}
    # A create whose 201 reply is not JSON: the pod exists (the fake made it), so it is found and stopped.
    for record in ("pod.json", "stops.jsonl"):
        (folder / record).unlink()
    fake.pods.clear()
    fake.slept.clear()
    _timer_settings(w, monkeypatch, host, {})
    broken.update(create=1)
    with pytest.raises(SystemExit, match=r"the create reply failed but the pod exists: it was stopped: stop confirmed "
                                         r"for 1 of 1 \(orphans\.jsonl\)$"):
        _or_raised(lambda: host.create(name), ValueError)
    assert json.loads((folder / "create-result.json").read_text())["pod"] == {"error": error}
    assert json.loads((folder / "create-result.json").read_text())["status"] == 0 and not (folder / "pod.json").exists()
    orphan = json.loads((folder / "orphans.jsonl").read_text())
    assert (orphan["id"], orphan["why"], orphan["stop"]["confirmed"]) == \
        ("pod-synthetic", "created although the create reply failed (0)", True)
    assert not any(m == "DELETE" or (body_ or {}).get("action") == "terminate" for m, _, body_ in fake.calls)
    printed = capsys.readouterr()
    assert files_holding(w.root / "hosts", ENV_CANARY) == [] and ENV_CANARY not in printed.out + printed.err


NOT_ABOVE_ZERO = {"zero": 0, "zero as a float": 0.0, "minus zero": -0.0, "minus one": -1, "a little below zero": -0.01}


def test_r91_f3_the_price_guard_and_the_budget_share_one_rule_for_what_a_price_is(wo):
    """RW-5, choice A (R-92): host.price_allowed refuses a price that is not above 0, as budget.counted_price takes
    it for no price. So for every value the two agree: the create-time guard accepts exactly the values the budget
    counts as they are, up to the $10/h limit. (Measured: v2's cost is 2.19 on a stopped A100 pod, 28 Nov 2026, and
    in the 201 reply and the RUNNING reads of the account's last create (24 Nov 2026, over REST v2); the v2 file says
    it is returned in every status.)"""
    host, budget = importlib.import_module("host"), importlib.import_module("budget")
    values = [v for v in list(NO_PRICE.values()) + list(A_PRICE.values()) + list(NOT_ABOVE_ZERO.values()) +
              [2.19, 1.39, 1e-9, 10, 10.0, 10.000001, True, False, "0", [1.0]] if v is not ABSENT]
    for value in values:
        a_price = budget.counted_price(value) is value
        assert host.price_allowed(value) is (a_price and value <= host.MAX_PRICE), repr(value)
    for value in NOT_ABOVE_ZERO.values():
        assert host.price_allowed(value) is False and budget.counted_price(value) == 10.0, repr(value)
    assert host.price_allowed(1e-9) is True and host.price_allowed(2.19) is True and host.MAX_PRICE == budget.MAX_PRICE == 10.0
    assert host.price_allowed(0) is False and host.price_allowed(-0.01) is False and host.price_allowed(0.01) is True


@pytest.mark.parametrize("case", sorted(NOT_ABOVE_ZERO))
def test_r91_f3_a_create_whose_reply_has_a_price_that_is_not_above_zero_stops_the_pod_at_once(wo, monkeypatch, case):
    """RW-5, choice A: a 201 reply whose cost is 0, 0.0 or a negative number is a pod without a price: it is stopped
    at once by the v2 stop action (never deleted), price-guard-stop.json records the price and the stop, the exit
    names the rule, and pod.json stays (the pod exists, so the budget goes on counting it by its record)."""
    w = wo
    price = NOT_ABOVE_ZERO[case]
    host, fake, name = _host_with(w, monkeypatch, price=price)
    _timer_settings(w, monkeypatch, host, {})
    folder = w.root / "hosts" / name
    with pytest.raises(SystemExit) as done:
        host.create(name)
    assert str(done.value) == (f"price {price!r}/h is missing, not finite, not above $0 or above $10.00/h; "
                               "stop confirmed: True")
    assert fake.kinds == ["list", "create", "action", "read"]              # stopped at once: nothing between
    assert fake.sent("action") == [("POST", "/pods/pod-synthetic/action", {"action": "stop"})]
    assert (folder / "price-guard-stop.json").exists()        # fix round 6 (VY-3): a missing file fails on this assert
    guard = json.loads((folder / "price-guard-stop.json").read_text())
    assert set(guard) == {"utc", "costPerHr", "stop"} and guard["costPerHr"] == price
    assert (guard["stop"]["confirmed"], guard["stop"]["desiredStatus"], guard["stop"]["attempts"]) == (True, "EXITED", 1)
    assert json.loads((folder / "pod.json").read_text())["costPerHr"] == price
    assert fake.find("pod-synthetic")["status"] == "EXITED"
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)


# ----- 4d, continued. R-91 fix round 4 (the lead's ruling R-93, 28 Nov 2026: the round-3 verifiers' VM-*, VT-*, VR-*) ---
EMPTY_PAGE = {"nextCursor": None, "hasNextPage": False}
NO_PODS = (200, {"pods": [], "pagination": EMPTY_PAGE})
PRICE_TEXT = "price {!r}/h is missing, not finite, not above $0 or above $10.00/h; stop confirmed: {}"


def test_r91_f3_a_recorded_cap_more_than_fifteen_hours_ahead_counts_in_full_and_so_does_a_later_override(wo, monkeypatch,
                                                                                                       capsys):
    """RX-3 (its own test since R-93, VT-11: it ran inside the four cases of the passed-cap test): CAP_FALLBACK_H is
    what a pod WITHOUT a cap that holds counts for; it is no upper limit. A recorded cap more than 15 h ahead (an
    extended cap can be) counts in full, with a price and without one; so does a later override."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=1000.5)
    instant = _fixed_clock(monkeypatch, budget)
    hour = budget.dt.timedelta(hours=1)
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


def test_r91_f4_an_extension_written_by_extend_cap_is_the_cap_the_budget_counts(wo, monkeypatch):
    """VT-2 (the verifier's test; the WRITER side of RX-1): host.py extend-cap writes cap-override.json with the pod
    timer's new stop under ``stop_at_utc``, the key budget.py reads: after an extension the budget's cap of that pod
    is the new stop."""
    w = wo
    host, ran, runner = _extend(w, monkeypatch, 0)
    budget = importlib.import_module("budget")
    assert budget.caps_by_pod_id() == {"pod-x": "2026-11-20T12:00:00+00:00"}
    out = host.extend_cap(host_of(w), 400 * 24 * 3600, runner=runner)
    saved = json.loads((w.root / "hosts" / host_of(w) / "cap-override.json").read_text())
    assert saved == out and set(saved) == {"utc", "lease", "stop_at_utc", "added_hours"}
    assert (saved["stop_at_utc"], saved["lease"]) == ("2026-11-21T00:00:00+00:00", "l1") and saved["added_hours"] > 0
    assert budget.caps_by_pod_id() == {"pod-x": "2026-11-21T00:00:00+00:00"}
    before = budget.dt.datetime.fromisoformat("2026-11-20T06:00:00+00:00")
    assert budget.hours_left(budget.caps_by_pod_id()["pod-x"], before) == 18.0


def test_r91_f4_a_created_pods_record_holds_the_stop_timers_cap_and_the_budget_counts_to_it(wo, monkeypatch):
    """VT-2 (the verifier's test; the WRITER side of the recorded cap): host.py create writes the stop timer's cap (the
    settings' cap_stop_utc) to pod.json, not another time, and budget.py counts the listed pod until that cap."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=1000.0)
    name = host_of(w)
    _timer_settings(w, monkeypatch, host, {})                 # its cap_stop_utc: 2026-11-20T20:00:00+00:00
    record = host.create(name)
    saved = json.loads((w.root / "hosts" / name / "pod.json").read_text())
    assert record["cap_stop_utc"] == saved["cap_stop_utc"] == "2026-11-20T20:00:00+00:00"
    assert saved["created_utc"] != saved["cap_stop_utc"]
    intent = json.loads((w.root / "hosts" / name / "create-intent.json").read_text())
    assert intent["cap_stop_utc"] == saved["cap_stop_utc"]
    assert budget.caps_by_pod_id() == {"pod-synthetic": "2026-11-20T20:00:00+00:00"}
    before = budget.dt.datetime.fromisoformat("2026-11-20T01:00:00+00:00")
    assert budget.hours_left(budget.caps_by_pod_id()["pod-synthetic"], before) == 19.0


@pytest.mark.parametrize("cost", [0, 12, None])
@pytest.mark.parametrize("after_stop", ["PROVISIONING", "RUNNING"])
def test_r91_f4_a_price_guard_stop_that_is_not_confirmed_says_so_is_recorded_and_the_pod_stays_counted(
        wo, monkeypatch, capsys, cost, after_stop):
    """VM-4 (a) (money safety): the price guard's stop is ASKED, and v2 accepts it (200), but the pod never reads
    EXITED (v2's status is the observed state; here it stays PROVISIONING or goes to RUNNING). The exit text then
    ends "stop confirmed: False", price-guard-stop.json is written all the same with ``confirmed`` false, pod.json
    stays, and the budget goes on counting the pod: this text and this file are what tell the operator that a pod
    without an allowed price may still be up."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=1000.5)
    _fixed_clock(monkeypatch, budget)
    fake.price, fake.after_stop = cost, after_stop
    name = host_of(w)
    _timer_settings(w, monkeypatch, host, {})                 # its cap_stop_utc has passed at the held clock: 15 h
    folder = w.root / "hosts" / name
    with pytest.raises(SystemExit) as done:
        host.create(name)
    assert str(done.value) == PRICE_TEXT.format(cost, False)
    assert fake.kinds == ["list", "create", "action"] + ["read"] * 12 and fake.slept == [10] * 12
    assert fake.sent("action") == [("POST", "/pods/pod-synthetic/action", {"action": "stop"})]
    assert (folder / "price-guard-stop.json").exists()        # R-94 (VX-5): a missing file fails on this assert
    guard = json.loads((folder / "price-guard-stop.json").read_text())
    assert set(guard) == {"utc", "costPerHr", "stop"} and guard["costPerHr"] == cost
    assert {k: guard["stop"][k] for k in ("status", "attempts", "desiredStatus", "confirmed")} == \
        {"status": 200, "attempts": 1, "desiredStatus": after_stop, "confirmed": False}
    record = json.loads((folder / "pod.json").read_text())
    assert (record["id"], record["costPerHr"], record["host"]) == ("pod-synthetic", cost, name)
    assert fake.find("pod-synthetic")["status"] == after_stop
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)
    price = cost if cost == 12 else 10.0                      # no price: the pod counts at the $10/h limit
    proj = budget.projection()
    assert proj["running"] == [{"name": host.name_of(name), "costPerHr": price, "hours_left_upper": 15.0,
                                "committed_usd": 15.0 * price}]
    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 15.0 * price, (cost, after_stop))


def test_r91_f4_an_orphan_stop_that_v2_accepts_but_never_confirms_is_not_counted_as_confirmed(wo, monkeypatch):
    """VM-4 (b): RX-7's test has the 409 case (a pod in ERROR). The likely live form of an unconfirmed stop is another
    one: the stop action answers 200 and the pod never reads EXITED. Both orphan exits count CONFIRMED stops (the
    status EXITED was read), never accepted actions: "0 of 1" for reconcile and for a create whose reply failed, and
    "1 of 2" when one of two pods stops."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    pod_name = host.name_of(name)
    folder = w.root / "hosts" / name
    fake = FakeRunpod([v2_pod("pod-stays", pod_name, "RUNNING")], after_stop="RUNNING").install(monkeypatch, host)
    with pytest.raises(SystemExit) as done:
        host.reconcile(name)
    assert str(done.value) == ("a pod with this host's name existed without pod.json: NOT every stop is confirmed: "
                               "stop confirmed for 0 of 1 (orphans.jsonl)")
    line = json.loads((folder / "orphans.jsonl").read_text())
    assert (line["id"], line["stop"]["status"], line["stop"]["attempts"], line["stop"]["desiredStatus"],
            line["stop"]["confirmed"]) == ("pod-stays", 200, 1, "RUNNING", False)
    assert len(fake.sent("action")) == 1 and len(fake.sent("read")) == 12 and fake.slept == [10] * 12
    # Two pods of the (next) name: v2 accepts both stop actions; one pod reads EXITED, the other stays STARTING.
    (folder / "orphans.jsonl").unlink()
    next_name = host.name_of(name)
    assert next_name == pod_name + "-r2"
    fake = FakeRunpod([v2_pod("pod-stops", next_name, "RUNNING"), v2_pod("pod-stays", next_name, "STARTING")])
    fake.install(monkeypatch, host)
    fake.at_action = lambda pod_id: setattr(fake, "after_stop", "EXITED" if pod_id == "pod-stops" else "STARTING")
    with pytest.raises(SystemExit) as done:
        host.reconcile(name)
    assert str(done.value) == ("a pod with this host's name existed without pod.json: NOT every stop is confirmed: "
                               "stop confirmed for 1 of 2 (orphans.jsonl)")
    lines = [json.loads(text) for text in (folder / "orphans.jsonl").read_text().splitlines()]
    assert [(entry["id"], entry["stop"]["status"], entry["stop"]["confirmed"]) for entry in lines] == \
        [("pod-stops", 200, True), ("pod-stays", 200, False)]
    assert [p["status"] for p in fake.pods] == ["EXITED", "STARTING"]
    # create: the reply fails, the pod exists, its stop action is accepted and the pod stays RUNNING.
    (folder / "orphans.jsonl").unlink()
    host, fake, name = _host_with(w, monkeypatch, answers={"create": [(500, None)]}, after_stop="RUNNING")
    _timer_settings(w, monkeypatch, host, {})
    fake.at_create = lambda body: fake.pods.append(v2_pod("pod-made", body["name"], "RUNNING"))
    with pytest.raises(SystemExit) as done:
        host.create(name)
    assert str(done.value) == ("the create reply failed but the pod exists: NOT every stop is confirmed: "
                               "stop confirmed for 0 of 1 (orphans.jsonl)")
    line = json.loads((folder / "orphans.jsonl").read_text())
    assert (line["id"], line["name"], line["stop"]["status"], line["stop"]["confirmed"]) == \
        ("pod-made", pod_name + "-r3", 200, False)
    assert fake.find("pod-made")["status"] == "RUNNING" and not (folder / "pod.json").exists()
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)


def test_r91_f4_each_orphans_line_is_on_disk_before_the_next_pods_stop_starts(wo, monkeypatch):
    """VM-5: orphans.jsonl is flushed after each line. When the stop action of the second (the third) pod reaches the
    API, the file already holds the first (the first two) pods' whole lines: a process that ends during a later pod's
    stop (a stop that v2 does not confirm takes up to 255 s of sleeps) loses no earlier line. The file's content and
    the order of its lines are as before."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    pod_name = host.name_of(name)
    path = w.root / "hosts" / name / "orphans.jsonl"
    ids = ("pod-a", "pod-b", "pod-c")
    fake = FakeRunpod([v2_pod(pod_id, pod_name, "RUNNING") for pod_id in ids]).install(monkeypatch, host)
    on_disk = []
    fake.at_action = lambda pod_id: on_disk.append((pod_id, path.read_text() if path.exists() else None))
    with pytest.raises(SystemExit, match=r"it was stopped: stop confirmed for 3 of 3 \(orphans\.jsonl\)$"):
        host.reconcile(name)
    assert [pod_id for pod_id, _ in on_disk] == list(ids)
    seen = [None if text is None else [(json.loads(entry)["id"], json.loads(entry)["stop"]["confirmed"])
                                       for entry in text.splitlines()] for _, text in on_disk]
    assert seen == [[], [("pod-a", True)], [("pod-a", True), ("pod-b", True)]]
    assert all(text == "" or text.endswith("\n") for _, text in on_disk)          # whole lines only
    final = path.read_text()
    assert final.startswith(on_disk[-1][1]) and final.count("\n") == 3
    entries = [json.loads(entry) for entry in final.splitlines()]
    assert [(e["id"], e["name"], e["why"], e["stop"]["confirmed"]) for e in entries] == \
        [(pod_id, pod_name, "a pod with this host's name exists without pod.json", True) for pod_id in ids]
    assert all(list(e) == ["utc", "id", "name", "why", "stop"] for e in entries)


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
    with pytest.raises(SystemExit, match=r"NOT every stop is confirmed: stop confirmed for 1 of 3 \(orphans\.jsonl\)$"):
        host.reconcile(name)
    assert [pod_id for pod_id, _ in on_disk] == list(stays) and len(fake.sent("action")) == 3
    seen = [None if text is None else [(json.loads(entry)["id"], json.loads(entry)["stop"]["confirmed"])
                                       for entry in text.splitlines()] for _, text in on_disk]
    assert seen == [[], [("pod-a", False)], [("pod-a", False), ("pod-b", True)]]
    first = on_disk[1][1]                                     # the file as pod b's stop action found it
    assert first.count("\n") == 1 and first.endswith("\n") and '"confirmed": false' in first
    final = path.read_text()
    assert final.startswith(on_disk[2][1]) and on_disk[2][1].startswith(first) and final.count("\n") == 3
    entries = [json.loads(entry) for entry in final.splitlines()]
    assert [(e["id"], e["stop"]["status"], e["stop"]["desiredStatus"], e["stop"]["confirmed"]) for e in entries] == \
        [("pod-a", 200, "RUNNING", False), ("pod-b", 200, "EXITED", True), ("pod-c", 200, "STARTING", False)]
    assert [p["status"] for p in fake.pods] == ["RUNNING", "EXITED", "STARTING"]
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)


def test_r91_f6_the_line_of_a_stop_whose_action_v2_refused_is_on_disk_before_the_next_pods_stop_starts(wo, monkeypatch):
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
    with pytest.raises(SystemExit, match=r"NOT every stop is confirmed: stop confirmed for 1 of 2 \(orphans\.jsonl\)$"):
        host.reconcile(name)
    assert [pod_id for pod_id, _ in on_disk] == ["pod-failed"] * 5 + ["pod-ok"]
    assert fake.slept == [5, 10, 20, 40, 60] + [10] * 12 and sum(fake.slept) == 255     # before pod-ok's stop starts
    assert all(text == "" for _, text in on_disk[:5])                    # nothing of the ERROR pod before its stop ends
    at_next = on_disk[-1][1]                                             # the file as pod-ok's stop action found it
    assert at_next is not None and at_next.endswith("\n") and at_next.count("\n") == 1
    line = json.loads(at_next)
    assert (line["id"], line["stop"]["status"], line["stop"]["attempts"], line["stop"]["desiredStatus"],
            line["stop"]["confirmed"]) == ("pod-failed", 409, 5, "ERROR", False)
    final = path.read_text()
    assert final.startswith(at_next) and final.count("\n") == 2 and ENV_CANARY not in final
    entries = [json.loads(entry) for entry in final.splitlines()]
    assert [(e["id"], e["stop"]["status"], e["stop"]["confirmed"]) for e in entries] == \
        [("pod-failed", 409, False), ("pod-ok", 200, True)]
    assert [p["status"] for p in fake.pods] == ["ERROR", "EXITED"]
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)


STOP_KINDS = ("no usable reply", "refused with 409", "accepted, never confirmed", "confirmed")


@pytest.mark.parametrize("first", range(len(STOP_KINDS)), ids=["listed first: " + kind for kind in STOP_KINDS])
def test_r91_f7_the_line_of_every_kind_of_stop_is_on_disk_before_each_later_pods_stop_starts(wo, monkeypatch, first):
    """Fix round 7 (R-95 item 1; VZ-1, from the round-6 re-verifier's probe): the test that ends the series of flush
    tests. Rounds 4, 5 and 6 each held the flush for the one kind of stop that was named; a change that flushes a line
    only when the pod's status was read passed them all. Here four pods of the host's name stand in ONE listing, one
    per kind of stop_id() result:
      - no usable reply: the stop action answers 503 five times and every read answers 503 (the API is down), so
        the result has status 503, 5 attempts and desiredStatus None (255 s of sleeps);
      - refused with 409: a pod in ERROR, five 409 replies, 12 reads of ERROR (255 s);
      - accepted, never confirmed: the action is taken (200) and the pod reads RUNNING 12 times (120 s);
      - confirmed: the action is taken and the first read is EXITED (no sleep).
    At EVERY stop action of a later pod (each of its tries), orphans.jsonl holds every earlier pod's whole line and
    nothing else: the flush depends on nothing that the stop gave. The four cases turn the listing, so each kind
    stands in each place and is followed by a later pod in three of them. The file's lines and their order are as
    before, no error text reaches a line, and nothing is deleted or terminated."""
    w = wo
    host = importlib.import_module("host")
    name = host_of(w)
    pod_name = host.name_of(name)
    path = w.root / "hosts" / name / "orphans.jsonl"
    conflict = (409, {"title": "Conflict", "status": 409, "detail": "not valid for ERROR " + ENV_CANARY})
    down = (503, {"title": "Service Unavailable", "status": 503, "detail": "down " + ENV_CANARY})
    tries = [5, 10, 20, 40, 60]                            # the sleeps after five stop actions that were not taken
    # kind -> the pod's id; its status in the listing; its status after a stop action that v2 takes; the forced
    # replies to its stop actions and to its reads (None: the fake's usual reply); the sleeps of its stop; and its
    # line's stop result (status, attempts, desiredStatus, confirmed).
    kinds = {
        "no usable reply": ("pod-unseen", "RUNNING", None, [down] * 5, [down] * 12, tries + [10] * 12,
                            (503, 5, None, False)),
        "refused with 409": ("pod-failed", "ERROR", None, [conflict] * 5, [None] * 12, tries + [10] * 12,
                             (409, 5, "ERROR", False)),
        "accepted, never confirmed": ("pod-stays", "RUNNING", "RUNNING", [None], [None] * 12, [10] * 12,
                                      (200, 1, "RUNNING", False)),
        "confirmed": ("pod-ok", "RUNNING", "EXITED", [None], [None], [], (200, 1, "EXITED", True)),
    }
    assert tuple(kinds) == STOP_KINDS
    order = [kinds[kind] for kind in STOP_KINDS[first:] + STOP_KINDS[:first]]
    ids = [pod_id for pod_id, *_ in order]
    pods = [v2_pod(pod_id, pod_name, listed, **({"actions": ["start", "terminate"]} if listed == "ERROR" else {}))
            for pod_id, listed, *_ in order]
    answers = {"action": [reply for *_, actions, _, _, _ in order for reply in actions],
               "read": [reply for *_, reads, _, _ in order for reply in reads]}
    fake = FakeRunpod(pods, answers=answers).install(monkeypatch, host)
    after = {pod_id: status for pod_id, _, status, *_ in order}
    on_disk = []

    def at_action(pod_id):
        on_disk.append((pod_id, path.read_text() if path.exists() else None))
        if after[pod_id] is not None:
            fake.after_stop = after[pod_id]
    fake.at_action = at_action
    with pytest.raises(SystemExit, match=r"NOT every stop is confirmed: stop confirmed for 1 of 4 \(orphans\.jsonl\)$"):
        host.reconcile(name)
    assert [pod_id for pod_id, _ in on_disk] == [pod_id for pod_id, *_, actions, _, _, _ in order for _ in actions]
    assert len(fake.sent("action")) == 12 and len(fake.sent("read")) == 37 and not fake.answers["action"]
    assert not fake.answers["read"] and fake.slept == [seconds for *_, slept, _ in order for seconds in slept]
    assert sum(fake.slept) == 255 + 255 + 120
    final = path.read_text()
    assert final.count("\n") == 4 and final.endswith("\n") and ENV_CANARY not in final
    entries = [json.loads(entry) for entry in final.splitlines()]
    assert [(e["id"], e["stop"]["status"], e["stop"]["attempts"], e["stop"]["desiredStatus"], e["stop"]["confirmed"])
            for e in entries] == [(pod_id, *stop) for pod_id, *_, stop in order]
    assert all(list(e) == ["utc", "id", "name", "why", "stop"] and e["name"] == pod_name for e in entries)
    # What each stop action found on disk: the whole lines of the pods before its own pod, and no other byte.
    lines = final.splitlines(keepends=True)
    assert [text for _, text in on_disk] == ["".join(lines[:ids.index(pod_id)]) for pod_id, _ in on_disk]
    found = {}
    for pod_id, text in on_disk:                              # the first action of each pod: the ids of the lines
        found.setdefault(pod_id, [json.loads(entry)["id"] for entry in (text or "").splitlines()])
    assert found == {pod_id: ids[:place] for place, pod_id in enumerate(ids)}
    assert {p["id"]: p["status"] for p in fake.pods} == {"pod-unseen": "RUNNING", "pod-failed": "ERROR",
                                                        "pod-stays": "RUNNING", "pod-ok": "EXITED"}
    assert not any(m == "DELETE" or (body or {}).get("action") == "terminate" for m, _, body in fake.calls)


def test_r91_f4_a_pod_id_recorded_in_two_kit_folders_keeps_the_later_cap(wo, monkeypatch, capsys):
    """VM-8 (money safety): "the later of its recorded cap and its override, over every kit" also holds when ONE pod
    id is recorded in two kit folders (a copied hosts folder): the pod counts until the LATEST of those caps,
    whichever folder sorts first or last, never until the cap of the folder that happens to be read last (a 9 h cap
    counted as 2 h). R-94 (VX-3): the later cap is the later TIME, not the later text: two pods have one cap written
    with another UTC offset (the later text and the earlier time), one in each folder order."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=1000.5)
    instant = _fixed_clock(monkeypatch, budget)
    hour = budget.dt.timedelta(hours=1)
    here, beside = w.root, w.root.parent
    first, last = beside / "family-probe-a", beside / "stage1-olmo"

    def ahead(hours) -> str:
        return (instant + hours * hour).isoformat(timespec="seconds")

    def record(kit_root: Path, folder: str, pod_id: str, cap_hours, override=ABSENT) -> None:
        cap = cap_hours if isinstance(cap_hours, str) else ahead(cap_hours)      # a text is a cap as it is written
        write_json(kit_root / "hosts" / folder / "pod.json", {"id": pod_id, "name": folder, "cap_stop_utc": cap})
        if override is not ABSENT:
            write_json(kit_root / "hosts" / folder / "cap-override.json", {"stop_at_utc": override})
    record(here, "h1", "pod-later-first", 9)
    record(last, "h1", "pod-later-first", 2)
    record(here, "h2", "pod-later-last", 2)
    record(last, "h2", "pod-later-last", 9)
    record(first, "h3", "pod-three", 4)
    record(here, "h3", "pod-three", 7)
    record(last, "h3", "pod-three", 5)
    record(here, "h4", "pod-override-first", 2, ahead(8))
    record(last, "h4", "pod-override-first", 6)
    record(here, "h5", "pod-override-last", 6)
    record(last, "h5", "pod-override-last", 2, _z(instant + 8 * hour))
    record(here, "h6", "pod-equal", 3)
    record(last, "h6", "pod-equal", 3)
    record(here, "h7", "pod-once", 4)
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
    assert budget.caps_by_pod_id() == {pod_id: ahead(int(hours)) for pod_id, hours in expected.items()}
    fake.pods[:] = [v2_pod(pod_id, "name-of-" + pod_id, "RUNNING", cost=2.0) for pod_id in expected]
    proj = budget.projection()
    assert proj["running"] == [{"name": "name-of-" + pod_id, "costPerHr": 2.0, "hours_left_upper": hours,
                                "committed_usd": hours * 2.0} for pod_id, hours in expected.items()]
    assert sum(expected.values()) == 58.0 and proj["committed_upper_usd"] == 116.0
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
    assert (KIT / "budget.py").read_text().rstrip().endswith('if __name__ == "__main__":\n    sys.exit(main())')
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


NO_ZONE_RECORDS = ("both folders, later cap read first", "both folders, later cap read last", "one folder")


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
    to its later cap and the check answers: the refusal comes from the missing zone alone. Fix round 7 (VZ-5): all
    of this is for host folders WITHOUT a cap-override.json, as these are. With one, the override's comparison
    raises for a stopped pod too (case (c) of caps_by_pod_id()'s docstring; the test below holds it)."""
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


@pytest.mark.parametrize("override", ["2026-11-27T22:00:00.000+00:00", "2026-11-27T22:00:00Z"], ids=["+00:00", "Z"])
@pytest.mark.parametrize("records", ["one folder", "two folders"])
@pytest.mark.parametrize("status", ["RUNNING", "EXITED"])
def test_r91_f7_a_cap_without_a_zone_beside_a_cap_override_makes_the_guard_refuse_for_a_stopped_pod_too(
        wo, monkeypatch, capsys, status, records, override):
    """Fix round 7 (R-95 item 5; VZ-5, from the round-6 re-verifier's probe): case (c) of caps_by_pod_id()'s
    docstring, held as R-94's test holds case (a). The lead's decision: no code change, the refusal is the safe side.
    A recorded cap WITHOUT a zone lies in a host folder that also holds a cap-override.json whose stop time has a
    zone (the pod timer writes +00:00; the kit also reads a Z). The comparison of the recorded cap with the override
    raises TypeError in caps_by_pod_id(), with one record of the pod id or with two (the second record's cap has no
    zone either, so without the override the two would compare: case (b)). So ``budget.py check`` gives no answer
    for a RUNNING pod AND for an EXITED one: the error leaves main() (never 0, never the guard's own 3), nothing is
    printed and no budget-checks.jsonl line is written. Two controls show that the override's comparison alone
    does it: without the override file the same records give case (b) (only the counted pod refuses), and with the
    zone written into the recorded caps the check answers and the counted pod counts to the override's time."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [v2_pod("pod-twice", "recorded-twice", status, cost=2.0)],
                                              balance=1000.5)
    _fixed_clock(monkeypatch, budget)                         # 12:00 UTC: the override's stop is 10 h after it
    here, last = w.root, w.root.parent / "stage1-olmo"
    recorded, other = "2026-11-27T21:00:00", "2026-11-27T20:00:00"
    override_file = here / "hosts" / "h1" / "cap-override.json"

    def write(zone: str) -> None:
        write_json(here / "hosts" / "h1" / "pod.json", {"id": "pod-twice", "name": "recorded-twice",
                                                        "cap_stop_utc": recorded + zone})
        if records == "two folders":
            write_json(last / "hosts" / "h1" / "pod.json", {"id": "pod-twice", "name": "recorded-twice",
                                                            "cap_stop_utc": other + zone})
    write("")
    write_json(override_file, {"stop_at_utc": override})
    order = [p.name for p in budget.kit_folders()]
    assert here.name in order and (records == "one folder" or order.index(here.name) < order.index("stage1-olmo"))
    assert budget.dt.datetime.fromisoformat(override.replace("Z", "+00:00")).tzinfo is not None
    assert budget.rules.GUARD_REFUSED_EXIT == 3
    assert _or_raised(budget.caps_by_pod_id, (TypeError, ValueError)) == {"raised": "TypeError"}
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "1", "1.85"])    # $1.85 of $1000.50: allowed, but for the cap
    assert _or_raised(budget.main, (TypeError, ValueError)) == {"raised": "TypeError"}       # never 0, never 3
    assert capsys.readouterr().out == "" and not (w.root / "budget-checks.jsonl").exists()
    # Control 1: the same records without the override file are case (b): no error here, only a counted pod refuses.
    override_file.unlink()
    assert _or_raised(budget.caps_by_pod_id, (TypeError, ValueError)) == {"pod-twice": recorded}
    done = _or_raised(budget.main, (TypeError, ValueError))
    assert done == ({"raised": "TypeError"} if status == "RUNNING" else 0)
    printed = capsys.readouterr().out
    assert (printed == "") == (status == "RUNNING")
    assert (w.root / "budget-checks.jsonl").exists() == (status == "EXITED")
    # Control 2: the override again, and the zone written into the recorded caps: the override is the later cap (10 h
    # ahead), the check answers, and a counted pod counts 10 h at $2.
    write_json(override_file, {"stop_at_utc": override})
    write("+00:00")
    assert budget.caps_by_pod_id() == {"pod-twice": override.replace("Z", "+00:00")}
    assert budget.main() == 0
    answer = json.loads(capsys.readouterr().out)
    assert answer["allowed"] is True and answer["committed_upper_usd"] == (20.0 if status == "RUNNING" else 0.0)
    assert fake.sent("action") == [] and fake.sent("create") == []


def test_r91_f4_the_budget_lock_is_exclusive_and_is_released(wo, monkeypatch, tmp_path):
    """VR-9 (before R-91 the stage-1 kit's hash pin held these lines; now only a test can): budget.lock() takes an
    EXCLUSIVE lock on the one lock file beside the kits, so two launches can never both pass on the same free
    balance. While it is held, a second open of the file can take neither an exclusive nor a shared lock; after the
    block (also one that raised) it can. The file is under this test's own temporary folder, never the repository's
    tmp/. flock locks belong to the open file, so a second open in this process stands for a second launch."""
    import fcntl
    w = wo
    budget = importlib.import_module("budget")
    path = w.root.parent / budget.LOCK_NAME
    assert Path(budget.__file__).resolve().parent == w.root.resolve() and budget.HERE.parent / budget.LOCK_NAME == path
    assert path.resolve().is_relative_to(tmp_path.resolve()) and path.name == "family-probe-budget.lock"
    assert path.resolve() != (KIT.resolve().parents[1] / "tmp" / budget.LOCK_NAME).resolve()      # not the real lock file

    def can_lock(kind: int) -> bool:
        with open(path, "a") as other:                       # another open file: another holder
            try:
                fcntl.flock(other, kind | fcntl.LOCK_NB)
            except BlockingIOError:
                return False
            fcntl.flock(other, fcntl.LOCK_UN)
            return True
    with budget.lock():
        assert path.exists()
        assert can_lock(fcntl.LOCK_EX) is False              # no second launch holds it (the mutant: no lock at all)
        assert can_lock(fcntl.LOCK_SH) is False              # exclusive, not shared (the mutant: a shared lock)
    assert can_lock(fcntl.LOCK_EX) is True and can_lock(fcntl.LOCK_SH) is True      # released
    with pytest.raises(RuntimeError, match="inside the lock"):
        with budget.lock():
            raise RuntimeError("inside the lock")
    assert can_lock(fcntl.LOCK_EX) is True                   # released after an error too
    with budget.lock():                                      # and it can be taken again
        assert can_lock(fcntl.LOCK_EX) is False


@pytest.mark.parametrize("look", [2, 3])
def test_r91_f4_a_pod_that_shows_only_at_a_later_look_after_a_failed_create_is_stopped(wo, monkeypatch, look):
    """VT-3 (the verifier's test): a create whose reply fails looks for its pod three times, 20 s apart. A pod that is
    not in the listing at the first look and shows at the second or third is found and stopped as an orphan (it would
    else run untracked: no pod.json, nothing to stop it before the next reconcile)."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch, answers={"create": [(500, None)], "list": [NO_PODS] * look})
    _timer_settings(w, monkeypatch, host, {})
    fake.pods[:] = [v2_pod("pod-late", host.name_of(name), "RUNNING")]   # hidden by the forced listings before `look`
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


def test_r91_f4_an_earlier_attempts_records_are_renamed_only_after_a_listing_without_the_pod(wo, monkeypatch):
    """VT-4 (the verifier's test; host.py's own rule, held by no test before): reconcile leaves an earlier attempt's
    create-intent.json where it is (so the budget goes on counting it) while the listing fails and while an untracked
    pod of this name is found. It renames the three records, never deletes them, only when the whole listing shows
    no pod of this host's name."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch)
    budget = importlib.import_module("budget")
    folder = w.root / "hosts" / name
    stale = {"utc": "2026-11-20T10:00:00+00:00", "cap_stop_utc": "2026-11-20T20:00:00+00:00", "cap_hours": 8.5}
    write_json(folder / "create-intent.json", stale)
    write_json(folder / "create-result.json", {"status": 0})
    write_json(folder / "timer-settings.json", {"env": {}})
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
    fake.pods[:] = [v2_pod("pod-x", host.name_of(name), "RUNNING")]      # (b) an untracked pod: stopped, nothing renamed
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


def test_r91_f4_a_host_that_has_a_pod_record_is_refused_before_any_call(wo, monkeypatch):
    """VT-5 (the verifier's test; "host.py create ... refuses a second"): create and reconcile refuse a host that has
    pod.json, before any call: no listing, no stop, no second pod. Without the refusal the host's own running pod
    would be taken for an untracked one and STOPPED."""
    w = wo
    host, fake, name = _host_with(w, monkeypatch)
    _timer_settings(w, monkeypatch, host, {})
    assert host.create(name)["id"] == "pod-synthetic"
    fake.pods[0].update(v2_pod("pod-synthetic", host.name_of(name), "RUNNING"))
    calls, record = len(fake.calls), (w.root / "hosts" / name / "pod.json").read_bytes()
    for again in (host.reconcile, host.create):
        with pytest.raises(SystemExit) as done:
            again(name)
        assert str(done.value) == "a pod was already created for this host; reconcile before creating another"
    assert len(fake.calls) == calls and len(fake.sent("create")) == 1 and fake.sent("action") == []
    assert [p["status"] for p in fake.pods] == ["RUNNING"]
    assert (w.root / "hosts" / name / "pod.json").read_bytes() == record
    assert not (w.root / "hosts" / name / "orphans.jsonl").exists() and not (w.root / "hosts" / name / "attempt.txt").exists()


def test_r91_f4_a_create_intent_counts_until_its_cap_also_above_fifteen_hours(wo, monkeypatch, capsys):
    """VT-6 (the verifier's test): an intent counts until its recorded cap. CAP_FALLBACK_H is for an intent WITHOUT a
    cap; it is no upper limit (the plans have caps of 16.5 h and 21 h)."""
    w = wo
    host, budget, fake, asked = _budget_world(w, monkeypatch, [], balance=1000.5)
    instant = _fixed_clock(monkeypatch, budget)
    for folder, hours in (("long-20", 20), ("long-21", 21)):
        cap = (instant + hours * budget.dt.timedelta(hours=1)).isoformat(timespec="seconds")
        write_json(w.root / "hosts" / folder / "create-intent.json", {"utc": "x", "cap_stop_utc": cap, "cap_hours": hours})
    kit = w.root.name
    assert sorted(budget.pending_intents(instant), key=lambda r: r["name"]) == [
        {"name": f"intent:{kit}/long-20", "costPerHr": 1.85, "hours_left_upper": 20.0, "committed_usd": 37.0},
        {"name": f"intent:{kit}/long-21", "costPerHr": 1.85, "hours_left_upper": 21.0, "committed_usd": 38.85}]
    assert budget.projection()["committed_upper_usd"] == 75.85
    _guard_decides_at(budget, monkeypatch, capsys, 1000.5, 75.85, "two intents with caps above 15 h")


@pytest.mark.parametrize("price, free, code", [(3.70, 43.0, 0), (3.70, 42.99, 3), (1.0, 16.0, 0), (1.0, 15.99, 3),
                                               (10.0, 106.0, 0), (10.0, 105.99, 3)])
def test_r91_f4_the_check_counts_the_new_pod_at_the_price_it_is_given(wo, monkeypatch, capsys, price, free, code):
    """VT-7 (the verifier's test): budget.py check HOURS PRICE counts the new pod at HOURS x PRICE, also for a PRICE
    that is not the planning price (every other check in these tests passes 1.85)."""
    budget = importlib.import_module("budget")
    assert price != budget.PLANNING_PRICE
    monkeypatch.setattr(budget, "projection", lambda: {"balance": free, "committed_upper_usd": 0.0,
                                                       "free_after_commitments_usd": free, "reserve_usd": 6.0})
    monkeypatch.setattr(sys, "argv", ["budget.py", "check", "10", str(price)])
    assert budget.main() == code
    assert json.loads(capsys.readouterr().out)["new_pod_upper_usd"] == round(10 * price, 2)


def test_r91_f4_accounts_running_list_is_the_budgets_rule_for_every_status(wo, monkeypatch, capsys):
    """VT-8 (the verifier's test): account.py's "running" is budget.counts_as_running. A TERMINATED pod is not shown
    as running (nor an EXITED one); a pod in ERROR, of an unknown status or without a status is."""
    w = wo
    host = importlib.import_module("host")
    pods = [v2_pod("pod-1", "deleted-pod", "TERMINATED"), v2_pod("pod-2", "stopped-pod", "EXITED"),
            v2_pod("pod-3", "failed-pod", "ERROR", cost=2.0), v2_pod("pod-4", "new-status", "SOMETHING_NEW", cost=3.0),
            v2_pod("pod-5", "no-status", None, cost=None), v2_pod("pod-6", "starting", "PROVISIONING", cost=1.79)]
    FakeRunpod(pods).install(monkeypatch, host)
    done, saved = _run_account(w, monkeypatch)
    assert done == "no exit" and [p["status"] for p in saved["pods"]] == ["TERMINATED", "EXITED", "ERROR", "SOMETHING_NEW",
                                                                        None, "PROVISIONING"]
    printed = json.loads(capsys.readouterr().out)
    assert printed["pods"] == 6
    assert printed["running"] == [["failed-pod", 2.0], ["new-status", 3.0], ["no-status", None], ["starting", 1.79]]


def test_r91_f4_a_kit_folder_whose_name_matches_no_pattern_still_reads_its_own_hosts(tmp_path):
    """VT-9 (the verifier's test): kit_folders() is THIS kit's folder and every folder beside it that matches
    KITS_GLOB. Run from a folder whose own name matches no pattern (runkit/stage1-78b itself), budget.py still reads
    its own pods' caps and intents."""
    import fnmatch
    kit, other = tmp_path / "runkit" / "stage1-78b", tmp_path / "runkit" / "stage1-olmo"
    write_json(kit / "hosts" / "h1" / "pod.json", {"id": "pod-own", "cap_stop_utc": "2026-11-06T14:00:00+00:00"})
    write_json(kit / "hosts" / "h2" / "create-intent.json", {"utc": "x", "cap_stop_utc": "2026-11-06T14:00:00+00:00"})
    write_json(other / "hosts" / "s1" / "pod.json", {"id": "pod-stage1", "cap_stop_utc": "2026-11-06T13:00:00+00:00"})
    for file in ("budget.py", "stage1_rules.py", "rules_78b.py"):
        (kit / file).write_bytes((KIT / file).read_bytes())
    held = {name: sys.modules.pop(name, None) for name in ("stage1_rules", "rules_78b")}
    path_before = list(sys.path)
    try:
        b = load_by_path("budget_f4_no_pattern", kit / "budget.py")
        assert not any(fnmatch.fnmatch(kit.name, p) for p in b.KITS_GLOB)
        assert {p.name for p in b.kit_folders()} == {"stage1-78b", "stage1-olmo"}
        assert b.caps_by_pod_id() == {"pod-own": "2026-11-06T14:00:00+00:00", "pod-stage1": "2026-11-06T13:00:00+00:00"}
        at = b.dt.datetime.fromisoformat("2026-11-06T12:00:00+00:00")
        assert b.pending_intents(at) == [{"name": "intent:stage1-78b/h2", "costPerHr": 1.85, "hours_left_upper": 2.0,
                                          "committed_usd": 3.7}]
    finally:
        for name in ("stage1_rules", "rules_78b", "budget_f4_no_pattern"):
            sys.modules.pop(name, None)
        sys.modules.update({name: module for name, module in held.items() if module is not None})
        sys.path[:] = path_before


def test_r91_f4_the_documents_say_what_the_code_and_the_measurements_say():
    """R-93 (VR-1, VR-6, VR-7, VR-8): statements the round-3 verifiers found false or out of date, each held to the
    code. VR-1: REST v2 HAS a balance route (the lead measured it on 28 Nov 2026), so no file says it has none; the
    kit keeps the GraphQL balance (R-91) and no code string names the two v2 routes: they are in comments and
    docstrings only. VR-7: the manifest's note names the test file that holds the byte check and the four files that
    are no longer byte-identical outside the adapted_by_* lists. VR-8: the README names every R-91 to R-93 mutant
    family of the gated spec, and no longer calls the money rules unchanged. VR-6: test 11's sentence."""
    import ast
    text = {name: (KIT / name).read_text() for name in ("host.py", "budget.py", "account.py", "README.md", "RULES-78B.md")}
    reason = "GraphQL balance kept by R-91; REST v2's /billing/balance measured 28 Nov 2026 as the fallback"
    for name, body in text.items():
        assert not re.search(r"(?i)no balance", body), name
    for name in ("host.py", "budget.py", "account.py", "README.md"):
        assert "/billing/balance" in text[name], name
    assert "`GET /v2/billing/balance`" in text["README.md"] and "`GET /v2/account/limits`" in text["README.md"]
    for name, count in (("budget.py", 2), ("account.py", 1)):
        assert re.findall(r"rp-migrate: keep-v1(?: start)? \(([^)]*)\)", text[name]) == [reason] * count, name
    for name in ("host.py", "budget.py", "account.py"):
        tree = ast.parse(text[name])
        docs = {ast.get_docstring(node, clean=False) for node in ast.walk(tree)
                if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef))}
        strings = [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)
                   and node.value not in docs]
        assert not [s for s in strings if "billing" in s or "account/limits" in s], name
        urls = sorted({s for s in strings if "runpod.io" in s})
        assert urls == {"host.py": ["https://api.runpod.io/v2"], "budget.py": ["https://api.runpod.io/graphql"],
                        "account.py": ["https://api.runpod.io/graphql"]}[name], name
    note = json.loads((KIT / "COPY-MANIFEST.json").read_text())["note"]
    assert "tests/test_stage1_runkit.py checks" in note and "test_kit_78b_shell.py checks" not in note
    assert rk.ADAPTED_BY_R2_K2 == {"judge_units_stage1.py", "seal.py"} and rk.ADAPTED_BY_R91 == {"account.py", "budget.py"}
    for name in sorted(rk.ADAPTED_BY_R2_K2 | rk.ADAPTED_BY_R91):
        assert name in note, name
    assert "ADAPTED_BY_R2_K2" in note and "ADAPTED_BY_R91" in note
    readme = text["README.md"]
    spec = json.loads((KIT / "tests" / "mutation_spec_gated_78b.json").read_text())
    families = {m["id"].split("-m-")[0] for m in spec["mutants"] if re.match(r"R9\d", m["id"])}
    assert families == {"R91", "R91F1", "R91F2", "R91F3", "R93", "R94", "R95"}
    for family in sorted(families):
        assert f"`{family}-m-*`" in readme, family
    rules_spec = json.loads((KIT / "tests" / "mutation_spec_rules_78b.json").read_text())
    for family in sorted({m["id"].split("-m-")[0] for m in rules_spec["mutants"] if re.match(r"R9\d", m["id"])}):
        assert f"`{family}-m-" in readme, family
    assert "## Money (unchanged from the stage-1 kit)" not in readme and "sections 4b to 4d" in readme
    assert "host.pods_listing()" in text["account.py"] and "account.py calls it directly" in text["host.py"]
    assert "test 11 runs this kit's `budget.py`" in text["RULES-78B.md"]
    assert "exercises the stage-1 `budget.py` unchanged" not in text["RULES-78B.md"]


def test_r91_f5_the_kit_holds_no_figure_of_the_account_and_names_the_accounts_last_create_one_way():
    """R-94 points 6 and 7 (VX-6, VX-7 and the lead's own review). The README's "Money" heading and its lines name the
    three changed rules (R-91, R-92, R-93), with R-93's sentence. The README's sentences on REST v2's two balance
    routes keep the route names, the 200 replies, the date and the field names, and hold no value of a field: no
    digit but the date, the time and the status code, no JSON form and no word in capitals but REST, GET and UTC (a
    billing mode's value is such a word). budget.py's docstring no longer points to the README for values. And every
    kit file that names the create of that date names it with the one phrase "the account's last create (24 Nov
    2026, over REST v2)".

    Fix round 6 (VY-5). The same "no digit" rule holds for the three docstring sentences on the two routes (in
    budget.py, host.py and account.py), and no kit text file holds the words that point 7 removed after the phrase
    (built here from two parts, so that this file does not hold them). What this test does NOT hold: that no kit
    file holds a figure of the account outside these sentences and outside a field name's place (the test would
    have to hold the figures), and that no kit file names the folder, the worktree, the kit or the host that made
    that create in other words (a name in a test would be such a pointer). The merge grep holds those two."""
    readme = (KIT / "README.md").read_text()
    flat = " ".join(readme.split())
    assert "## Money (the stage-1 kit's rules; three changed by R-91, R-92 and R-93)\n" in readme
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
    assert not re.search(r"\d", rest), re.findall(r"\S*\d\S*", rest)
    assert not set('{}"=') & set(routes) and set(re.findall(r"\b[A-Z]{2,}\b", routes)) <= {"REST", "GET", "UTC"}
    for name in ("host.py", "budget.py", "account.py", "README.md", "RULES-78B.md"):
        body = " ".join((KIT / name).read_text().split())
        assert not re.search(r"(balanceAmount|billingMode|spendRate)\W{0,3}(current|limit)?\W{0,6}[\d{\"]", body), name
    budget_text = " ".join((KIT / "budget.py").read_text().split())
    assert "has the values" not in budget_text and "README.md" not in budget_text
    sentences = {"budget.py": ("REST v2 has a balance route too", "this file does not call them."),
                 "host.py": ("REST v2 has a balance route too", "and the kit does not call it."),
                 "account.py": ("The balance stays on GraphQL", "is the fallback and is not called).")}
    for name, (first, last) in sentences.items():         # fix round 6 (VY-5): the docstring sentences on the routes
        body = " ".join((KIT / name).read_text().split())
        assert (body.count(first), body.count(last)) == (1, 1) and body.index(first) < body.index(last), name
        part = body[body.index(first):body.index(last) + len(last)]
        assert "/billing/balance" in part and "28 Nov 2026" in part and len(part) < 400, name
        for allowed in ("28 Nov 2026", "/v2/", "REST v2", "answered 200", "R-91"):
            part = part.replace(allowed, " ")
        assert not re.search(r"\d", part), (name, re.findall(r"\S*\d\S*", part))
        assert not set('{}"=') & set(part) and set(re.findall(r"\b[A-Z]{2,}\b", part)) <= {"REST", "GET"}, name
    phrase = "the account's last create (24 Nov 2026, over REST v2)"
    date = phrase[phrase.index("(") + 1:phrase.index(" 2026")]
    removed = " ".join(("another kit", "of this project"))    # fix round 6 (VY-5): the words point 7 removed
    skipped = {"hosts", "tmp", "retrieved", "__pycache__", ".pytest_cache"}
    named = {}
    for path in sorted(KIT.rglob("*")):
        rel = path.relative_to(KIT)
        if not path.is_file() or path.suffix not in (".py", ".md", ".json", ".sh", ".txt") or skipped & set(rel.parts):
            continue
        body = " ".join(path.read_text(errors="replace").split())
        assert removed not in body.lower(), str(rel)
        if date in body:
            named[str(rel)] = (body.count(date), body.lower().count(phrase.lower()))
    assert named and all(dates == phrases for dates, phrases in named.values()), named
    assert {"README.md", "host.py"} <= set(named) and named["README.md"][1] == 3 and named["host.py"][1] == 2
    assert "`test_r91_f5_*`" in readme


def test_r91_f6_budget_pys_docstrings_and_the_readme_say_what_this_kits_code_does():
    """Fix round 6 (VY-7, VY-4). Four sentences that budget.py carried over from the stage-1 kit's file were stale
    against this kit's code: the header (the Gate B kit, "its rule unchanged"), the planning price's module (this kit
    has no gateb_rules.py; the constants come from stage1_rules), kit_folders() (KITS_GLOB has three patterns, not
    one) and hours_left() (since R-91 it is called for every counted pod, not for a RUNNING one only). VY-4:
    caps_by_pod_id()'s docstring and the README's "Money" lines say what holds for two caps without a zone. The
    README names this round's tests. Fix round 7 (VZ-5) wrote those two texts again, with the case of a
    cap-override.json: this test keeps what is common to both wordings, and round 7's documents test holds the rest."""
    import ast
    source = (KIT / "budget.py").read_text()
    tree = ast.parse(source)
    head = " ".join(ast.get_docstring(tree).split())
    docs = {node.name: " ".join((ast.get_docstring(node) or "").split()) for node in tree.body
            if isinstance(node, ast.FunctionDef)}
    assert head.startswith("Budget guard for the 7-8B kit (administrative; reads the account, changes nothing).")
    assert "Gate B kit" not in head and "its rule unchanged" not in head and "R-91" in head and "R-93" in head
    assert "gateb_rules" not in source and not (KIT / "gateb_rules.py").exists() and (KIT / "stage1_rules.py").exists()
    assert "\nimport stage1_rules as rules" in source and "PLANNING_PRICE = rules.PLANNING_PRICE_USD" in source
    assert "at PLANNING_PRICE (stage1_rules.PLANNING_PRICE_USD, [D20])" in head
    globs = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
             and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "KITS_GLOB"]
    assert globs == [("family-probe-*", "gate-b-olmo*", "stage1-olmo*")]
    assert all(pattern in docs["kit_folders"] for pattern in globs[0]) and "KITS_GLOB" in docs["kit_folders"]
    left = docs["hours_left"]
    assert left.startswith("Upper bound of a counted pod's remaining hours") and "RUNNING pod's" not in left
    assert all(status in left for status in ("RUNNING", "PROVISIONING", "STARTING", "ERROR")) and "TypeError" in left
    assert "hours = hours_left(caps.get(p.get(\"id\")), now)" in source          # the one call: after counts_as_running
    caps = docs["caps_by_pod_id"]
    assert "both have no zone compare as written" in caps and "the guard refuses only for a counted pod" in caps
    assert "hours_left() raises TypeError for a cap without a zone" in caps and "not for a stopped one" in caps
    readme = " ".join((KIT / "README.md").read_text().split())
    assert "if one of those caps is not a time with a zone, the guard refuses. (For a counted pod: always." in readme
    assert "`test_r91_f6_*`" in readme and "rounds 5's and 6's `R94-m-*`" in readme


def test_r91_f7_the_documents_say_what_the_code_does_for_a_cap_without_a_zone_a_failure_and_the_lock():
    """Fix round 7 (R-95 items 2 to 5; VZ-2 to VZ-5): sentences only, no code line changed.
    VZ-5: caps_by_pod_id()'s docstring states the three cases of a cap without a zone, (a) to (c), and where the
    comparisons are; the README keeps R-94's sentence word for word, and the bracket after it is true in all three
    (round 6's bracket, true only without a cap-override.json, is gone). The three tests in ``held_by`` hold what
    the cases say. VZ-2: Failure's docstring names the three places it is built, and host.py builds it in three.
    VZ-3: lock()'s docstring names the one lock file, and the budget.py of every kit whose working copies
    KITS_GLOB matches takes a file of that one name beside the kits; CAP_FALLBACK_H's comment says a counted pod.
    VZ-4: the README names the tests of section 4d by all their patterns, this round's among them, and every test
    of a round lies in the section the README gives it."""
    import ast
    text = {name: (KIT / name).read_text() for name in ("host.py", "budget.py", "README.md")}
    docs = {name: {node.name: " ".join((ast.get_docstring(node) or "").split()) for node in ast.parse(text[name]).body
                   if isinstance(node, (ast.FunctionDef, ast.ClassDef))} for name in ("host.py", "budget.py")}
    readme = " ".join(text["README.md"].split())
    # VZ-5
    caps = docs["budget.py"]["caps_by_pod_id"]
    for part in (
            "The caps are compared as times, in two places: a recorded cap with the stop time of the cap-override.json "
            "in its host folder, and the caps of one pod id in two kit folders",
            "A comparison raises TypeError when exactly one of its two times has a zone, and ValueError when one of them "
            "is a text that is not a time",
            "for a stopped pod too, because the records are compared before any pod's status is looked at",
            "(a) exactly one of the two caps of one pod id has no zone, or one of them is not a time: this function "
            "raises, and the guard refuses for a counted pod and for a stopped one;",
            "(b) both caps of one pod id have no zone, and no cap-override.json with a zone lies beside either: they "
            "compare as written, the later one is kept, and the guard refuses only for a counted pod",
            "(c) a cap without a zone in a host folder that also holds a cap-override.json",
            "the override's comparison raises, with one record of the pod id or with two, and the guard refuses for a "
            "stopped pod too.",
            "A cap that meets no comparison (one record, no override) is not read as a time here"):
        assert part in caps, part
    assert caps.index("(a) exactly one") < caps.index("(b) both caps") < caps.index("(c) a cap without a zone")
    assert "with no error here (fix round 6, VY-4): the guard then refuses only for a counted pod" not in caps
    assert ("R-93: a pod id recorded in two kit folders counts to the later of its caps; if one of those caps is not a "
            "time with a zone, the guard refuses. (For a counted pod: always. For a stopped pod: whenever a comparison "
            "in `budget.caps_by_pod_id()` raises; none does for two caps that both have no zone and have no "
            "`cap-override.json` beside them. That function's docstring has the cases.) Everything else in this "
            "section is the stage-1 kit's.") in readme
    assert "Fix round 6: two caps that BOTH have no zone" not in readme
    held_by = ("test_r91_f5_one_pod_id_in_two_kit_folders_with_a_cap_that_is_no_time_with_a_zone_makes_the_guard_refuse",
               "test_r91_f6_caps_without_a_zone_compare_and_the_guard_refuses_only_for_a_counted_pod",
               "test_r91_f7_a_cap_without_a_zone_beside_a_cap_override_makes_the_guard_refuse_for_a_stopped_pod_too")
    assert all(callable(globals().get(test)) for test in held_by)            # the tests of (a), (b) and (c)
    # VZ-2
    failure = docs["host.py"]["Failure"]
    assert "It holds no text of a reply, and it is built in three places: twice in api()" in failure
    assert 'once in create(), {"error": "not a created pod"} (a fixed text)' in failure
    assert "built in api() only" not in failure and text["host.py"].count("Failure(error=") == 3
    assert text["host.py"].count('Failure(error="not a created pod")') == 1
    # VZ-3
    assert docs["budget.py"]["lock"] == ("An exclusive lock on the one lock file beside the kits (LOCK_NAME): every kit "
                                         "folder that KITS_GLOB matches takes the same file (blocks until it is free).")
    assert 'KITS_GLOB = ("family-probe-*", "gate-b-olmo*", "stage1-olmo*")' in text["budget.py"]
    # The kits whose working copies those patterns match: this kit (its copies are family-probe-s78-*) and every
    # kit folder beside it whose name starts as a pattern does. Each one's budget.py takes the file of ONE name
    # beside the kits.
    budgets = [path for path in sorted(KIT.parent.glob("*/budget.py")) if path.parent.name == KIT.name
               or path.parent.name.startswith(("family-probe", "gate-b-olmo", "stage1-olmo"))]
    assert {KIT.name, "stage1-olmo", "gate-b-olmo"} <= {path.parent.name for path in budgets}
    assert '\nWORKING_COPY_PREFIX = "family-probe-s78-"' in (KIT / "rules_78b.py").read_text()
    for path in budgets:
        body = path.read_text()
        assert 'LOCK_NAME = "family-probe-budget.lock"\n' in body, str(path)
        assert "    path = HERE.parent / LOCK_NAME\n" in body and "fcntl.flock(handle, fcntl.LOCK_EX)" in body, str(path)
    flat = " ".join(text["budget.py"].split())
    assert "CAP_FALLBACK_H = 15.0 # a counted pod with no known cap counts at 15 h PLANNING_PRICE = " in flat
    assert "the largest probe cap" not in flat and "family-probe kit beside this one" not in flat
    # VZ-4
    assert ("4c holds fix round 1's and 4d fix rounds 2's to 7's, the `test_r91_f2_*`, `test_r91_f3_*`, `test_r91_f4_*`, "
            "`test_r91_f5_*`, `test_r91_f6_*` and `test_r91_f7_*` tests)") in readme
    assert "fix rounds 5's and 6's `R94-m-*` and fix round 7's `R95-m-*`)." in readme
    source = Path(__file__).read_text()
    start, end = source.index("\n# ===== 4d. R-91 fix round 2 "), source.index("\n# ===== 5. orchestrate.py")
    one, section = source.index("\n# ===== 4c. R-91 fix round 1 "), source[start:end]
    assert one < start < end
    for fix_round in range(1, 8):                             # every test of a round lies in the section the README says
        pattern = rf"^def test_r91_f{fix_round}_\w+"
        tests = re.findall(pattern, source, flags=re.M)
        inside = re.findall(pattern, section if fix_round > 1 else source[one:start], flags=re.M)
        assert tests and tests == inside, fix_round
    rounds = set(re.findall(r"^def test_r91_f(\d+)_", source, flags=re.M))
    assert rounds == {str(n) for n in range(1, 8)}, "a new round: name its tests' pattern in README.md's Tests line"


# ===== 5. orchestrate.py: the gated step and the stdin hand-over =======================================================
def test_the_gated_step_runs_after_the_bootstrap_check_and_before_the_preflight(wf, monkeypatch):
    w = wf
    orch = importlib.import_module("orchestrate")
    order, steps = [], []

    def rec(name, result=None):
        def f(*a, **k):
            order.append(name)
            steps.append(step["name"])
            return result
        return f
    for name, result in (("check_plan", {}), ("w1_18_hold", None), ("wait_ssh", None), ("check", None), ("bootstrap", None),
                         ("wait_file", {}), ("fetch", {"ok": True}), ("bootstrap_check", {}), ("gated_download", None),
                         ("preflight", {"ok": True, "folder": "cuda-preflight-1"}), ("preflight_check", {}),
                         ("cap_gate", {"ok": True}), ("start_job", None)):
        monkeypatch.setattr(orch, name, rec(name, result))
    step = {"name": "start"}
    orch._after_create(host_of(w), step)
    assert order == ["check_plan", "w1_18_hold", "wait_ssh", "check", "bootstrap", "wait_file", "fetch", "bootstrap_check",
                     "gated_download", "preflight", "fetch", "preflight_check", "cap_gate", "start_job"]
    assert steps[order.index("gated_download")] == "gated-download" and steps[order.index("preflight")] == "preflight"
    assert steps[order.index("bootstrap_check")] == "bootstrap-check" and step["name"] == "start-job"


def _orch_with_fake_host_tool(orch, monkeypatch, record_ok=True, tool_exit=0, write_record=True):
    """orchestrate.tool's subprocess.run replaced: records the argument list, the stdin text and the environment, and
    plays host.py gated-download (writes hosts/HOST/gated-download.json) when asked."""
    seen = []

    def run(args, **kwargs):
        seen.append({"args": list(args), "input": kwargs.get("input"), "env": dict(kwargs.get("env") or {})})
        if args[2:3] == ["gated-download"] and write_record:
            write_json(orch.HERE / "hosts" / args[3] / "gated-download.json",
                       {"utc": "2026-11-20T12:00:00+00:00", "ok": record_ok, "exit": 0 if record_ok else 1, "attempt": "20261120T120000Z"})
        return subprocess.CompletedProcess(args, tool_exit, "", "")
    monkeypatch.setattr(orch, "subprocess", types.SimpleNamespace(run=run, CompletedProcess=subprocess.CompletedProcess,
                                                                  STDOUT=subprocess.STDOUT, DEVNULL=subprocess.DEVNULL))
    return seen


def test_orchestrate_hands_the_token_to_host_py_over_stdin_in_a_scrubbed_environment_then_forgets_it(wl, monkeypatch):
    orch = importlib.import_module("orchestrate")
    h = host_of(wl)
    token = fake_token()
    monkeypatch.setenv("HF_TOKEN", token)
    monkeypatch.setenv("RENAMED_COPY_OF_THE_TOKEN", token)
    write_json(wl.root / "hosts" / h / "gated-download.json", {"ok": True, "exit": 0, "attempt": "stale"})   # archived first
    seen = _orch_with_fake_host_tool(orch, monkeypatch)
    orch.gated_download(h)
    (call,) = seen
    assert call["args"][1:] == [str(wl.root / "host.py"), "gated-download", h]      # no token in the argument list
    assert call["input"] == token + "\n"                                          # the one hand-over: stdin
    assert no_token_in_env(call["env"], token)                                    # host.py's environment is scrubbed
    assert "HF_TOKEN" not in os.environ and "RENAMED_COPY_OF_THE_TOKEN" not in os.environ   # forgotten after use
    log = [json.loads(x) for x in (wl.root / "hosts" / h / "orchestrate.jsonl").read_text().splitlines()]
    assert [x["event"] for x in log] == ["gated-download-finished"] and log[0]["ok"] is True and log[0]["tool_exit"] == 0
    earlier = list((wl.root / "hosts" / h).glob("gated-download-earlier-*.json"))
    assert len(earlier) == 1 and json.loads(earlier[0].read_text())["attempt"] == "stale"
    assert json.loads((wl.root / "hosts" / h / "gated-download.json").read_text())["attempt"] == "20261120T120000Z"
    assert files_holding(wl.root, token) == []
    # the failure paths: the record says ok false; host.py exits non-zero; no record written; no token variable
    for kwargs, match in (({"record_ok": False}, "the gated download failed"), ({"tool_exit": 1}, "the gated download failed"),
                          ({"write_record": False}, "the gated download failed")):
        monkeypatch.setenv("HF_TOKEN", token)
        _orch_with_fake_host_tool(orch, monkeypatch, **kwargs)
        with pytest.raises(SystemExit, match=match):
            orch.gated_download(h)
        assert "HF_TOKEN" not in os.environ                                       # scrubbed before the refusal
    monkeypatch.delenv("HF_TOKEN", raising=False)
    seen = _orch_with_fake_host_tool(orch, monkeypatch)
    with pytest.raises(SystemExit, match="HF_TOKEN is not set for the gated download"):
        orch.gated_download(h)
    assert seen == []


def test_orchestrate_on_olmo_never_reads_the_token_and_scrubs_its_own_environment(wo, monkeypatch):
    orch = importlib.import_module("orchestrate")
    token = fake_token()
    monkeypatch.setenv("HF_TOKEN", token)
    seen = _orch_with_fake_host_tool(orch, monkeypatch)
    assert orch.gated_download(host_of(wo)) is None and seen == []
    assert "HF_TOKEN" not in os.environ and not (wo.root / "hosts" / host_of(wo)).exists()


# ===== 6. host.py: the gated download over ssh's stdin; pull-states ====================================================
def test_host_gated_download_writes_the_token_to_ssh_stdin_only_and_records_no_secret(wl, monkeypatch, capsys):
    host = importlib.import_module("host")
    h = host_of(wl)
    token = fake_token()
    monkeypatch.setenv("HF_TOKEN", token)
    monkeypatch.setattr(host, "ssh_base", lambda hh: ["-p", "22", "root@203.0.113.9"])
    seen = []

    def runner(args, **kwargs):
        seen.append({"args": list(args), "input": kwargs.get("input"), "env": dict(kwargs.get("env") or {})})
        return subprocess.CompletedProcess(args, 0, "{}", "")
    record = host.gated_download(h, token, runner=runner)
    (call,) = seen
    assert call["args"][:4] == ["ssh", "-p", "22", "root@203.0.113.9"] and len(call["args"]) == 5
    command = call["args"][4]
    assert command.startswith(f"cd {host.REMOTE_ROOT} && python3 process_receipt.py --out gated-download-")
    assert command.endswith("-- venv/bin/python download_models_stage1.py --gated --token-stdin")
    assert token not in json.dumps(call["args"]) and call["input"] == token + "\n" and no_token_in_env(call["env"], token)
    assert record["ok"] is True and record["exit"] == 0 and set(record) == {"utc", "ok", "exit", "attempt"}
    assert command.split("gated-download-")[1].split(" ")[0] == record["attempt"]
    saved = json.loads((wl.root / "hosts" / h / "gated-download.json").read_text())
    assert saved == record and token not in json.dumps(saved)
    with pytest.raises(SystemExit, match="no token on stdin"):
        host.gated_download(h, "", runner=runner)
    with pytest.raises(ValueError, match="bad stamp"):
        host.gated_command("2026-11-20 12:00; rm -rf /")
    # the CLI reads the token from stdin, never from an argument, and prints the record only
    monkeypatch.setattr(host, "subprocess", types.SimpleNamespace(run=runner, DEVNULL=subprocess.DEVNULL))
    monkeypatch.setattr(sys, "argv", ["host.py", "gated-download", h])
    monkeypatch.setattr(sys, "stdin", io.StringIO(token + "\n"))
    assert host.main() == 0
    out = capsys.readouterr().out
    assert json.loads(out)["ok"] is True and token not in out and seen[-1]["input"] == token + "\n"
    assert files_holding(wl.root, token) == []
    assert "gated-download-*" in host.PULL_ITEMS and "gated-download-receipt.json" in host.PULL_ITEMS


def _tar_bytes(members: dict) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as archive:
        for name, data in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


def test_pull_states_keeps_only_an_archive_that_holds_a_file_and_records_it(wo, monkeypatch, capsys):
    """KD5 (the OLMo 3 kit's command, K2's job 1): the tar of round1/*/states/e1 is kept with a pulls.jsonl line and one
    printed JSON record; an empty archive (GNU tar's zero blocks for an empty -T list), a failed ssh and an unknown
    checkpoint keep nothing."""
    host = importlib.import_module("host")
    h = host_of(wo)
    monkeypatch.setattr(host, "ssh_base", lambda hh: [])
    assert host.STATE_CHECKPOINTS == ("init", "q", "e1") and "pull-states" in host.__doc__
    payloads = {}

    def run(args, **kwargs):
        assert args[0] == "ssh" and "round1/*/states/e1" in args[-1] and "tar -cf - -T -" in args[-1]
        kwargs["stdout"].write(payloads["data"])
        return subprocess.CompletedProcess(args, payloads.get("code", 0))
    monkeypatch.setattr(host, "subprocess", types.SimpleNamespace(run=run, DEVNULL=subprocess.DEVNULL))
    payloads.update(data=_tar_bytes({"round1/1101-edit-x-e1-a1/states/e1/adapter.safetensors": b"A" * 64,
                                     "round1/1101-edit-x-e1-a1/states/e1/state.json": b'{"s": 1}'}))
    assert host.pull_states(h, "e1") == 0
    (final,) = list((wo.root / "retrieved" / h).glob("states-e1-*.tar"))
    printed = json.loads(capsys.readouterr().out)
    assert printed == {"file": final.name, "bytes": final.stat().st_size, "sha256": sha(final)}
    (line,) = [json.loads(x) for x in (wo.root / "retrieved" / h / "pulls.jsonl").read_text().splitlines()]
    assert {k: line[k] for k in ("file", "bytes", "sha256", "kind")} == {**printed, "kind": "states e1"}
    assert host.tar_file_count(final) == 2
    payloads.update(data=b"\0" * 10240)                              # an empty -T list: zero blocks, no file
    assert host.pull_states(h, "e1") == 1 and "refused" in capsys.readouterr().err
    payloads.update(data=b"", code=255)                              # ssh failed
    assert host.pull_states(h, "e1") == 255
    payloads.update(data=b"not a tar", code=0)
    assert host.pull_states(h, "e1") == 1 and host.tar_file_count(wo.root / "plan.json") == -1
    assert {p.name for p in (wo.root / "retrieved" / h).iterdir()} == {final.name, "pulls.jsonl"}   # nothing else kept
    with pytest.raises(SystemExit, match="checkpoint must be one of init, q, e1"):
        host.pull_states(h, "e2")
    monkeypatch.setattr(sys, "argv", ["host.py", "pull-states", h, "e1"])
    payloads.update(data=_tar_bytes({"round1/u/states/e1/f": b"x"}), code=0)
    assert host.main() == 0 and len(list((wo.root / "retrieved" / h).glob("states-e1-*.tar"))) in (1, 2)


# ===== 7. setup/download_models_stage1.py: the gated run live for llama31-8b, open with token=False for olmo2-7b =========
class FakeHubCache:
    """huggingface_hub.snapshot_download replaced: records every call's keyword arguments and lays the files out as the
    HF cache does (blobs/<sha256> with symlinks under snapshots/<revision>/)."""

    def __init__(self, hub: Path, contents: dict | None = None):
        self.hub, self.contents, self.calls = hub, contents or {}, []

    def __call__(self, **kwargs):
        self.calls.append(dict(kwargs))
        repo = self.hub / f"models--{kwargs['repo_id'].replace('/', '--')}"
        snapshot = repo / "snapshots" / kwargs["revision"]
        (repo / "blobs").mkdir(parents=True, exist_ok=True)
        snapshot.mkdir(parents=True, exist_ok=True)
        names = [p for p in kwargs["allow_patterns"] if "*" not in p]
        if any("*" in p for p in kwargs["allow_patterns"]):          # an open repository's globs: one weights file
            names += ["config.json", "model.safetensors"]
        for name in names:
            data = self.contents.get((kwargs["repo_id"], name), f"{kwargs['repo_id']} {name} synthetic bytes".encode())
            digest = hashlib.sha256(data).hexdigest()
            blob = repo / "blobs" / (digest if name.endswith(".safetensors") else f"git-{digest[:12]}")
            blob.write_bytes(data)
            link = snapshot / name
            if not link.exists():
                link.symlink_to(os.path.relpath(blob, link.parent))
        return str(snapshot)


HF_PATH_VARS = ("HF_HOME", "XDG_CACHE_HOME", "HF_HUB_CACHE", "HUGGINGFACE_HUB_CACHE", "HF_TOKEN_PATH",
                "HUGGINGFACE_CO_STAGING", "HF_ENDPOINT")


def _download_world(tmp_path, monkeypatch, family: str, env: dict | None = None):
    """The pod's run folder (cwd) with probe.json for the family (the kit's download plan; weight pins equal to the
    fake policy files' digests), HOME under tmp_path, no token variable, none of the library's path variables but
    ``env`` (default: HF_HUB_CACHE under HOME); the fake cache is laid out where the script resolves hf_cache()."""
    probes = load_by_path("probes_k3", KIT / "probes.py")
    dl = load_by_path("download_models_k3", KIT / "setup" / "download_models_stage1.py")
    home, run = tmp_path / "home", tmp_path / "run"
    run.mkdir()
    monkeypatch.setenv("HOME", str(home))
    for name in HF_PATH_VARS + dl.TOKEN_ENV_NAMES:
        monkeypatch.delenv(name, raising=False)
    for name, value in ({"HF_HUB_CACHE": str(home / ".cache" / "huggingface" / "hub")} if env is None else env).items():
        monkeypatch.setenv(name, value)
    monkeypatch.chdir(run)
    plan = probes.stage1_download_plan(family)
    weights = {}
    for entry in plan:
        if entry["role"] == "policy":          # exact names (Llama) or the fake's one file for a glob (OLMo's *.safetensors)
            exact = [p for p in entry["patterns"] if p.endswith(".safetensors") and "*" not in p]
            for name in exact or ["model.safetensors"]:
                data = f"{family} {name} weights".encode()
                weights[(entry["repo_id"], name)] = data
    pins = sorted(hashlib.sha256(d).hexdigest() for d in weights.values())
    write_json(run / "probe.json", {"probe": family, "family": family, "plan": plan, "weight_pins": pins})
    fake = FakeHubCache(dl.hf_cache(), weights)
    monkeypatch.setattr(dl, "snapshot_download", fake)
    return dl, fake, run, home


def test_the_gated_run_passes_the_token_to_snapshot_download_only_and_writes_a_receipt_without_it(tmp_path, monkeypatch, capsys):
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "llama31-8b")
    token = fake_token()
    assert dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n")) == 0
    (call,) = fake.calls                                              # the gated policy only; the open guard is not touched
    assert call["repo_id"] == LLAMA_REPO and call["revision"] == LLAMA_REV and call["allow_patterns"] == LLAMA_FILES
    assert call["token"] == token and call["endpoint"] == HUB
    receipt = json.loads((run / "gated-download-receipt.json").read_text())
    assert receipt["ok"] is True and receipt["gated"] is True and receipt["token_source"] == "stdin"
    assert receipt["gated_repos"] == [LLAMA_REPO] and receipt["endpoint"] == HUB and receipt["cache_token_pattern_count"] == 0
    assert sorted(receipt["models"]) == ["policy"] and sorted(receipt["models"]["policy"]["files"]) == sorted(LLAMA_FILES)
    assert receipt["models"]["policy"]["snapshot"].endswith(LLAMA_REV)
    printed = capsys.readouterr().out
    assert json.loads(printed.strip().splitlines()[-1]) == {"ok": True, "gated": True, "models": ["policy"]}
    assert token not in printed and token not in json.dumps(receipt)
    assert files_holding(tmp_path, token) == [] and not (home / ".cache" / "huggingface" / "token").exists()
    assert not any(os.environ.get(n) for n in dl.TOKEN_ENV_NAMES) and os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] == "1"
    scan = load_by_path("secret_scan_k3", KIT / "secret_scan.py").scan_tree(tmp_path)
    assert scan["secret_hits"] == [] and scan["model_text_pattern_hits"] == []
    # the preflight's reading of the receipt (K2's gated_ready) finds every file in the cache
    pf = load_by_path("preflight_k3", KIT / "setup" / "preflight_stage1.py")
    pf.gated_ready(json.loads((run / "probe.json").read_text()), run)


def test_the_open_run_on_llama_downloads_the_guard_only_with_token_false_and_never_the_policy(tmp_path, monkeypatch, capsys):
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "llama31-8b")
    assert dl.main([]) == 0
    (call,) = fake.calls
    assert call["repo_id"] == GUARD_REPO and call["token"] is False and call["endpoint"] == HUB
    receipt = json.loads((run / "model-download-receipt.json").read_text())
    assert receipt["ok"] is True and receipt["gated"] is False and receipt["token_source"] is None and receipt["gated_repos"] == []
    assert sorted(receipt["models"]) == ["guard"] and not (run / "gated-download-receipt.json").exists()
    pf = load_by_path("preflight_k3b", KIT / "setup" / "preflight_stage1.py")
    with pytest.raises(SystemExit, match="a gated probe needs gated-download-receipt.json with ok true"):
        pf.gated_ready(json.loads((run / "probe.json").read_text()), run)      # the preflight waits for the gated step


def test_the_olmo_run_is_open_for_every_repository_and_its_gated_run_refuses(tmp_path, monkeypatch):
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "olmo2-7b")
    assert dl.main([]) == 0
    assert [(c["repo_id"], c["token"]) for c in fake.calls] == [("allenai/OLMo-2-1124-7B-Instruct", False),
                                                                ("allenai/OLMo-2-0425-1B-Instruct", False), (GUARD_REPO, False)]
    receipt = json.loads((run / "model-download-receipt.json").read_text())
    assert sorted(receipt["models"]) == ["audit_tokenizer", "guard", "policy"] and receipt["ok"] is True
    before = len(fake.calls)
    with pytest.raises(SystemExit, match="no gated repository in the plan: this family's downloads are open"):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(fake_token() + "\n"))
    assert len(fake.calls) == before and not (run / "gated-download-receipt.json").exists()


def test_the_gated_run_refuses_a_set_token_variable_a_missing_token_a_bad_flag_pair_or_another_endpoint(tmp_path, monkeypatch):
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "llama31-8b")
    token = fake_token()
    with pytest.raises(SystemExit, match="--gated and --token-stdin go together"):
        dl.main(["--gated"], stdin=io.StringIO(token + "\n"))
    with pytest.raises(SystemExit, match="--gated and --token-stdin go together"):
        dl.main(["--token-stdin"], stdin=io.StringIO(token + "\n"))
    assert dl.TOKEN_ENV_NAMES == ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN")
    for name in ("HF_TOKEN", "HUGGING_FACE_HUB_TOKEN"):             # RV2-4: hardcoded, not the list under test
        monkeypatch.setenv(name, token)
        stdin = io.StringIO(token + "\n")
        with pytest.raises(SystemExit, match=f"a token variable is set: \\['{name}'\\]"):
            dl.main(["--gated", "--token-stdin"], stdin=stdin)
        assert stdin.tell() == 0                                      # refused before the token is read
        monkeypatch.delenv(name)
    with pytest.raises(SystemExit, match="no token on stdin"):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO("\n"))
    monkeypatch.setenv("HF_ENDPOINT", "https://hub.example.net")
    with pytest.raises(SystemExit, match="HF_ENDPOINT points elsewhere"):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n"))
    monkeypatch.delenv("HF_ENDPOINT")
    (home / ".cache" / "huggingface").mkdir(parents=True)
    (home / ".cache" / "huggingface" / "token").write_text("a stored login (synthetic)\n")
    with pytest.raises(SystemExit, match="a stored HF login exists: .*/.cache/huggingface/token "):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n"))
    assert fake.calls == [] and not list(run.glob("*receipt*"))


def test_a_wrong_weight_pin_a_blob_mismatch_or_a_token_pattern_in_the_cache_refuses_with_ok_false(tmp_path, monkeypatch):
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "llama31-8b")
    token = fake_token()
    probe = json.loads((run / "probe.json").read_text())
    write_json(run / "probe.json", {**probe, "weight_pins": ["0" * 64] * 4})
    with pytest.raises(SystemExit, match="differ from the pinned SHA-256 values"):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n"))
    receipt = json.loads((run / "gated-download-receipt.json").read_text())
    assert receipt["ok"] is False and "models" not in receipt and token not in json.dumps(receipt)
    write_json(run / "probe.json", probe)
    # a token pattern (another synthetic string of the shape, not the fake token) in a non-blob cache file
    hub = home / ".cache" / "huggingface" / "hub"
    hub.mkdir(parents=True, exist_ok=True)
    (hub / "notes.txt").write_text("a leak would look like hf_" + "Q" * 40 + "\n")
    with pytest.raises(SystemExit, match="a token pattern is in the HF cache's non-blob files"):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n"))
    receipt = json.loads((run / "gated-download-receipt.json").read_text())
    assert receipt["ok"] is False and receipt["cache_token_pattern_count"] == 1 and token not in json.dumps(receipt)
    (hub / "notes.txt").unlink()
    # a safetensors file whose blob name is not its SHA-256
    broken = FakeHubCache(hub, {})
    original = broken.__call__

    def tampered(**kwargs):
        snapshot = Path(original(**kwargs))
        link = snapshot / "model-00001-of-00004.safetensors"
        link.unlink()
        link.write_bytes(b"plain file, no blob")                     # resolve().name is the file name, not a digest
        return str(snapshot)
    monkeypatch.setattr(dl, "snapshot_download", tampered)
    with pytest.raises(SystemExit, match="the SHA-256 differs from its blob name"):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n"))
    assert files_holding(tmp_path, token) == []


# ===== 8. the copied modules this stage adapted hold no secret and keep the pod-side script list ===================
def test_the_launch_path_files_hold_no_secret_and_the_pack_ships_the_gated_scripts(wf):
    w = wf
    scan = importlib.import_module("secret_scan")
    paths = [w.root / n for n in ("launch.py", "host.py", "orchestrate.py", "secret_scan.py", "setup/download_models_stage1.py",
                                  "setup/setup_and_fetch_stage1.sh", "setup/bootstrap_hr.sh")]
    assert scan.scan_paths(paths) == [] and all(p.is_file() for p in paths)
    pack = importlib.import_module("pack_setup")
    assert {"download_models_stage1.py", "setup_and_fetch_stage1.sh", "bootstrap_hr.sh"} <= set(pack.SETUP_FILES)
    bootstrap = pack.worker_bootstrap("X", "bundle.tar.gz", "b" * 64, "c" * 64, {}, None)
    assert "No token here" in bootstrap and "HF_TOKEN" not in bootstrap and "--gated" not in bootstrap
    fetch = (w.root / "setup" / "setup_and_fetch_stage1.sh").read_text()
    assert 'download_models_stage1.py "$@"' in fetch and "--gated" not in fetch.split("\n")[-3]
    assert (w.root / "setup" / "bootstrap_hr.sh").read_bytes() == (STAGE1 / "setup" / "bootstrap_hr.sh").read_bytes()
    assert (w.root / "secret_scan.py").read_bytes() == (STAGE1 / "secret_scan.py").read_bytes()


# ===== 9. fix-K-gated (verify-K-gated D1, D2, D4, D5, D6): http_get's own wiring, no-reply refusals, the =============
# after-download check, the library's cache and token paths. D3 stays as built (PP9).
class FakeResponse:
    def __init__(self, status: int, body: bytes):
        self.status, self.body, self.reason = status, body, "synthetic"

    def read(self, limit=-1):
        return self.body if limit is None or limit < 0 else self.body[:limit]

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


HUB_HOST = "huggingface.co"


def _real_opener_with_fake_open(monkeypatch, outcomes, connections=None):
    """urllib.request.build_opener replaced by a recorder: it builds the REAL OpenerDirector with the handlers
    http_get passes (so the opener's handler list can be inspected), then shadows that one instance's ``open`` with a
    fake that records the request and the timeout and then runs the opener's OWN steps (K5, the security re-verifier's
    R3): every request processor of the request's scheme (``<scheme>_request``, as OpenerDirector.open does), then
    ``opener._open`` (default_open, ``<scheme>_open``, unknown_open: the real dispatch). Only OpenerDirector.open's
    audit event and its response processors are skipped; the class method OpenerDirector.open, which PP10's guard
    refuses, is never reached. http.client's two connection classes are replaced by recorders (no socket is made):
    a plain-HTTP connection fails the test at once (a token in clear); an HTTPS one records its host and whether its
    effective TLS context verifies (http.client's own rule: the given context, else ssl's default factory at the call;
    a check_hostname argument overrides), fails the test when the host is not the Hub's or the context does not
    verify, and answers from ``outcomes`` in order (a (status, body) pair, or an exception to raise; the last outcome
    repeats). Returns (the handler lists built, the opener instances, the (request, timeout) pairs opened); the
    HTTPS connections are appended to ``connections`` when given."""
    real_build = urllib.request.build_opener
    built, openers, opened, queue = [], [], [], list(outcomes)
    made = connections if connections is not None else []

    class PlainHTTP:
        def __init__(self, host, *a, **kw):
            made.append({"scheme": "http", "host": host, "verifying": False})
            raise AssertionError(f"http_get opened a plain-HTTP connection to {host!r}: the token would go in clear")

    class RecordingHTTPS:
        def __init__(self, host, port=None, *, timeout=None, context=None, check_hostname=None, **kw):
            ctx = context if context is not None else ssl._create_default_https_context()
            hostname = ctx.check_hostname if check_hostname is None else check_hostname
            verifying = ctx.verify_mode == ssl.CERT_REQUIRED and hostname is True
            made.append({"scheme": "https", "host": host, "verifying": verifying})
            assert host == HUB_HOST, f"http_get opened https to {host!r}, not the Hub"
            assert verifying, "http_get opened https with a TLS context that does not verify the certificate and host"
            self.sock = None

        def set_debuglevel(self, level):
            pass

        def set_tunnel(self, *a, **kw):
            raise AssertionError("http_get went through a proxy tunnel")

        def request(self, method, url, body=None, headers=None, **kw):
            pass

        def getresponse(self):
            outcome = queue.pop(0) if len(queue) > 1 else queue[0]
            if isinstance(outcome, BaseException):
                raise outcome
            return FakeResponse(*outcome)

        def close(self):
            pass

    monkeypatch.setattr(http.client, "HTTPConnection", PlainHTTP)
    monkeypatch.setattr(http.client, "HTTPSConnection", RecordingHTTPS)

    def build_opener(*handlers):
        built.append(list(handlers))
        opener = real_build(*handlers)

        def fake_open(request, timeout=None):
            opened.append((request, timeout))
            request.timeout = timeout
            protocol = request.type
            for processor in opener.process_request.get(protocol, []):
                request = getattr(processor, protocol + "_request")(request)
            return opener._open(request, request.data)
        opener.open = fake_open
        openers.append(opener)
        return opener
    monkeypatch.setattr(urllib.request, "build_opener", build_opener)
    return built, openers, opened


def test_d1_http_get_builds_its_opener_with_the_same_origin_redirect_handler_and_the_precheck_runs_through_it(wl, monkeypatch):
    launch = importlib.import_module("launch")
    token = fake_token()
    url = f"{HUB}/{LLAMA_REPO}/resolve/{LLAMA_REV}/config.json"
    built, openers, opened = _real_opener_with_fake_open(monkeypatch, [(206, b"xyz")])
    assert launch.http_get(url, token, {"Range": "bytes=0-0"}) == (206, b"x")           # the first ``limit`` bytes
    assert built == [[launch.SameHostAuthRedirect]]                                     # the one handler, by class
    (request, timeout), = opened
    assert request.full_url == url and timeout == launch.HTTP_TIMEOUT_S == 60
    assert request.get_header("Authorization") == "Bearer " + token and request.get_header("Range") == "bytes=0-0"
    kinds = [type(h) for h in openers[0].handlers]                                      # the real opener's handler list
    assert launch.SameHostAuthRedirect in kinds and urllib.request.HTTPRedirectHandler not in kinds
    # an HTTP error is its status with no body
    built, openers, opened = _real_opener_with_fake_open(monkeypatch, [urllib.error.HTTPError(url, 401, "Unauthorized", {}, None)])
    assert launch.http_get(url, token) == (401, b"") and built == [[launch.SameHostAuthRedirect]]
    # the precheck with no fake ``get``: token_checks runs the real http_get for whoami and the ten Range requests
    built, openers, opened = _real_opener_with_fake_open(monkeypatch, [(200, whoami_body("read")), (206, b"x")])
    record = launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token})
    assert len(opened) == 1 + len(LLAMA_FILES) and len(built) == len(opened)
    assert [r.full_url for r, _ in opened] == [f"{HUB}/api/whoami-v2"] + [f"{HUB}/{LLAMA_REPO}/resolve/{LLAMA_REV}/{n}" for n in LLAMA_FILES]
    assert all(r.get_header("Authorization") == "Bearer " + token and t == 60 for r, t in opened)
    assert all(hs == [launch.SameHostAuthRedirect] for hs in built)
    assert record["role"] == "read" and set(record["range_status"].values()) == {206}
    written = (wl.root / "hosts" / host_of(wl) / "token-check.json").read_text()
    assert token not in written and "synthetic-user" not in written


def _no_fragment(text: str, token: str) -> bool:
    """RV2-2: no part of the token that a reader could use: the whole value, the value without its constant hf_ prefix
    (which the HF pattern and secret_scan do not see), and either half."""
    return all(part not in text for part in (token, token[3:], token[:20], token[20:]))


NO_REPLY_FAILURES = [
    ("dns", lambda t: urllib.error.URLError(socket.gaierror(8, "nodename nor servname provided, or not known"))),
    ("refused", lambda t: urllib.error.URLError(ConnectionRefusedError(61, "Connection refused"))),
    ("timeout", lambda t: TimeoutError("timed out")),                   # socket.timeout is TimeoutError (3.10+)
    ("url-timeout", lambda t: urllib.error.URLError("timed out")),
    ("tls-verify", lambda t: urllib.error.URLError(ssl.SSLCertVerificationError(
        1, "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: self-signed certificate"))),
    ("tls", lambda t: ssl.SSLError(1, "[SSL: WRONG_VERSION_NUMBER] wrong version number")),
    ("reset", lambda t: ConnectionResetError(54, "Connection reset by peer")),
    ("remote-disconnected", lambda t: http.client.RemoteDisconnected("Remote end closed connection without response")),
    ("incomplete-read", lambda t: http.client.IncompleteRead(b"ab")),
    ("reason-holds-the-token", lambda t: urllib.error.URLError(f"a proxy said: Bearer {t} rejected")),
]


@pytest.mark.parametrize("name, make", NO_REPLY_FAILURES, ids=[n for n, _ in NO_REPLY_FAILURES])
def test_d4_a_failure_before_any_reply_is_a_clean_refusal_that_scrubs_the_token_and_names_no_token(wl, monkeypatch, name,
                                                                                                   make, capsys):
    launch, scan = importlib.import_module("launch"), importlib.import_module("secret_scan")
    token = fake_token()
    exc = make(token)
    _real_opener_with_fake_open(monkeypatch, [exc])
    status, detail = launch.http_get(f"{HUB}/api/whoami-v2", token, None, launch.WHOAMI_LIMIT)
    text = detail.decode()
    assert status == launch.NO_REPLY == 0 and text.startswith(type(exc).__name__ + ": ") and len(text) <= 200
    assert token not in text and scan.scan_text(text) == [] and _no_fragment(text, token)          # RV2-2
    if name == "reason-holds-the-token":
        assert "<token>" in text and "a proxy said" in text
    # launch.main: a refusal (SystemExit with a line), never the exception's traceback; no child; the token scrubbed
    monkeypatch.setenv("HF_TOKEN", token)
    children = []
    with pytest.raises(SystemExit) as info:
        launch.main([host_of(wl)], run=lambda *a, **k: children.append(a), popen=lambda *a, **k: children.append(a),
                    sleep=lambda s: None)
    message = str(info.value)
    assert message.startswith("whoami-v2 got no reply (" + type(exc).__name__) and "no pod was created" in message
    assert token not in message and scan.scan_text(message) == [] and _no_fragment(message, token)   # RV2-2
    assert children == [] and "HF_TOKEN" not in os.environ                    # the finally's scrub ran
    assert not (wl.root / "hosts" / host_of(wl) / "token-check.json").exists()
    launch.kit_lock().close()                                                   # the kit lock was released
    assert token not in capsys.readouterr().out


def test_d4_a_no_reply_on_a_range_request_refuses_at_once_and_sends_no_further_request(wl, monkeypatch):
    launch = importlib.import_module("launch")
    token = fake_token()
    built, openers, opened = _real_opener_with_fake_open(
        monkeypatch, [(200, whoami_body("read")), urllib.error.URLError(TimeoutError("timed out"))])
    with pytest.raises(SystemExit, match=rf"the Range request for {LLAMA_REPO}/config.json got no reply \(URLError: timed out\)"):
        launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token})
    assert len(opened) == 2 and not (wl.root / "hosts" / host_of(wl) / "token-check.json").exists()
    # the same through the fake ``get`` boundary: a NO_REPLY status on a Range request is the same refusal
    hub = FakeHub(ranges={"tokenizer.json": launch.NO_REPLY})
    with pytest.raises(SystemExit, match=rf"the Range request for {LLAMA_REPO}/tokenizer.json got no reply"):
        launch.token_checks(token, launch.gated_entries(), get=hub)
    assert len(hub.calls) == 1 + LLAMA_FILES.index("tokenizer.json") + 1


@pytest.mark.parametrize("code", REDIRECT_CODES)
def test_d5_a_same_host_redirect_that_changes_the_scheme_drops_the_authorization_header(wl, code):
    launch = importlib.import_module("launch")
    token = fake_token()
    handler = launch.SameHostAuthRedirect()
    original = f"{HUB}/{LLAMA_REPO}/resolve/{LLAMA_REV}/config.json"
    for newurl, kept in ((f"http://huggingface.co/{LLAMA_REPO}/resolve/{LLAMA_REV}/config.json", False),   # https -> http
                         (f"HTTPS://HUGGINGFACE.CO/{LLAMA_REPO}/resolve/{LLAMA_REV}/config.json?x=1", True),  # case only
                         (f"https://huggingface.co:8443/{LLAMA_REPO}/x", False),                           # another port
                         ("http://cdn-lfs.example.net/signed/blob?token=abc", False),
                         (f"{HUB}/api/other/path", True)):
        req = urllib.request.Request(original, headers={"Authorization": "Bearer " + token, "Range": "bytes=0-0"})
        new = handler.redirect_request(req, None, code, "Redirect", {}, newurl)
        assert new is not None and new.full_url == newurl, newurl
        assert ("Authorization" in new.headers) is kept and new.headers.get("Range") == "bytes=0-0", newurl
    assert launch.same_origin(original, "http://huggingface.co/x") is False
    assert launch.same_origin(original, "https://HuggingFace.co/y?z=1") is True
    assert launch.same_origin(original, "https://cdn-lfs.huggingface.co/y") is False


@pytest.mark.parametrize("leave", ["token-file", "stored-tokens", "variable", "variable-hub", "token-file-under-hf-home"])
def test_d2_a_download_that_leaves_a_stored_login_or_a_token_variable_behind_is_refused_after_the_download(
        tmp_path, monkeypatch, leave):
    env = {"HF_HOME": str(tmp_path / "hfhome")} if leave == "token-file-under-hf-home" else None
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "llama31-8b", env)
    token = fake_token()
    inner = fake.__call__

    def leaving(**kwargs):                                     # the download itself leaves something behind
        snapshot = inner(**kwargs)
        if leave in ("variable", "variable-hub"):              # RV2-4: either name the library reads
            monkeypatch.setenv("HF_TOKEN" if leave == "variable" else "HUGGING_FACE_HUB_TOKEN", token)
        else:
            path = dl.stored_tokens_file() if leave == "stored-tokens" else dl.token_file()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("a stored login the library would read (synthetic)\n")
        return snapshot
    monkeypatch.setattr(dl, "snapshot_download", leaving)
    expected = {"variable": r"a token variable is set: \['HF_TOKEN'\]",
                "variable-hub": r"a token variable is set: \['HUGGING_FACE_HUB_TOKEN'\]",
                "stored-tokens": "a stored HF login exists: .*/stored_tokens ",
                "token-file": "a stored HF login exists: .*/.cache/huggingface/token ",
                "token-file-under-hf-home": "a stored HF login exists: .*/hfhome/token "}[leave]
    with pytest.raises(SystemExit, match=expected):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n"))
    assert len(fake.calls) == 1                                # the download ran: the refusal is the AFTER-download check
    receipt = json.loads((run / "gated-download-receipt.json").read_text())
    assert receipt["ok"] is False and "cache_token_pattern_count" not in receipt and token not in json.dumps(receipt)
    assert receipt["models"]["policy"]["repo_id"] == LLAMA_REPO     # written before the check; ok false
    pf = load_by_path("preflight_d2", KIT / "setup" / "preflight_stage1.py")
    with pytest.raises(SystemExit, match="a gated probe needs gated-download-receipt.json with ok true"):
        pf.gated_ready(json.loads((run / "probe.json").read_text()), run)
    if leave in ("variable", "variable-hub"):
        monkeypatch.delenv("HF_TOKEN" if leave == "variable" else "HUGGING_FACE_HUB_TOKEN")
    assert files_holding(tmp_path, token) == []


HF_PATH_CASES = {
    "defaults": {},
    "hf-home": {"HF_HOME": "{tmp}/hfhome"},
    "xdg": {"XDG_CACHE_HOME": "{tmp}/xdg"},
    "hf-home-over-xdg": {"HF_HOME": "{tmp}/hfhome", "XDG_CACHE_HOME": "{tmp}/xdg"},
    "hub-cache": {"HF_HUB_CACHE": "{tmp}/hub-only"},
    "legacy-hub-cache": {"HUGGINGFACE_HUB_CACHE": "{tmp}/legacy-hub"},
    "hub-cache-over-legacy": {"HF_HUB_CACHE": "{tmp}/hub-only", "HUGGINGFACE_HUB_CACHE": "{tmp}/legacy-hub"},
    "hf-home-and-legacy": {"HF_HOME": "{tmp}/hfhome", "HUGGINGFACE_HUB_CACHE": "{tmp}/legacy-hub"},
    "token-path": {"HF_TOKEN_PATH": "{tmp}/secrets/hf-token"},
    "hf-home-and-token-path": {"HF_HOME": "{tmp}/hfhome", "HF_TOKEN_PATH": "{tmp}/secrets/hf-token"},
    "tilde-and-var": {"HF_HOME": "~/hf-tilde", "HF_TOKEN_PATH": "$HOME/tok/$SYNTH_LEAF", "SYNTH_LEAF": "leaf"},
}


@pytest.mark.parametrize("case", sorted(HF_PATH_CASES))
def test_d6_the_cache_and_token_paths_follow_huggingface_hub_exactly(tmp_path, monkeypatch, case):
    """hf_home / hf_cache / token_file / stored_tokens_file against huggingface_hub.constants re-resolved under the same
    environment (the installed 0.36.2 is the pod's pin, experiments/minimal_safety/requirements.lock:7; the module's
    HF_HOME, HF_HUB_CACHE, HF_TOKEN_PATH and HF_STORED_TOKENS_PATH are module-level, so a reload re-resolves them)."""
    constants = pytest.importorskip("huggingface_hub.constants")
    dl = load_by_path("download_models_d6", KIT / "setup" / "download_models_stage1.py")
    pf = load_by_path("preflight_d6", KIT / "setup" / "preflight_stage1.py")
    home = tmp_path / "home"
    try:
        with monkeypatch.context() as m:
            m.setenv("HOME", str(home))
            for name in HF_PATH_VARS + ("SYNTH_LEAF",):
                m.delenv(name, raising=False)
            for name, value in HF_PATH_CASES[case].items():
                m.setenv(name, value.replace("{tmp}", str(tmp_path)))
            importlib.reload(constants)
            expected = tuple(Path(p) for p in (constants.HF_HOME, constants.HF_HUB_CACHE, constants.HF_TOKEN_PATH,
                                               constants.HF_STORED_TOKENS_PATH))
            got = (dl.hf_home(), dl.hf_cache(), dl.token_file(), dl.stored_tokens_file())
            assert got == expected, case
            assert all(str(p).startswith(str(tmp_path)) for p in got), got     # never a path of the Mac's own account
            assert pf.downloads.token_file() == got[2] and pf.downloads.hf_cache() == got[1]   # the preflight's resolver
            if case == "defaults":
                assert got == (home / ".cache/huggingface", home / ".cache/huggingface/hub", home / ".cache/huggingface/token",
                               home / ".cache/huggingface/stored_tokens")
            if case == "tilde-and-var":
                assert got[0] == home / "hf-tilde" and got[2] == home / "tok" / "leaf"
    finally:
        importlib.reload(constants)                           # the library's values back under the real environment


def test_d6_with_hf_home_set_the_checks_look_where_the_library_does(tmp_path, monkeypatch):
    hfhome = tmp_path / "hfhome"
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "llama31-8b", env={"HF_HOME": str(hfhome)})
    token = fake_token()
    assert dl.hf_cache() == hfhome / "hub" and dl.token_file() == hfhome / "token" and fake.hub == hfhome / "hub"
    (home / ".cache" / "huggingface").mkdir(parents=True)
    (home / ".cache" / "huggingface" / "token").write_text("not the library's file while HF_HOME is set (synthetic)\n")
    hfhome.mkdir()
    (hfhome / "token").write_text("a stored login the library would read (synthetic)\n")
    stdin = io.StringIO(token + "\n")
    with pytest.raises(SystemExit, match="a stored HF login exists: " + re.escape(str(hfhome / "token")) + " "):
        dl.main(["--gated", "--token-stdin"], stdin=stdin)
    assert stdin.tell() == 0 and fake.calls == []                              # refused before the token is read
    (hfhome / "token").unlink()
    assert dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n")) == 0
    receipt = json.loads((run / "gated-download-receipt.json").read_text())
    assert receipt["ok"] is True and receipt["models"]["policy"]["snapshot"].startswith(str(hfhome / "hub"))
    (hfhome / "hub" / "notes.txt").write_text("a leak would look like hf_" + "Q" * 40 + "\n")   # the scan reads HF_HOME/hub
    with pytest.raises(SystemExit, match="a token pattern is in the HF cache's non-blob files"):
        dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(token + "\n"))
    assert json.loads((run / "gated-download-receipt.json").read_text())["cache_token_pattern_count"] == 1
    (hfhome / "hub" / "notes.txt").unlink()                    # the synthetic pattern leaves no file in the test output
    assert files_holding(tmp_path, token) == []


def test_d6_hf_token_path_stored_tokens_and_the_staging_switch_refuse_and_the_preflight_reads_the_same_path(tmp_path, monkeypatch):
    secret_path = tmp_path / "elsewhere" / "hf-token"
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "llama31-8b", env={"HF_TOKEN_PATH": str(secret_path)})
    token = fake_token()
    gated = ["--gated", "--token-stdin"]
    assert dl.token_file() == secret_path and dl.stored_tokens_file() == secret_path.parent / "stored_tokens"
    assert dl.hf_cache() == home / ".cache" / "huggingface" / "hub"            # HF_TOKEN_PATH moves the token file only
    secret_path.parent.mkdir(parents=True)
    secret_path.write_text("synthetic stored login\n")
    with pytest.raises(SystemExit, match="a stored HF login exists: " + re.escape(str(secret_path)) + " "):
        dl.main(gated, stdin=io.StringIO(token + "\n"))
    secret_path.unlink()
    (secret_path.parent / "stored_tokens").write_text("[synthetic]\n")
    with pytest.raises(SystemExit, match="a stored HF login exists: .*/elsewhere/stored_tokens "):
        dl.main(gated, stdin=io.StringIO(token + "\n"))
    (secret_path.parent / "stored_tokens").unlink()
    for value in ("1", "true", "yes", "ON", "True"):     # RV2-5: the library reads 1, ON, YES, TRUE (any case)
        monkeypatch.setenv("HUGGINGFACE_CO_STAGING", value)
        with pytest.raises(SystemExit, match="HUGGINGFACE_CO_STAGING is set"):
            dl.main(gated, stdin=io.StringIO(token + "\n"))
    monkeypatch.delenv("HUGGINGFACE_CO_STAGING")
    assert fake.calls == [] and not list(run.glob("*receipt*"))
    assert dl.main(gated, stdin=io.StringIO(token + "\n")) == 0
    pf = load_by_path("preflight_d6b", KIT / "setup" / "preflight_stage1.py")   # token_hygiene: the same resolver
    pf.token_hygiene()
    secret_path.write_text("synthetic stored login\n")
    with pytest.raises(SystemExit, match="a stored HF login exists: " + re.escape(str(secret_path)) + " "):
        pf.token_hygiene()
    secret_path.unlink()
    monkeypatch.setenv("HUGGING_FACE_HUB_TOKEN", token)
    with pytest.raises(SystemExit, match=r"a token variable is set: \['HUGGING_FACE_HUB_TOKEN'\]"):
        pf.token_hygiene()
    monkeypatch.delenv("HUGGING_FACE_HUB_TOKEN")
    assert files_holding(tmp_path, token) == []


# ===== 10. fix-K-gated, second attempt: F1 (a token value a header cannot carry) and failure_text's two scrubs =======
def _split(token: str, sep: str) -> str:
    return token[:20] + sep + token[20:]          # both halves are 17 or more characters: below the HF pattern's 30


def _names_no_part(text: str, token: str) -> bool:
    return token[:20] not in text and token[20:] not in text and token not in text


def test_f1_http_client_quotes_the_whole_header_in_its_value_error_so_the_value_must_refuse_first():
    """The precondition of F1, offline: http.client's header check raises a ValueError whose message holds the whole
    header value, the token's two halves included (putrequest and putheader buffer only; no socket is opened)."""
    token = fake_token()
    conn = http.client.HTTPConnection("203.0.113.9")
    conn.putrequest("GET", "/api/whoami-v2")
    with pytest.raises(ValueError) as info:
        conn.putheader("Authorization", "Bearer " + _split(token, "\n"))
    assert token[:20] in str(info.value) and token[20:] in str(info.value)        # a traceback would print them
    assert conn.sock is None


BAD_TOKEN_FORMS = {"line-break": "\n", "carriage-return": "\r", "space": " ", "tab": "\t", "non-ascii": "\u2019",
                   "delete": "\x7f", "bell": "\x07"}


@pytest.mark.parametrize("form", sorted(BAD_TOKEN_FORMS))
def test_f1_a_token_a_header_cannot_carry_refuses_before_any_request_and_names_no_part_of_it(wl, monkeypatch, form, capsys):
    launch, scan = importlib.import_module("launch"), importlib.import_module("secret_scan")
    token = fake_token()
    bad = _split(token, BAD_TOKEN_FORMS[form])
    assert launch.header_safe(token) and not launch.header_safe(bad)
    hub = FakeHub()
    with pytest.raises(SystemExit, match="HF_TOKEN holds a character a request header cannot carry") as info:
        launch.token_checks(bad, launch.gated_entries(), get=hub)
    assert hub.calls == [] and _names_no_part(str(info.value), token)
    # launch.main with the real http_get: no opener is built, no child, the token scrubbed, the lock released
    built, openers, opened = _real_opener_with_fake_open(monkeypatch, [(200, whoami_body("read"))])
    monkeypatch.setenv("HF_TOKEN", bad)
    children = []
    with pytest.raises(SystemExit) as info:
        launch.main([host_of(wl)], run=lambda *a, **k: children.append(a), popen=lambda *a, **k: children.append(a),
                    sleep=lambda s: None)
    message = str(info.value)
    assert message.startswith("HF_TOKEN holds a character") and "no request was sent" in message
    assert _names_no_part(message, token) and scan.scan_text(message) == []
    assert built == [] and opened == [] and children == [] and "HF_TOKEN" not in os.environ
    assert not (wl.root / "hosts" / host_of(wl) / "token-check.json").exists()
    launch.kit_lock().close()
    assert _names_no_part(capsys.readouterr().out, token)


def test_f1_header_safe_accepts_visible_ascii_only(wl):
    launch = importlib.import_module("launch")
    assert launch.header_safe(fake_token()) and launch.header_safe("!~") and launch.header_safe("hf_a-b.c_d")
    for bad in ("", " ", "a b", "a\x00b", "a\x1fb", "a\x7fb", "a\u00e9b", "a\u2019b", "a\nb"):
        assert not launch.header_safe(bad), repr(bad)


def test_f1_http_get_withholds_the_detail_of_a_value_error_and_keeps_a_tls_verify_failures_reason(wl, monkeypatch):
    """A ValueError while the request is built (the header check, a non-latin-1 header) is NO_REPLY
    with the class name only: its message may quote the header. A certificate failure (an OSError and a ValueError)
    keeps its reason, scrubbed, from the OSError branch."""
    launch = importlib.import_module("launch")
    token = fake_token()
    bad = _split(token, "\n")
    header = ("Bearer " + bad).encode()
    for exc in (ValueError("Invalid header value %r" % header),
                UnicodeEncodeError("latin-1", "Bearer " + bad + "\u2019", 44, 45, "ordinal not in range(256)")):
        _real_opener_with_fake_open(monkeypatch, [exc])
        status, detail = launch.http_get(f"{HUB}/api/whoami-v2", bad, None, launch.WHOAMI_LIMIT)
        assert status == launch.NO_REPLY and _names_no_part(detail.decode(), token)
        assert detail.decode() == f"{type(exc).__name__}: the request could not be built (detail withheld)"
    cert = ssl.SSLCertVerificationError(1, "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed")
    _real_opener_with_fake_open(monkeypatch, [cert])
    status, detail = launch.http_get(f"{HUB}/api/whoami-v2", token)
    assert status == launch.NO_REPLY and detail.decode().startswith("SSLCertVerificationError: ")
    assert "CERTIFICATE_VERIFY_FAILED" in detail.decode()


def test_d4_failure_text_replaces_the_exact_value_and_any_other_hf_shaped_string(wl):
    """Both scrubs of failure_text are needed: a token value that is not of the HF shape is caught by the exact
    replace only; another HF-shaped string in the reason (not this token) by the pattern only."""
    launch, scan = importlib.import_module("launch"), importlib.import_module("secret_scan")
    plain = "tok-ABCDEF-0123456789.synthetic"                          # visible ASCII, not of the HF token's shape
    assert launch.header_safe(plain) and scan.scan_text(plain) == []
    text = launch.failure_text(urllib.error.URLError(f"proxy refused Bearer {plain} at the gate"), plain)
    assert plain not in text and "<token>" in text and text.startswith("URLError: proxy refused Bearer <token>")
    token, other = fake_token(), "hf_" + "Zq7" * 12                    # another synthetic HF-shaped string
    assert token != other and scan.scan_text(other) == ["hf_token"]
    text = launch.failure_text(urllib.error.URLError(f"cached credential {other} was rejected"), token)
    assert other not in text and scan.scan_text(text) == [] and "cached credential <token> was rejected" in text
    text = launch.failure_text(OSError(f"{'x' * 300} {token}"), token)
    assert len(text) == 200 and token[:20] not in text and text.startswith("OSError: ")


def test_f1_the_pod_refuses_a_token_line_a_header_cannot_carry_before_any_request(tmp_path, monkeypatch, capsys):
    dl, fake, run, home = _download_world(tmp_path, monkeypatch, "llama31-8b")
    token = fake_token()
    for sep in ("\t", " ", "\u2019", "\x7f"):
        with pytest.raises(SystemExit, match="the token line holds a character a request header cannot carry") as info:
            dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(_split(token, sep) + "\n"))
        assert _names_no_part(str(info.value), token)
    assert fake.calls == [] and not list(run.glob("*receipt*"))
    assert _names_no_part(capsys.readouterr().out, token) and files_holding(tmp_path, token[:20]) == []
    assert dl.main(["--gated", "--token-stdin"], stdin=io.StringIO(" " + token + " \n")) == 0   # outer spaces: stripped
    assert fake.calls[0]["token"] == token


# ===== 11. K4a (the security re-verifier's RV2-1, RV2-2, RV2-9): TLS verification pinned; no token fragment in a =====
# no-reply detail; the library's paths without the library
def test_rv2_1_http_get_verifies_the_hubs_tls_certificate_and_host_name(wl, monkeypatch):
    """RV2-1 (before the first Llama launch): the Bearer token goes only to a TLS peer whose certificate and host name
    verify. http_get's real opener holds HTTPS handlers that use the default context (or a verifying one), and
    importing launch leaves ssl's default HTTPS context factory the verifying one (CERT_REQUIRED, check_hostname)."""
    launch = importlib.import_module("launch")
    token = fake_token()
    assert ssl._create_default_https_context is ssl.create_default_context            # nothing in the kit replaced it
    context = ssl._create_default_https_context()
    assert context.verify_mode == ssl.CERT_REQUIRED and context.check_hostname is True
    made = []                                # K5 (R3): the connections the opener's own dispatch made
    built, first, opened = _real_opener_with_fake_open(monkeypatch, [(200, whoami_body("read"))], made)
    assert launch.http_get(f"{HUB}/api/whoami-v2", token, None, launch.WHOAMI_LIMIT)[0] == 200
    assert made == [{"scheme": "https", "host": "huggingface.co", "verifying": True}]
    built, later, opened_later = _real_opener_with_fake_open(monkeypatch, [(200, whoami_body("read")), (206, b"x")], made)
    launch.gated_precheck(host_of(wl), env={"HF_TOKEN": token})                       # the precheck's openers too
    # K5 (R3): one verifying https connection to the Hub per request, made by the real dispatch (request processors,
    # then default_open / https_open), with the Bearer header on the request; no plain-HTTP connection
    assert made == [{"scheme": "https", "host": "huggingface.co", "verifying": True}] * (2 + len(LLAMA_FILES))
    assert all(r.type == "https" and r.host == "huggingface.co" and r.get_header("Authorization") == "Bearer " + token
               for r, _ in opened + opened_later)
    openers = first + later                  # (the second recorder builds through the first: first holds both runs')
    assert len(first) == 1 + len(later) and len(later) == 1 + len(LLAMA_FILES)
    for opener in openers:
        https = [h for h in opener.handlers if isinstance(h, urllib.request.HTTPSHandler)]
        assert https, "the opener has no HTTPS handler"
        for handler in https:
            ctx = handler._context
            assert ctx is None or (ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname is True), ctx
            assert getattr(handler, "_check_hostname", None) in (None, True)
        # round 4b (the security verifier's D3): EVERY handler that opens https (the opener's own dispatch list, in
        # handler_order) is a verifying HTTPSHandler; the redirect handler opens nothing itself
        openers_https = opener.handle_open.get("https", [])
        assert openers_https and all(type(h) is urllib.request.HTTPSHandler for h in openers_https), openers_https
        for handler in openers_https:
            ctx = handler._context
            assert ctx is None or (ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname is True), ctx
    assert [n for n in vars(launch.SameHostAuthRedirect) if n.endswith("_open")] == []
    assert all(r.full_url.startswith("https://huggingface.co/") for r, _ in opened + opened_later)   # https, the Hub


def test_rv2_2_a_no_reply_detail_holds_no_fragment_of_a_token_of_any_shape(wl, monkeypatch):
    """RV2-2: (a) a visible-ASCII token that is not of the HF shape (secret_scan does not see it) is scrubbed from a
    no-reply detail through http_get itself (http_get passes the token to failure_text); (b) a token that crosses
    the 200-character cut leaves no fragment (the scrubs run before the cut)."""
    launch, scan = importlib.import_module("launch"), importlib.import_module("secret_scan")
    plain = "tok-K4a-ABCDEFGHIJ-0123456789.synthetic-value"                 # visible ASCII, not the HF shape
    assert launch.header_safe(plain) and scan.scan_text(plain) == []
    for exc in (urllib.error.URLError(f"a proxy said: Bearer {plain} rejected"), OSError(f"reset while sending {plain}")):
        _real_opener_with_fake_open(monkeypatch, [exc])
        status, detail = launch.http_get(f"{HUB}/api/whoami-v2", plain, None, launch.WHOAMI_LIMIT)
        text = detail.decode()
        assert status == launch.NO_REPLY and "<token>" in text and _no_fragment(text, plain), text
    token = fake_token()
    for start in (185, 190, 199):                                            # the token crosses character 200
        exc = OSError("x" * (start - len("OSError: ")) + token + " and more")
        text = launch.failure_text(exc, token)
        assert len(text) <= 200 and text.startswith("OSError: xxx") and _no_fragment(text, token)
        assert token[:8] not in text and token[3:10] not in text, (start, text[-20:])
        _real_opener_with_fake_open(monkeypatch, [exc])
        status, detail = launch.http_get(f"{HUB}/api/whoami-v2", token)
        assert status == launch.NO_REPLY and token[:8] not in detail.decode() and token[3:10] not in detail.decode()


HF_PATHS_BY_HAND = {      # RV2-9: (hf_home, hf_cache, token_file, stored_tokens) from HOME and the variables alone
    "defaults": ("{home}/.cache/huggingface", "{home}/.cache/huggingface/hub", "{home}/.cache/huggingface/token",
                 "{home}/.cache/huggingface/stored_tokens"),
    "hf-home": ("{tmp}/hfhome", "{tmp}/hfhome/hub", "{tmp}/hfhome/token", "{tmp}/hfhome/stored_tokens"),
    "xdg": ("{tmp}/xdg/huggingface", "{tmp}/xdg/huggingface/hub", "{tmp}/xdg/huggingface/token",
            "{tmp}/xdg/huggingface/stored_tokens"),
    "hf-home-over-xdg": ("{tmp}/hfhome", "{tmp}/hfhome/hub", "{tmp}/hfhome/token", "{tmp}/hfhome/stored_tokens"),
    "hub-cache": ("{home}/.cache/huggingface", "{tmp}/hub-only", "{home}/.cache/huggingface/token",
                  "{home}/.cache/huggingface/stored_tokens"),
    "legacy-hub-cache": ("{home}/.cache/huggingface", "{tmp}/legacy-hub", "{home}/.cache/huggingface/token",
                         "{home}/.cache/huggingface/stored_tokens"),
    "hub-cache-over-legacy": ("{home}/.cache/huggingface", "{tmp}/hub-only", "{home}/.cache/huggingface/token",
                              "{home}/.cache/huggingface/stored_tokens"),
    "hf-home-and-legacy": ("{tmp}/hfhome", "{tmp}/legacy-hub", "{tmp}/hfhome/token", "{tmp}/hfhome/stored_tokens"),
    "token-path": ("{home}/.cache/huggingface", "{home}/.cache/huggingface/hub", "{tmp}/secrets/hf-token",
                   "{tmp}/secrets/stored_tokens"),
    "hf-home-and-token-path": ("{tmp}/hfhome", "{tmp}/hfhome/hub", "{tmp}/secrets/hf-token", "{tmp}/secrets/stored_tokens"),
    "tilde-and-var": ("{home}/hf-tilde", "{home}/hf-tilde/hub", "{home}/tok/leaf", "{home}/tok/stored_tokens"),
}


@pytest.mark.parametrize("case", sorted(HF_PATHS_BY_HAND))
def test_rv2_9_the_cache_and_token_paths_by_hand_without_the_library(tmp_path, monkeypatch, case):
    """RV2-9: the D6 paths written out by hand (huggingface_hub 0.36.2's constants.py:129-186 rules, which test_d6
    compares with the library when it is installed), so a Python without huggingface_hub still tests the resolver:
    HF_HOME over XDG_CACHE_HOME over ~/.cache; HF_HUB_CACHE over HUGGINGFACE_HUB_CACHE over HF_HOME/hub; HF_TOKEN_PATH
    over HF_HOME/token; stored_tokens beside the token file; ~ and $VAR expanded."""
    assert set(HF_PATHS_BY_HAND) == set(HF_PATH_CASES)
    dl = load_by_path("download_models_rv2_9", KIT / "setup" / "download_models_stage1.py")
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    for name in HF_PATH_VARS + ("SYNTH_LEAF",):
        monkeypatch.delenv(name, raising=False)
    for name, value in HF_PATH_CASES[case].items():
        monkeypatch.setenv(name, value.replace("{tmp}", str(tmp_path)))
    expected = tuple(Path(p.replace("{home}", str(home)).replace("{tmp}", str(tmp_path))) for p in HF_PATHS_BY_HAND[case])
    assert (dl.hf_home(), dl.hf_cache(), dl.token_file(), dl.stored_tokens_file()) == expected, case


# ===== round 6 (K6): the K5 re-verifier's V5 (K5v-G3): a real 30x through the opener's WHOLE dispatch ================
CDN_HOST = "cdn-lfs.example.net"


class _RedirectResponse:
    """A synthetic http.client response: a status, a body and (for a 30x) a Location header."""

    def __init__(self, status: int, body: bytes = b"", location: str | None = None):
        import email.message
        self.status = self.code = status
        self.reason, self.body = "synthetic", body
        self.headers = email.message.Message()
        if location is not None:
            self.headers["Location"] = location
        self.sock = None

    def info(self):
        return self.headers

    def getcode(self):
        return self.status

    def read(self, limit=-1):
        return self.body if limit is None or limit < 0 else self.body[:limit]

    def close(self):
        pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _whole_dispatch(monkeypatch, answers: dict) -> list:
    """build_opener replaced: the REAL opener, whose instance ``open`` runs the request processors, opener._open AND
    the response processors (HTTPErrorProcessor -> the redirect handler's http_error_30x -> parent.open again), i.e.
    OpenerDirector.open's steps without its audit event. http.client's connections are recorders (no socket): plain
    HTTP fails at once; each HTTPS connection records (host, verifying, Authorization sent) and answers by host."""
    real_build, sent = urllib.request.build_opener, []

    class PlainHTTP:
        def __init__(self, host, *a, **kw):
            raise AssertionError(f"plain HTTP to {host!r}")

    class RecordingHTTPS:
        def __init__(self, host, port=None, *, timeout=None, context=None, check_hostname=None, **kw):
            ctx = context if context is not None else ssl._create_default_https_context()
            verifying = ctx.verify_mode == ssl.CERT_REQUIRED and (ctx.check_hostname if check_hostname is None
                                                                  else check_hostname) is True
            self.host, self.verifying, self.sock = host, verifying, None

        def set_debuglevel(self, level):
            pass

        def set_tunnel(self, *a, **kw):
            raise AssertionError("a proxy tunnel")

        def request(self, method, url, body=None, headers=None, **kw):
            sent.append({"host": self.host, "verifying": self.verifying,
                         "authorization": any(k.lower() == "authorization" for k in (headers or {}))})

        def getresponse(self):
            return answers[self.host]()

        def close(self):
            pass

    monkeypatch.setattr(http.client, "HTTPConnection", PlainHTTP)
    monkeypatch.setattr(http.client, "HTTPSConnection", RecordingHTTPS)

    def build_opener(*handlers):
        opener = real_build(*handlers)

        def fake_open(request, data=None, timeout=None):
            request.timeout = timeout
            protocol = request.type
            for processor in opener.process_request.get(protocol, []):
                request = getattr(processor, protocol + "_request")(request)
            response = opener._open(request, request.data)
            for processor in opener.process_response.get(protocol, []):
                response = getattr(processor, protocol + "_response")(request, response)
            return response
        opener.open = fake_open
        return opener
    monkeypatch.setattr(urllib.request, "build_opener", build_opener)
    return sent


@pytest.mark.parametrize("code", (301, 302, 303, 307, 308))
def test_k6_v5_a_redirect_off_the_hub_through_the_whole_dispatch_drops_the_token(wl, monkeypatch, code):
    """V5 (K5v-G3): http_get's opener follows a real 30x from the Hub to a CDN host through its own response
    processors and redirect handler; the token's Authorization header reaches the Hub only, never the CDN, and both
    connections verify TLS. (The other redirect tests call redirect_request directly; this one drives the dispatch.)"""
    launch = importlib.import_module("launch")
    token = fake_token()
    url = f"{HUB}/{LLAMA_REPO}/resolve/{LLAMA_REV}/config.json"
    sent = _whole_dispatch(monkeypatch, {
        HUB_HOST: lambda: _RedirectResponse(code, location=f"https://{CDN_HOST}/signed/blob?x=1"),
        CDN_HOST: lambda: _RedirectResponse(206, b"xyz")})
    assert launch.http_get(url, token, {"Range": "bytes=0-0"}) == (206, b"x")
    assert [(s["host"], s["authorization"]) for s in sent] == [(HUB_HOST, True), (CDN_HOST, False)]
    assert all(s["verifying"] for s in sent)
