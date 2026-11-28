"""Fix round 1: edits to the existing R-91 tests of tests/test_gated_78b.py (exact replacements, each exactly once)."""
import pathlib, sys
p = pathlib.Path(sys.argv[1]) / "tests" / "test_gated_78b.py"
t = p.read_text()


def rep(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a)
    t = t.replace(a, b)


# RV-9: the listing sends limit=100 on every page; the fake keeps v2's rule for `limit`.
rep('"/pods?includeClusterPods=true', '"/pods?includeClusterPods=true&limit=100', 10)
rep('''    """RunPod REST v2 behind host.api's urlopen: GET /pods (pages of ``page_size``, a cursor that needs URL quoting),
''', '''    """RunPod REST v2 behind host.api's urlopen: GET /pods (pages of ``page_size``, the server's default, or of the
    request's ``limit`` when that is smaller: v2's rule, 1-1000; a cursor that needs URL quoting),
''')
rep('''            assert set(params) <= {"includeClusterPods", "cursor"}
            start = int(re.fullmatch(r"cur/(\\d+)\\+=", params["cursor"][0]).group(1)) if "cursor" in params else 0
            end = start + self.page_size
''', '''            assert set(params) <= {"includeClusterPods", "cursor", "limit"}
            limit = params.get("limit", [str(self.page_size)])
            assert len(limit) == 1 and re.fullmatch(r"[1-9]\\d{0,3}", limit[0]) and int(limit[0]) <= 1000   # v2: 1-1000
            start = int(re.fullmatch(r"cur/(\\d+)\\+=", params["cursor"][0]).group(1)) if "cursor" in params else 0
            end = start + min(self.page_size, int(limit[0]))
''')
rep('''>= {"includeClusterPods", "cursor"}
''', '''>= {"includeClusterPods", "cursor", "limit"}
''')
# RV-7: a canary in every env value of the fake settings and in ssh/key.pub.
rep('''SSH_IP, SSH_PORT = "203.0.113.7", 40022                     # TEST-NET-3: never a real address
''', '''PUBLIC_KEY_TEXT = "synthetic public key " + REQUEST_ENV_CANARY   # ssh/key.pub: the request's PUBLIC_KEY (RV-7)
INTENT_KEYS = {"utc", "cap_stop_utc", "cap_hours", "request_without_env", "env_names"}   # create-intent.json, all of it
SSH_IP, SSH_PORT = "203.0.113.7", 40022                     # TEST-NET-3: never a real address
''')
rep('''    """Replaces host.py's one child (the stop timer's settings): records the cap and the child's environment."""
    (w.root / "ssh").mkdir(exist_ok=True)
    (w.root / "ssh" / "key.pub").write_text("synthetic public key\\n")
''', '''    """Replaces host.py's one child (the stop timer's settings): records the cap and the child's environment. EVERY
    value of the settings' env and the public key hold the request's canary (RV-7), so one env value in a saved file
    or a printout is seen whichever variable it is."""
    (w.root / "ssh").mkdir(exist_ok=True)
    (w.root / "ssh" / "key.pub").write_text(PUBLIC_KEY_TEXT + "\\n")
''')
rep('''        out.write_text(json.dumps({"env": {"POD_TIMER_CAP_MINUTES": seen["cap_minutes"], "POD_TIMER_B64_00": REQUEST_ENV_CANARY},
''', '''        out.write_text(json.dumps({"env": _settings_env(seen["cap_minutes"]),
''')
rep('''def _timer_settings(w, monkeypatch, host, seen: dict) -> None:
''', '''def _settings_env(cap_minutes: str) -> dict:
    """The fake stop timer settings' env: each value holds the request's canary."""
    return {"POD_TIMER_CAP_MINUTES": f"{cap_minutes} {REQUEST_ENV_CANARY}", "POD_TIMER_B64_00": REQUEST_ENV_CANARY,
            "POD_TIMER_STATE_DIR": "/workspace/.pod-timer/" + REQUEST_ENV_CANARY}


def _timer_settings(w, monkeypatch, host, seen: dict) -> None:
''')
rep('''    env = {"POD_TIMER_CAP_MINUTES": seen["cap_minutes"], "POD_TIMER_B64_00": REQUEST_ENV_CANARY,
           "PUBLIC_KEY": "synthetic public key", "CUBLAS_WORKSPACE_CONFIG": ":4096:8", "TOKENIZERS_PARALLELISM": "false"}
''', '''    env = {**_settings_env(seen["cap_minutes"]),
           "PUBLIC_KEY": PUBLIC_KEY_TEXT, "CUBLAS_WORKSPACE_CONFIG": ":4096:8", "TOKENIZERS_PARALLELISM": "false"}
    assert all(REQUEST_ENV_CANARY in v for k, v in env.items() if k not in ("CUBLAS_WORKSPACE_CONFIG", "TOKENIZERS_PARALLELISM"))
''')
rep('''    assert intent["env_names"] == sorted(env) and REQUEST_ENV_CANARY not in json.dumps(intent)
''', '''    assert intent["env_names"] == sorted(env) and REQUEST_ENV_CANARY not in json.dumps(intent)
    assert set(intent) == INTENT_KEYS and set(intent["request_without_env"]) == CREATE_KEYS - {"env"}   # RV-7: no other key
''')
rep('''    pod = json.loads((folder / "pod.json").read_text())
    assert set(pod) == set(RECORD_KEYS) | {"host", "created_utc", "cap_stop_utc"}
''', '''    pod = json.loads((folder / "pod.json").read_text())
    assert set(pod) == set(RECORD_KEYS) | {"host", "created_utc", "cap_stop_utc"}
    assert set(json.loads((folder / "create-intent.json").read_text())) == INTENT_KEYS          # RV-7: its five keys only
    sent_env = fake.sent("create")[0][2]["env"]              # every value the request's env held, whichever variable
    assert sent_env["PUBLIC_KEY"] == PUBLIC_KEY_TEXT and len(sent_env) == 6
    for variable, value in sent_env.items():
        if variable != "TOKENIZERS_PARALLELISM":            # its value is the word false (a JSON literal too)
            assert files_holding(folder, value) in ([], ["timer-settings.json"]), variable
''')
# RV-3: the record's status never falls back to v1's key.
rep('''    nothing = dict.fromkeys(RECORD_KEYS)
    for reply in (None, [], "text", 7, host.Failure(error="URLError")):
''', '''    for no_status in ({k: v for k, v in pod.items() if k != "status"}, {**pod, "status": None}):   # RV-3: v1's key
        assert no_status["desiredStatus"] == "EXITED" and host.record_of(no_status)["desiredStatus"] is None   # is no status
    nothing = dict.fromkeys(RECORD_KEYS)
    for reply in (None, [], "text", 7, host.Failure(error="URLError")):
''')
# RV-6: the stop confirmation's and the budget's status lists.
rep('''@pytest.mark.parametrize("after_stop", V2_STATUSES + ("SOMETHING_NEW", None))
''', '''@pytest.mark.parametrize("after_stop", V2_STATUSES + ("SOMETHING_NEW", None, "exited", "Exited", " EXITED", "EXITED ",
                                                      "EXITED\\n", "STOPPED"))
''')
rep('''    a status this kit does not know or no status is never a confirmed stop. Never a DELETE, never terminate."""
''', '''    a status this kit does not know or no status is never a confirmed stop; nor is EXITED in another case or with
    spaces around it (RV-6). Never a DELETE, never terminate."""
''')
rep('''                                             (7, True), ("exited", True), ("EXITED", False), ("TERMINATED", False)])
''', '''                                             (7, True), ("exited", True), ("Exited", True), (" EXITED", True),
                                             ("EXITED ", True), ("EXITED\\n", True), ("terminated", True),
                                             ("EXITED", False), ("TERMINATED", False)])
''')
# RV-5: host.py get under a 2xx status that is not 200.
rep('''    for body in (None, [v2_pod()], "text"):
        fake.answers["read"] = [(200, body)]
        with pytest.raises(SystemExit, match=r"pod read failed \\(200\\)"):
            host.get(name)
    assert not (w.root / "hosts" / name / "pod-latest.json").exists()
''', '''    for body in (None, [v2_pod()], "text"):
        fake.answers["read"] = [(200, body)]
        with pytest.raises(SystemExit, match=r"pod read failed \\(200\\)"):
            host.get(name)
    for code in (201, 202, 203, 206):                       # RV-5: a pod object under a status that is not 200
        fake.answers["read"] = [(code, v2_pod("pod-synthetic", status="EXITED"))]
        with pytest.raises(SystemExit, match=rf"pod read failed \\({code}\\)"):
            host.get(name)
    assert not (w.root / "hosts" / name / "pod-latest.json").exists()
''')
# RV-2: account.py and a listing that failed.
rep('''    fake.answers["list"] = [(403, {"title": "Forbidden", "status": 403, "detail": ENV_CANARY})]   # a listing that fails
    try:
        importlib.import_module("account")
    finally:
        sys.modules.pop("account", None)
    saved = json.loads((w.root / "account-latest.json").read_text())
    assert (saved["pods_status"], saved["pods"]) == (403, []) and ENV_CANARY not in capsys.readouterr().out
''', '''    fake.answers["list"] = [(403, {"title": "Forbidden", "status": 403, "detail": ENV_CANARY})]   # a listing that fails
    with pytest.raises(SystemExit, match=r"cannot list pods \\(403\\): the account's pods are NOT known"):
        try:
            importlib.import_module("account")
        finally:
            sys.modules.pop("account", None)
    saved = json.loads((w.root / "account-latest.json").read_text())
    out = capsys.readouterr().out                            # RV-2: not known, never "no pods"
    assert (saved["pods_status"], saved["pods"]) == (403, None) and ENV_CANARY not in out
    assert json.loads(out) == {"myself": saved["myself"], "pods": None, "running": None}
''')
p.write_text(t)
print("ok")
