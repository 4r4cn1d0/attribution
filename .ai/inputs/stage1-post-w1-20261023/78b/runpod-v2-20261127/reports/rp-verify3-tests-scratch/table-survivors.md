**`VT3-m-a03-price-guard-exit-always-says-stop-confirmed`** (host.py:433; whole-folder run `VS3/runs/k-a03.json`: baseline 848 passed in 245.61s (0:04:05), mutant 848 passed in 223.88s (0:03:43))

```
find:    "                         f\"stop confirmed: {result['confirmed']}\")\n"
replace: "                         \"stop confirmed: True\")\n"
```

**`VT3-m-a09-create-finds-its-pod-at-the-first-look-only`** (host.py:420; whole-folder run `VS3/runs/k-a09.json`: baseline 848 passed in 245.48s (0:04:05), mutant 848 passed in 224.27s (0:03:44))

```
find:    "            found = named_pods(host)\n            if found:\n"
replace: "            found = [p for p in named_pods(host) if _ == 0]\n            if found:\n"
```

**`VT3-m-a10-earlier-attempt-archived-before-the-listing`** (host.py:361; whole-folder run `VS3/runs/k-a10.json`: baseline 848 passed in 245.74s (0:04:05), mutant 848 passed in 223.68s (0:03:43))

```
find:    "    found = named_pods(host)\n    if found:                                    # review fixes 11 and 19"
replace: "    archive_attempt(root)\n    found = named_pods(host)\n    if found:                                    # review fixes 11 and 19"
```

**`VT3-m-a11-earlier-attempt-never-archived`** (host.py:350; whole-folder run `VS3/runs/k-a11.json`: baseline 848 passed in 221.66s (0:03:41), mutant 848 passed in 273.70s (0:04:33))

```
find:    "    for name in (\"create-intent.json\", \"create-result.json\", \"timer-settings.json\"):\n"
replace: "    for name in ():\n"
```

**`VT3-m-a12-intent-cap-above-fifteen-hours-counts-fifteen`** (budget.py:104; whole-folder run `VS3/runs/k-a12.json`: baseline 848 passed in 221.46s (0:03:41), mutant 848 passed in 274.14s (0:04:34))

```
find:    "            hours = hours if hours > 0 else 0.0\n"
replace: "            hours = min(hours, CAP_FALLBACK_H) if hours > 0 else 0.0\n"
```

**`VT3-m-a14-check-ignores-its-price-argument`** (budget.py:173; whole-folder run `VS3/runs/k-a14.json`: baseline 848 passed in 189.61s (0:03:09), mutant 848 passed in 133.12s (0:02:13))

```
find:    "        need = hours * price\n"
replace: "        need = hours * PLANNING_PRICE\n"
```

**`VT3-m-a15-budget-lock-is-shared-not-exclusive`** (budget.py:50; whole-folder run `VS3/runs/k-a15.json`: baseline 848 passed in 144.68s (0:02:24), mutant 848 passed in 160.83s (0:02:40))

```
find:    "        fcntl.flock(handle, fcntl.LOCK_EX)\n"
replace: "        fcntl.flock(handle, fcntl.LOCK_SH)\n"
```

**`VT3-m-b04-a-page-without-pods-is-an-empty-page`** (host.py:233; whole-folder run `VS3/runs/k-b04.json`: baseline 848 passed in 145.93s (0:02:25), mutant 848 passed in 136.27s (0:02:16))

```
find:    "        pods = body.get(\"pods\") if isinstance(body, dict) and not isinstance(body, Failure) else None\n"
replace: "        pods = (body.get(\"pods\") or []) if isinstance(body, dict) and not isinstance(body, Failure) else None\n"
```

**`VT3-m-b14-account-shows-a-deleted-pod-as-running`** (account.py:54; whole-folder run `VS3/runs/k-b14.json`: baseline 848 passed in 149.37s (0:02:29), mutant 848 passed in 143.20s (0:02:23))

```
find:    "running = [r for r in rows if budget.counts_as_running(r[\"status\"])] if listed else None\n"
replace: "running = [r for r in rows if r[\"status\"] != \"EXITED\"] if listed else None\n"
```

**`VT3-m-b15-this-kits-folder-only-by-the-glob`** (budget.py:71; whole-folder run `VS3/runs/k-b15.json`: baseline 848 passed in 115.85s (0:01:55), mutant 848 passed in 111.30s (0:01:51))

```
find:    "    folders = {HERE.resolve()}\n"
replace: "    folders = set()\n"
```

**`VT3-m-x01-a-second-create-is-not-refused`** (host.py:359; whole-folder run `VS3/runs/k-x01.json`: baseline 848 passed in 112.68s (0:01:52), mutant 848 passed in 113.90s (0:01:53))

```
find:    "    if (root / \"pod.json\").exists():\n        raise SystemExit(\"a pod was already created for this host; reconcile before creating another\")\n"
replace: "    if False:\n        raise SystemExit(\"a pod was already created for this host; reconcile before creating another\")\n"
```

**`VT3-m-a19-extend-cap-writes-the-new-stop-under-another-key`** (host.py:628; whole-folder run `VS3/runs/k-a19.json`: baseline 848 passed in 140.58s (0:02:20), mutant 848 passed in 135.31s (0:02:15))

```
find:    "\"stop_at_utc\": line[\"stop_at_utc\"], \"added_hours\": round(added_h, 4),"
replace: "\"stop_utc\": line[\"stop_at_utc\"], \"added_hours\": round(added_h, 4),"
```

**`VT3-m-a21-pod-json-cap-is-the-create-time`** (host.py:425; whole-folder run `VS3/runs/k-a21.json`: baseline 848 passed in 140.58s (0:02:20), mutant 848 passed in 135.33s (0:02:15))

```
find:    "\"created_utc\": now(), \"cap_stop_utc\": settings[\"cap_stop_utc\"]}"
replace: "\"created_utc\": now(), \"cap_stop_utc\": now()}"
```

**`VT3-m-a26-price-guard-stop-recorded-only-when-confirmed`** (host.py:431; whole-folder run `VS3/runs/k-a26.json`: baseline 848 passed in 132.66s (0:02:12), mutant 848 passed in 116.62s (0:01:56))

```
find:    "        save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n"
replace: "        if result[\"confirmed\"]:\n            save(root / \"price-guard-stop.json\", {\"utc\": now(), \"costPerHr\": price, \"stop\": result})\n"
```
