"""Builds tests/fixtures/runpod_v2_pods_openapi_extract.json from the lead's copy of RunPod's REST v2 OpenAPI file.

    PY -B make_v2_fixture.py SPEC.json OUT.json

The extract holds the schemas the kit's tests check against (every schema reachable from ROOTS), without the
descriptions, examples and x-* keys (structure only), the four pod operations the kit calls, and the source file's
SHA-256. No network; stdlib only.
"""
import hashlib, json, sys

ROOTS = ("CreatePodRequest", "Pod", "ListPodsResponse", "PodActionRequest", "ErrorResponse")
OPERATIONS = (("get", "/v2/pods"), ("post", "/v2/pods"), ("get", "/v2/pods/{id}"), ("post", "/v2/pods/{id}/action"))
DROP = ("description", "examples", "example", "summary", "title", "deprecated")
SUBSCHEMA = ("items", "additionalProperties", "not", "if", "then", "else", "unevaluatedProperties", "contains")
SUBSCHEMA_LISTS = ("allOf", "anyOf", "oneOf", "prefixItems")
SUBSCHEMA_MAPS = ("properties", "patternProperties", "$defs")


def clean(schema):
    """A schema object without DROP keys and x-* keys; sub-schemas cleaned; property NAMES are never dropped."""
    if not isinstance(schema, dict):
        return schema
    out = {}
    for key, value in schema.items():
        if key in DROP or key.startswith("x-"):
            continue
        if key in SUBSCHEMA:
            out[key] = clean(value)
        elif key in SUBSCHEMA_LISTS:
            out[key] = [clean(v) for v in value]
        elif key in SUBSCHEMA_MAPS:
            out[key] = {name: clean(v) for name, v in value.items()}
        else:
            out[key] = value
    return out


def refs(node, found):
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "$ref" and isinstance(value, str):
                found.add(value.rsplit("/", 1)[-1])
            else:
                refs(value, found)
    elif isinstance(node, list):
        for value in node:
            refs(value, found)


def main():
    source, out = sys.argv[1:3]
    raw = open(source, "rb").read()
    spec = json.loads(raw)
    schemas = spec["components"]["schemas"]
    todo, kept = list(ROOTS), {}
    while todo:
        name = todo.pop()
        if name in kept:
            continue
        kept[name] = clean(schemas[name])
        found = set()
        refs(kept[name], found)
        todo.extend(sorted(found - set(kept)))
    operations = {}
    for method, path in OPERATIONS:
        op = spec["paths"][path][method]
        params = []
        for p in op.get("parameters", []) + spec["paths"][path].get("parameters", []):
            if "$ref" in p:
                p = spec["components"]["parameters"][p["$ref"].rsplit("/", 1)[-1]]
            params.append({"name": p["name"], "in": p["in"], "required": bool(p.get("required"))})
        body = (((op.get("requestBody") or {}).get("content") or {}).get("application/json") or {}).get("schema") or {}
        ok = {code: (((r.get("content") or {}).get("application/json") or {}).get("schema") or {}).get("$ref", "").rsplit("/", 1)[-1]
              for code, r in op["responses"].items() if code.startswith("2")}
        operations[f"{method.upper()} {path}"] = {"operationId": op["operationId"], "parameters": params,
                                                 "request": body.get("$ref", "").rsplit("/", 1)[-1] or None,
                                                 "responses_2xx": ok, "response_codes": sorted(op["responses"])}
    doc = {"kind": "RunPod REST v2 OpenAPI extract for runkit/stage1-78b's tests (R-91)",
           "note": "Structure only: every schema reachable from the roots, without descriptions, examples, titles and "
                   "x-* keys; and the four pod operations the kit calls. Made by a script from the source file; the "
                   "source is RunPod's public file, downloaded by the lead on 2026-11-27.",
           "scanner": "rp-migrate: ignore file (RunPod's own REST v2 schema: every field name here is v2's)",
           "source_url": "https://api.runpod.io/v2/openapi.json", "source_sha256": hashlib.sha256(raw).hexdigest(),
           "source_bytes": len(raw), "openapi": spec["openapi"], "info_version": spec["info"]["version"],
           "server": spec["servers"][0]["url"], "roots": list(ROOTS), "operations": operations,
           "schemas": {name: kept[name] for name in sorted(kept)}}
    with open(out, "w") as handle:
        handle.write(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"schemas": len(kept), "bytes": len(json.dumps(doc, indent=1, sort_keys=True)) + 1,
                      "source_sha256": doc["source_sha256"]}))


main()
