"""Fix round 4 (R-93): the kit-code edits (host.py, budget.py, account.py, rules_78b.py). Each replacement must occur
exactly once.   python3 edit_code_4.py KIT"""
import pathlib, sys
kit = pathlib.Path(sys.argv[1])


def edit(name, pairs):
    path = kit / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, text.count(old), old[:70])
        text = text.replace(old, new)
    path.write_text(text)
    print(name, len(pairs))


KEEP = "GraphQL balance kept by R-91; REST v2's /billing/balance measured 28 Nov 2026 as the fallback"
edit("host.py", [
    # VR-1
    ("https://api.runpod.io/v2 through api(); the account balance stays on GraphQL (budget.py; v2 has no balance field).\n",
     "https://api.runpod.io/v2 through api(); the account balance stays on GraphQL (budget.py; R-91: it works, and it is the\n"
     "guard's tested path). REST v2 has a balance route too (GET /billing/balance and GET /account/limits, measured on\n"
     "28 Nov 2026): it is the fallback if GraphQL stops working, and the kit does not call it.\n"),
    # VR-4 (reword only; ssh_address() is unchanged)
    ("                        ssh.direct's port), else None. Both are None while the pod starts or after it stops.\n",
     "                        ssh.direct's port), else None. Both are None while the pod object has no such item. The v2\n"
     "                        file says a pod starts as PROVISIONING, then STARTING, and that ssh.direct can stay on a\n"
     "                        stopped pod (so ssh.direct is read only while RUNNING). A live trace of 24 Nov 2026 (R-93,\n"
     "                        VR-4) showed more: the 201 reply said RUNNING at once, port 22 came about 33 s later, and\n"
     "                        an EXITED pod still listed its runtime port for some seconds. runtime.ports is read in\n"
     "                        EVERY status, so a stopped pod's record can keep its last address, as the v1 records did;\n"
     "                        host.py ssh to it then ends in ssh's 15 s connection timeout, not in a refusal.\n"),
    # VR-8 (row 10)
    ("pagination.nextCursor to the last page (list_pods(): the orphan check here, budget.py and account.py all use it). A\n",
     "pagination.nextCursor to the last page (pods_listing(): the orphan check here and budget.py read it through\n"
     "list_pods(), account.py calls it directly). A\n"),
    ("    as the API reports it), but only while the status is RUNNING: the v2 specification says ssh.direct can stay on a\n"
     "    stopped pod. A pod that is starting or stopped has neither, so connection() refuses.\"\"\"\n",
     "    as the API reports it), but only while the status is RUNNING: the v2 specification says ssh.direct can stay on a\n"
     "    stopped pod. A pod object with neither (the usual form while a pod starts and after it stops) makes\n"
     "    connection() refuse. runtime.ports is read in every status (R-93, VR-4: no status condition here): a stopped\n"
     "    pod that still lists its port keeps its last address in the record, as the v1 records did, and ssh to it ends\n"
     "    in its 15 s connection timeout.\"\"\"\n"),
    # VM-5
    ("    \"\"\"Stop every pod of this host's name that has no pod.json, record it, and move the host to a new name suffix.\n"
     "    Returns each pod's stop result (stop_id()), in the order of orphans.jsonl's new lines.\"\"\"\n",
     "    \"\"\"Stop every pod of this host's name that has no pod.json, record it, and move the host to a new name suffix.\n"
     "    Returns each pod's stop result (stop_id()), in the order of orphans.jsonl's new lines. Each line is flushed to\n"
     "    the file when its pod's stop ends (R-93, VM-5): a stop that v2 does not confirm takes up to 255 s of sleeps, and\n"
     "    a process that ends during a later pod's stop must not lose the earlier pods' lines.\"\"\"\n"),
    ("                                     \"stop\": stops[-1]}) + \"\\n\")\n    suffix_file = root / \"attempt.txt\"\n",
     "                                     \"stop\": stops[-1]}) + \"\\n\")\n"
     "            handle.flush()                       # R-93 (VM-5): this pod's line is on disk before the next pod's stop\n"
     "    suffix_file = root / \"attempt.txt\"\n"),
    # VR-5, VM-7
    ("    so this guard and budget.counted_price() share one rule for what a price is. Measured on that day: v2's ``cost``\n"
     "    is the pod's hourly price in every status (2.19 on a stopped A100 pod, the catalog's secure price), never 0 for a\n"
     "    pod that has a price.\"\"\"\n",
     "    so this guard and budget.counted_price() share one rule for what a price is. Measured: ``cost`` 2.19 on a stopped\n"
     "    pod (28 Nov) and in a 201 create reply and RUNNING reads (24 Nov); 2.19 is the catalog's secure price of this\n"
     "    GPU. The v2 file says ``cost`` is returned in every status; PROVISIONING, STARTING and ERROR are not measured.\"\"\"\n"),
])
edit("budget.py", [
    # VR-1
    ("the committed spend. The balance stays on GraphQL (v2 has no balance field).\n",
     "the committed spend. The balance stays on GraphQL (R-91: it works, and it is this guard's tested path). REST v2 has a\n"
     "balance route too: GET /v2/billing/balance (balanceAmount) and GET /v2/account/limits (spendRate.current) answered 200\n"
     "on 28 Nov 2026 (the lead's read-only calls: 9.367155366 beside GraphQL's 9.37). They are the fallback if GraphQL stops\n"
     "working; this file does not call them.\n"),
    ("   # rp-migrate: keep-v1 (GraphQL, the balance only: REST v2 has no balance)\n",
     f"   # rp-migrate: keep-v1 ({KEEP})\n"),
    ("    # rp-migrate: keep-v1 start (GraphQL, the balance only: REST v2 has no balance)\n",
     f"    # rp-migrate: keep-v1 start ({KEEP})\n"),
    # VM-8
    ("    \"\"\"pod id -> the later of its recorded cap and its host's cap-override.json, over every kit.\"\"\"\n",
     "    \"\"\"pod id -> the later of its recorded cap and its host's cap-override.json, over every kit. A pod id that is\n"
     "    recorded in more than one kit folder (a copied hosts folder) keeps the LATEST of those caps, whichever folder\n"
     "    sorts last (R-93, VM-8).\"\"\"\n"),
    ("            out[rec[\"id\"]] = cap\n",
     "            earlier = out.get(rec[\"id\"])                # R-93 (VM-8): the same pod id in another kit folder\n"
     "            if earlier is None or dt.datetime.fromisoformat(cap) > dt.datetime.fromisoformat(earlier):\n"
     "                out[rec[\"id\"]] = cap\n"),
])
edit("account.py", [
    ("# rp-migrate: keep-v1 start (GraphQL, the balance only: REST v2 has no balance)\n",
     f"# rp-migrate: keep-v1 start ({KEEP})\n"),
    ("11 mounts.persistent.size). \"running\" in the summary", "11 mounts.persistent.size). \"running\" in the summary")
    if False else
    ("RunPod REST v2 (the lead's ruling R-91, 27 Nov 2026; this file is no longer the stage-1 kit's byte for byte). The\n"
     "balance stays on GraphQL. The pods come from host.pods_listing(), as budget.py's do: GET https://api.runpod.io/v2/pods\n",
     "RunPod REST v2 (the lead's ruling R-91, 27 Nov 2026; this file is no longer the stage-1 kit's byte for byte). The\n"
     "balance stays on GraphQL (R-91; REST v2's GET /v2/billing/balance, measured on 28 Nov 2026, is the fallback and is\n"
     "not called). The pods come from host.pods_listing(), as budget.py's do: GET https://api.runpod.io/v2/pods\n"),
])
edit("rules_78b.py", [
    # VR-10, VM-1
    ("    \"\"\"A finite number, else Refused (Gate B's 'none never fits': a missing or bad field refuses).\"\"\"\n"
     "    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):\n"
     "        raise Refused(f\"a required field is missing or not finite: {value!r}\")\n"
     "    return float(value)\n",
     "    \"\"\"A finite number, else Refused (Gate B's 'none never fits': a missing or bad field refuses). An integer too\n"
     "    large for a float (math.isfinite raises OverflowError for it) is Refused too (R-93: VM-1, VR-10), as in\n"
     "    host.price_allowed and budget.counted_price.\"\"\"\n"
     "    try:\n"
     "        bad = isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)\n"
     "    except OverflowError:                # R-93: an integer too large for a float is not a finite number\n"
     "        raise Refused(\"a required field is an integer too large for a float\") from None\n"
     "    if bad:\n"
     "        raise Refused(f\"a required field is missing or not finite: {value!r}\")\n"
     "    return float(value)\n"),
    ("    \"\"\"The create-time limit: a finite price above 0 and at or below $10/h. R-92 (28 Nov 2026): 0 or a negative number\n"
     "    is not a price, as in host.price_allowed and budget.counted_price (one rule for what a price is).\"\"\"\n",
     "    \"\"\"The create-time limit: a finite price above 0 and at or below $10/h. R-92 (28 Nov 2026): 0 or a negative number\n"
     "    is not a price, as in host.price_allowed and budget.counted_price (one rule for what a price is). R-93: nor is\n"
     "    an integer too large for a float (finite() refuses it), so this function never raises.\"\"\"\n"),
])
