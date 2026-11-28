"""The lead's read-only live check of the R-91 code (GET only, plus the GraphQL balance; no create, stop or write call).

Usage: PY -B live-read-v2.py KIT_DIR
Prints only: status codes, key NAMES of raw replies, the pagination block, the kit's records (record_of(): SAFE keys,
no env), and budget.projection(). Never prints a raw pod object (it holds env).
"""
import json
import pathlib
import sys

kit = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(kit))
import host    # noqa: E402
import budget  # noqa: E402

print("REST base:", host.REST)

# 1. one raw page, as pods_listing() sends it (includeClusterPods=true&limit=100): is the parameter taken?
status, body = host.api("GET", f"/pods?includeClusterPods=true&limit={host.LIST_PAGE_SIZE}")
print("GET /pods?includeClusterPods=true&limit=100 ->", status, type(body).__name__,
      sorted(body) if isinstance(body, dict) else None)
if isinstance(body, dict) and isinstance(body.get("pagination"), dict):
    print("  pagination:", json.dumps(body["pagination"]))
if isinstance(body, dict) and isinstance(body.get("pods"), list):
    print("  pods on page:", len(body["pods"]))
    for p in body["pods"]:
        print("  raw pod key names:", sorted(p) if isinstance(p, dict) else type(p).__name__)
        if isinstance(p, dict):
            print("    raw status:", repr(p.get("status")), " raw cost:", repr(p.get("cost")),
                  " type(cost):", type(p.get("cost")).__name__,
                  " runtime type:", type(p.get("runtime")).__name__,
                  " ssh key names:", sorted(p["ssh"]) if isinstance(p.get("ssh"), dict) else repr(p.get("ssh")),
                  " mounts key names:", sorted(p["mounts"]) if isinstance(p.get("mounts"), dict) else repr(p.get("mounts")))

# 2. a page of one, to see a cursor if the account has two or more pods
status1, body1 = host.api("GET", "/pods?includeClusterPods=true&limit=1")
print("GET /pods?includeClusterPods=true&limit=1 ->", status1,
      json.dumps(body1.get("pagination")) if isinstance(body1, dict) else None,
      "pods:", len(body1.get("pods", [])) if isinstance(body1, dict) else None)

# 3. the kit's own listing function, every page
code, records = host.pods_listing()
print("host.pods_listing() ->", code, None if records is None else len(records))
for r in records or []:
    print("  record:", json.dumps(r, sort_keys=True))

# 4. read each pod by id, through the same mapping (the canary is the account's stopped pod)
for r in records or []:
    c, pod = host.api("GET", f"/pods/{r['id']}")
    print(f"GET /pods/{r['id']} ->", c, "record_of:", json.dumps(host.record_of(pod), sort_keys=True))
    print("  counts_as_running:", budget.counts_as_running(host.record_of(pod)["desiredStatus"]),
          " price_allowed(costPerHr):", host.price_allowed(host.record_of(pod)["costPerHr"]),
          " counted_price:", budget.counted_price(host.record_of(pod)["costPerHr"]))

# 5. a read of an id that does not exist: which status code, which error field names
c, failure = host.api("GET", "/pods/doesnotexist000")
print("GET /pods/doesnotexist000 ->", c, json.dumps(failure))

# 6. the budget guard's projection (GraphQL balance + the v2 listing)
print("budget.projection():", json.dumps(budget.projection(), indent=1))
