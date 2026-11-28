"""Verifier's probe of account.py: what it saves and prints when the v2 listing is whole, fails, or is not complete
under status 200.   PY -B probe_account.py KIT_COPY"""
import contextlib, io, json, os, pathlib, sys, types, urllib.error, urllib.parse, urllib.request
KIT = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(KIT))
os.environ["RUNPOD_OPERATOR_API_KEY"] = "verifier-fake-key"
import host
class Resp:
    def __init__(self, s, d): self.status, self._d = s, d
    def read(self): return self._d
    def __enter__(self): return self
    def __exit__(self, *a): return False
def graphql(request, timeout=None):
    assert request.full_url == "https://api.runpod.io/graphql"
    return Resp(200, json.dumps({"data": {"myself": {"clientBalance": 40.0, "currentSpendPerHr": 3.58, "spendLimit": 80}}}).encode())
urllib.request.urlopen = graphql
pods = [{"id": "a", "name": "running-a100", "status": "RUNNING", "cost": 1.79, "env": {"K": "canary-zz"}, "mounts": {"persistent": {"size": 50, "path": "/workspace"}}},
        {"id": "b", "name": "starting-a100", "status": "STARTING", "cost": 1.79, "env": {"K": "canary-zz"}}]
CASES = {"whole listing": (200, {"pods": pods, "pagination": {"nextCursor": None, "hasNextPage": False}}),
         "no pagination block (200)": (200, {"pods": pods}),
         "hasNextPage true without a cursor (200)": (200, {"pods": pods, "pagination": {"nextCursor": None, "hasNextPage": True}}),
         "v1 bare list (200)": (200, pods),
         "403": (403, {"title": "Forbidden", "status": 403, "detail": "canary-zz"})}
for label, (status, body) in CASES.items():
    def rest(request, timeout=None, status=status, body=body):
        if status >= 400:
            raise urllib.error.HTTPError(request.full_url, status, "x", None, io.BytesIO(json.dumps(body).encode()))
        return Resp(status, json.dumps(body).encode())
    host.urllib = types.SimpleNamespace(request=types.SimpleNamespace(Request=urllib.request.Request, urlopen=rest), error=urllib.error, parse=urllib.parse)
    sys.modules.pop("account", None)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        import account  # noqa: F401
    saved = json.loads((KIT / "account-latest.json").read_text())
    printed = json.loads(out.getvalue())
    print(label, "| saved pods_status:", saved["pods_status"], "pods:", len(saved["pods"]), "| printed:", json.dumps({k: printed[k] for k in ("pods", "running")}),
          "| canary:", "canary-zz" in out.getvalue() + json.dumps(saved))
(KIT / "account-latest.json").unlink()
