import json, pathlib, sys
S = pathlib.Path(sys.argv[1]); K = S / "C/runkit/stage1-78b"
mine = json.loads((S / "vt-gated.json").read_text())["mutants"] + json.loads((S / "vt-gated2.json").read_text())["mutants"] \
    + json.loads((S / "vt-rules.json").read_text())["mutants"]
first, whole = {}, {}
for f in ("g0", "g1", "g2", "g3", "g4", "r0"):
    r = json.loads((S / "runs" / f"{f}.json").read_text())
    assert r["baseline"]["exit"] == 0
    for e in r["results"]:
        first[e["id"]] = (e["verdict"], (e["result"]["failed"] or [""])[0].split("::")[-1], f)
for p in sorted((S / "runs").glob("k-*.json")):
    r = json.loads(p.read_text())
    assert r["baseline"]["exit"] == 0, p
    for e in r["results"]:
        whole[e["id"]] = (e["verdict"], r["baseline"]["tail"], e["result"]["tail"], p.name)
texts = {}
rows, surv = [], []
for m in mine:
    t = texts.setdefault(m["file"], (K / m["file"]).read_text())
    line = t[:t.find(m["find"])].count("\n") + 1
    v, killer, shard = first[m["id"]]
    w = whole.get(m["id"])
    verdict = "killed" if v == "killed" else ("**survived** (three files: 372; whole folder: 848)" if w and w[0] == "survived" else "?? " + v)
    rows.append(f"| `{m['id'][6:]}` | {m['file']}:{line} | {m['describes']} | {verdict} | {('`' + killer[:118] + '`') if killer else '-'} |")
    if v != "killed":
        surv.append((m, line, w))
out = ["| Id (`VT3-m-…`) | Where | What the mutant does | Verdict | First failing test (the runner's `-x` run) |", "|---|---|---|---|---|"] + rows
(S / "table-mutants.md").write_text("\n".join(out) + "\n")
blocks = []
for m, line, w in surv:
    blocks.append(f"**`{m['id']}`** ({m['file']}:{line}; whole-folder run `VS3/runs/{w[3]}`: baseline {w[1]}, mutant {w[2]})\n\n"
                  "```\nfind:    " + json.dumps(m["find"]) + "\nreplace: " + json.dumps(m["replace"]) + "\n```\n")
(S / "table-survivors.md").write_text("\n".join(blocks))
print(len(mine), sum(1 for v in first.values() if v[0] == "killed"), len(surv), sorted(set(first) - set(m["id"] for m in mine)))
