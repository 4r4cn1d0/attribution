"""Read-only: the v2 GPU catalog entry for the kit's GPU (prices and availability for pods). GET only."""
import json, pathlib, sys
kit = pathlib.Path(sys.argv[1]).resolve(); sys.path.insert(0, str(kit))
import host  # noqa: E402
status, body = host.api("GET", "/catalog/gpus?include=AVAILABILITY&product=POD")
print("GET /catalog/gpus?include=AVAILABILITY&product=POD ->", status, type(body).__name__,
      sorted(body) if isinstance(body, dict) else (len(body) if isinstance(body, list) else None))
items = body if isinstance(body, list) else (body.get("gpus") or body.get("items") or body.get("data") or []) if isinstance(body, dict) else []
for g in items:
    if isinstance(g, dict) and ("A100" in json.dumps(g.get("id", "")) or "A100" in json.dumps(g.get("name", ""))):
        print(json.dumps(g, sort_keys=True)[:3000])
