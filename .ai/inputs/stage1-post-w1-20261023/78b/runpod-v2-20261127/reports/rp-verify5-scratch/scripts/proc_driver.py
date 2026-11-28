"""Run the kit's budget.py as __main__ in THIS process with urllib's urlopen replaced by a fake (GraphQL balance and
one page of GET /v2/pods). No network. argv: KIT_COPY STATUS, then budget.py's own arguments."""
import io, json, runpy, sys, urllib.request

kit, status, *rest = sys.argv[1:]


class Reply:
    def __init__(self, body):
        self.status, self._body = 200, json.dumps(body).encode()
    def read(self):
        return self._body
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False


def fake(request, timeout=None):
    url = request.full_url
    if url == "https://api.runpod.io/graphql":
        return Reply({"data": {"myself": {"clientBalance": 1000.5, "currentSpendPerHr": 0}}})
    assert url.startswith("https://api.runpod.io/v2/pods?"), url
    return Reply({"pods": [{"id": "pod-twice", "name": "recorded-twice", "status": status, "cost": 2.0}],
                  "pagination": {"hasNextPage": False, "nextCursor": None}})


urllib.request.urlopen = fake
sys.argv = [kit + "/budget.py", *rest]
sys.path.insert(0, kit)
runpy.run_path(kit + "/budget.py", run_name="__main__")
