"""Fix round 3 (R-92): host.py edits, each replacement exactly once. Usage: python3 edit_host_3.py KIT"""
import pathlib, sys
path = pathlib.Path(sys.argv[1]) / "host.py"
text = path.read_text()
EDITS = [
# --- RW-5 choice A: the module docstring
("""The creation limit (the user, 9 Oct 2026 15:29 UTC, FOCUS): a pod priced above $10/h, or without a finite numeric
price, is stopped at once (an integer too large for a float is refused too: the OLMo 3 kit's fix); the budget guard
plans at stage1_rules.PLANNING_PRICE_USD ($1.85/h).
""",
"""The creation limit (the user, 9 Oct 2026 15:29 UTC, FOCUS): a pod priced above $10/h, or without a finite numeric
price, is stopped at once (an integer too large for a float is refused too: the OLMo 3 kit's fix); the budget guard
plans at stage1_rules.PLANNING_PRICE_USD ($1.85/h). A price that is not above 0 is no price either (R-92, 28 Nov 2026):
price_allowed() and budget.counted_price() share one rule for what a price is.
"""),
# --- RX-7: the module docstring
("""Review fixes (8 October): a create whose reply fails, or a pod with this host's name and no pod.json, is an orphan:
it is stopped (confirmed), recorded in hosts/HOST/orphans.jsonl, and the next try uses a new name suffix; an earlier
""",
"""Review fixes (8 October): a create whose reply fails, or a pod with this host's name and no pod.json, is an orphan:
it is stopped, recorded in hosts/HOST/orphans.jsonl with its stop's ``confirmed`` (the exit text says for how many of
the pods the stop was confirmed: v2 refuses the stop of a pod in ERROR), and the next try uses a new name suffix; an earlier
"""),
# --- item 6: the listing's docstring
("""    v2's reply size cap (a 413 could only be refused). Both go on EVERY page: a cursor is valid only with the
    parameters that issued it.\"\"\"
""",
"""    v2's reply size cap (a 413 could only be refused). Both go on EVERY page: a cursor is valid only with the
    parameters that issued it. Measured on 28 Nov 2026 (the lead's read-only call): the live API answers 200 to
    includeClusterPods=true with limit=100 and with limit=1.\"\"\"
"""),
# --- RX-7: orphan() gives its stop results; the exit texts say what happened
("""def orphan(host: str, pods: list[dict], why: str) -> None:
    \"\"\"Stop every pod of this host's name that has no pod.json, record it, and move the host to a new name suffix.\"\"\"
    root = folder(host)
    with open(root / "orphans.jsonl", "a") as handle:
        for pod in pods:
            handle.write(json.dumps({"utc": now(), "id": pod.get("id"), "name": pod.get("name"), "why": why,
                                     "stop": stop_id(pod["id"])}) + "\\n")
    suffix_file = root / "attempt.txt"
    previous = suffix_file.read_text().strip() if suffix_file.exists() else ""
    number = int(previous[2:]) + 1 if previous.startswith("-r") else 2
    suffix_file.write_text(f"-r{number}\\n")
""",
"""def orphan(host: str, pods: list[dict], why: str) -> list[dict]:
    \"\"\"Stop every pod of this host's name that has no pod.json, record it, and move the host to a new name suffix.
    Returns each pod's stop result (stop_id()), in the order of orphans.jsonl's new lines.\"\"\"
    root = folder(host)
    stops = []
    with open(root / "orphans.jsonl", "a") as handle:
        for pod in pods:
            stops.append(stop_id(pod["id"]))
            handle.write(json.dumps({"utc": now(), "id": pod.get("id"), "name": pod.get("name"), "why": why,
                                     "stop": stops[-1]}) + "\\n")
    suffix_file = root / "attempt.txt"
    previous = suffix_file.read_text().strip() if suffix_file.exists() else ""
    number = int(previous[2:]) + 1 if previous.startswith("-r") else 2
    suffix_file.write_text(f"-r{number}\\n")
    return stops


def stops_text(stops: list[dict]) -> str:
    \"\"\"What an orphan exit says about its stops (R-92, RX-7): for how many of the pods the stop was confirmed (the
    status EXITED was read). REST v2 refuses the stop of a pod in ERROR (409), so "it was stopped" is said only when
    every stop is confirmed; orphans.jsonl holds each pod's ``confirmed``.\"\"\"
    confirmed = sum(1 for stop in stops if stop.get("confirmed") is True)
    lead = "it was stopped" if stops and confirmed == len(stops) else "NOT every stop is confirmed"
    return f"{lead}: stop confirmed for {confirmed} of {len(stops)} (orphans.jsonl)"
"""),
("""        orphan(host, found, "a pod with this host's name exists without pod.json")
        raise SystemExit("a pod with this host's name existed without pod.json: it was stopped (orphans.jsonl)")
""",
"""        stops = orphan(host, found, "a pod with this host's name exists without pod.json")
        raise SystemExit("a pod with this host's name existed without pod.json: " + stops_text(stops))
"""),
("""                orphan(host, found, f"created although the create reply failed ({status})")
                raise SystemExit("the create reply failed but the pod exists: it was stopped (orphans.jsonl)")
""",
"""                stops = orphan(host, found, f"created although the create reply failed ({status})")
                raise SystemExit("the create reply failed but the pod exists: " + stops_text(stops))
"""),
# --- RW-5 choice A: price_allowed
("""    \"\"\"[D20] as amended (the user, brief revision 17): a create-time price is accepted when it is a finite number at most
    MAX_PRICE ($10.00/h); a missing (None), non-numeric, boolean, NaN or infinite costPerHr (the record's key: v2's
    cost), or one above the limit, is refused; so is an integer too large for a float (math.isfinite raises
    OverflowError: the OLMo 3 kit's fix).\"\"\"
    try:
        return (isinstance(price, (int, float)) and not isinstance(price, bool) and math.isfinite(price)
                and price <= MAX_PRICE)
""",
"""    \"\"\"[D20] as amended (the user, brief revision 17): a create-time price is accepted when it is a finite number above
    0 and at most MAX_PRICE ($10.00/h); a missing (None), non-numeric, boolean, NaN or infinite costPerHr (the record's
    key: v2's cost), or one above the limit, is refused; so is an integer too large for a float (math.isfinite raises
    OverflowError: the OLMo 3 kit's fix). R-92 (28 Nov 2026, RW-5 choice A): 0 and a negative number are refused too,
    so this guard and budget.counted_price() share one rule for what a price is. Measured on that day: v2's ``cost``
    is the pod's hourly price in every status (2.19 on a stopped A100 pod, the catalog's secure price), never 0 for a
    pod that has a price.\"\"\"
    try:
        return (isinstance(price, (int, float)) and not isinstance(price, bool) and math.isfinite(price)
                and price > 0 and price <= MAX_PRICE)
"""),
("""    if not price_allowed(price):        # [D20] as amended: a missing, non-finite or over-limit price stops the pod at once
        result = stop_id(created["id"])
        save(root / "price-guard-stop.json", {"utc": now(), "costPerHr": price, "stop": result})
        raise SystemExit(f"price {price!r}/h is missing, not finite or above ${MAX_PRICE:.2f}/h; "
                         f"stop confirmed: {result['confirmed']}")
""",
"""    # [D20] as amended: a missing or non-finite price, one that is not above 0 (R-92) or one above the limit stops
    # the pod at once.
    if not price_allowed(price):
        result = stop_id(created["id"])
        save(root / "price-guard-stop.json", {"utc": now(), "costPerHr": price, "stop": result})
        raise SystemExit(f"price {price!r}/h is missing, not finite, not above $0 or above ${MAX_PRICE:.2f}/h; "
                         f"stop confirmed: {result['confirmed']}")
"""),
]
for old, new in EDITS:
    assert text.count(old) == 1, old[:80]
    text = text.replace(old, new)
path.write_text(text)
print("host.py edits:", len(EDITS))
