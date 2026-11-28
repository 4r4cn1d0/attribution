"""Which kit functions' docstrings (or the comments inside them) say they never raise, and which of those reach
Decimal arithmetic (cents(), Decimal(), quantize) through calls inside the same module. Read only.
    python3 -I never_raises_scan.py KIT"""
import ast, pathlib, re, sys
kit = pathlib.Path(sys.argv[1])
SAYS = re.compile(r"(?i)never raises?\b|never a (decimal|type|traceback)|does not raise|not raise\b|no exception|never an? \w*error")
for path in sorted(kit.glob("*.py")) + sorted((kit / "setup").glob("*.py")):
    text = path.read_text()
    tree = ast.parse(text)
    funcs = {n.name: n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
    calls = {name: {c.func.id if isinstance(c.func, ast.Name) else c.func.attr if isinstance(c.func, ast.Attribute) else None
                    for c in ast.walk(node) if isinstance(c, ast.Call)} for name, node in funcs.items()}
    DEC = {"cents", "Decimal", "quantize"}
    reach = {name: bool(calls[name] & DEC) for name in funcs}
    changed = True
    while changed:
        changed = False
        for name in funcs:
            if not reach[name] and any(reach.get(c) for c in calls[name] if c in funcs):
                reach[name] = changed = True
    for name, node in funcs.items():
        seg = ast.get_source_segment(text, node) or ""
        doc = ast.get_docstring(node) or ""
        hits = sorted({m.group(0) for m in SAYS.finditer(seg)})
        if hits:
            print(f"{path.name}:{node.lineno} {name}: says {hits} (in docstring: {bool(SAYS.search(doc))}); reaches Decimal: {reach[name]}; "
                  f"direct: {sorted(c for c in calls[name] if c in DEC)}; via: {sorted(c for c in calls[name] if c in funcs and reach.get(c))}")
    mod_doc = ast.get_docstring(tree) or ""
    for m in SAYS.finditer(mod_doc):
        print(f"{path.name}: module docstring says {m.group(0)!r}")
