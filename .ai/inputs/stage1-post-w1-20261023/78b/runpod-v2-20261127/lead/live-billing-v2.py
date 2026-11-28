"""The lead's read-only check of REST v2's balance and spend-rate routes (VR-1), beside the GraphQL balance the kit uses.

Usage: PY -B live-billing-v2.py KIT_DIR
GET only (plus the kit's own GraphQL balance read). Prints status codes, key names and the numeric money fields only.
"""
import json
import pathlib
import sys

kit = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(kit))
import host    # noqa: E402
import budget  # noqa: E402

print("REST base:", host.REST)

status, body = host.api("GET", "/billing/balance")
print("GET /v2/billing/balance ->", status, sorted(body) if isinstance(body, dict) else type(body).__name__)
if isinstance(body, dict):
    print("  balanceAmount:", repr(body.get("balanceAmount")), type(body.get("balanceAmount")).__name__,
          " billingMode:", repr(body.get("billingMode")))

status, body = host.api("GET", "/account/limits")
print("GET /v2/account/limits ->", status, sorted(body) if isinstance(body, dict) else type(body).__name__)
if isinstance(body, dict):
    for name in ("spendRate", "serverlessWorkers"):
        part = body.get(name)
        if isinstance(part, dict):
            print(f"  {name}:", {k: v for k, v in part.items() if isinstance(v, (int, float, type(None))) and not isinstance(v, bool)},
                  "keys:", sorted(part))
        else:
            print(f"  {name}:", type(part).__name__)

projection = budget.projection()
print("budget.projection() (GraphQL balance + the v2 listing):",
      json.dumps({k: projection.get(k) for k in ("balance", "spend_per_hr", "running", "committed")
                  if k in projection}))
print("projection keys:", sorted(projection))
